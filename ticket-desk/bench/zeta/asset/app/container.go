package app

import (
	"context"
	"log/slog"
	"time"

	"github.com/aws/aws-sdk-go-v2/service/dynamodb"

	"example.com/zeta/asset/server"
	"example.com/zeta/asset/service"
	"example.com/zeta/asset/store"
	userv1 "example.com/zeta/gen/go/user/v1"
	"example.com/zeta/internal/awsx"
	"example.com/zeta/internal/clock"
	"example.com/zeta/internal/config"
	"example.com/zeta/internal/grpcx"
	"example.com/zeta/internal/userdir"
)

const (
	defaultGRPCAddr = ":50054"
	callerCacheTTL  = 30 * time.Second
)

type Container struct {
	Settings config.Settings
	Logger   *slog.Logger
	Store    *store.Store
	Service  *service.Service
}

func NewContainer(ctx context.Context, settings config.Settings, logger *slog.Logger) (*Container, error) {
	awsCfg, err := awsx.Load(ctx, settings)
	if err != nil {
		return nil, err
	}
	repo := store.New(dynamodb.NewFromConfig(awsCfg), settings.Table("assets"))
	userConn, err := grpcx.DialService(settings, "user")
	if err != nil {
		return nil, err
	}
	directory := userdir.New(userv1.NewUserServiceClient(userConn), callerCacheTTL)
	return &Container{
		Settings: settings,
		Logger:   logger,
		Store:    repo,
		Service:  service.New(repo, directory, clock.Real{}),
	}, nil
}

func (c *Container) ServeRunner() func(context.Context) error {
	addr := c.Settings.GRPCAddr
	if addr == "" {
		addr = defaultGRPCAddr
	}
	srv := grpcx.NewServer(c.Logger, grpcx.Verifier(c.Settings), server.New(c.Service).Register)
	return func(ctx context.Context) error {
		c.Logger.Info("asset api listening", "addr", addr)
		return grpcx.Serve(ctx, addr, srv)
	}
}
