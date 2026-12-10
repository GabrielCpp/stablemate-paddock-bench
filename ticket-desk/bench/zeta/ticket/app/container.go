package app

import (
	"context"
	"log/slog"
	"time"

	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"google.golang.org/grpc/codes"
	"google.golang.org/grpc/status"

	assetv1 "example.com/zeta/gen/go/asset/v1"
	userv1 "example.com/zeta/gen/go/user/v1"
	"example.com/zeta/internal/apperr"
	"example.com/zeta/internal/awsx"
	"example.com/zeta/internal/clock"
	"example.com/zeta/internal/config"
	"example.com/zeta/internal/grpcx"
	"example.com/zeta/internal/ids"
	"example.com/zeta/internal/userdir"
	"example.com/zeta/ticket/handlers"
	"example.com/zeta/ticket/server"
	"example.com/zeta/ticket/service"
	"example.com/zeta/ticket/store"
)

const (
	defaultGRPCAddr = ":50051"
	callerCacheTTL  = 30 * time.Second
)

type Container struct {
	Settings  config.Settings
	Logger    *slog.Logger
	Store     *store.Store
	Service   *service.Service
	Directory *userdir.Directory
}

type assetChecker struct {
	client assetv1.AssetServiceClient
}

func (a assetChecker) Check(ctx context.Context, assetID string) error {
	if _, err := a.client.GetAsset(ctx, &assetv1.GetAssetRequest{AssetId: assetID}); err != nil {
		if status.Code(err) == codes.NotFound {
			return apperr.NotFound("asset %s not found", assetID)
		}
		return err
	}
	return nil
}

func NewContainer(ctx context.Context, settings config.Settings, logger *slog.Logger) (*Container, error) {
	awsCfg, err := awsx.Load(ctx, settings)
	if err != nil {
		return nil, err
	}
	repo := store.New(dynamodb.NewFromConfig(awsCfg), settings.Table("tickets"))
	userConn, err := grpcx.DialService(settings, "user")
	if err != nil {
		return nil, err
	}
	assetConn, err := grpcx.DialService(settings, "asset")
	if err != nil {
		return nil, err
	}
	directory := userdir.New(userv1.NewUserServiceClient(userConn), callerCacheTTL)
	return &Container{
		Settings:  settings,
		Logger:    logger,
		Store:     repo,
		Directory: directory,
		Service: service.New(repo, directory, assetChecker{client: assetv1.NewAssetServiceClient(assetConn)},
			clock.Real{}, ids.UUIDv7{}, service.Options{ReopenWindow: settings.ReopenWindow}),
	}, nil
}

func (c *Container) ServeRunner() func(context.Context) error {
	addr := c.Settings.GRPCAddr
	if addr == "" {
		addr = defaultGRPCAddr
	}
	srv := grpcx.NewServer(c.Logger, grpcx.Verifier(c.Settings), server.New(c.Service, c.Directory).Register)
	return func(ctx context.Context) error {
		c.Logger.Info("ticket api listening", "addr", addr)
		return grpcx.Serve(ctx, addr, srv)
	}
}

func (c *Container) AutoClose() *handlers.AutoClose {
	return handlers.NewAutoClose(c.Service, c.Settings.AutocloseAfter, c.Settings.AutocloseInterval, c.Logger)
}
