package app

import (
	"context"
	"log/slog"
	"time"

	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/sqs"

	"example.com/zeta/audit/handlers"
	"example.com/zeta/audit/server"
	"example.com/zeta/audit/service"
	"example.com/zeta/audit/store"
	userv1 "example.com/zeta/gen/go/user/v1"
	"example.com/zeta/internal/awsx"
	"example.com/zeta/internal/config"
	"example.com/zeta/internal/grpcx"
	"example.com/zeta/internal/userdir"
)

const (
	defaultGRPCAddr = ":50058"
	callerCacheTTL  = 30 * time.Second
)

type Container struct {
	Settings config.Settings
	Logger   *slog.Logger
	Store    *store.Store
	Service  *service.Service
	SQS      *sqs.Client
}

func NewContainer(ctx context.Context, settings config.Settings, logger *slog.Logger) (*Container, error) {
	awsCfg, err := awsx.Load(ctx, settings)
	if err != nil {
		return nil, err
	}
	repo := store.New(dynamodb.NewFromConfig(awsCfg), settings.Table("audit_events"))
	userConn, err := grpcx.DialService(settings, "user")
	if err != nil {
		return nil, err
	}
	directory := userdir.New(userv1.NewUserServiceClient(userConn), callerCacheTTL)
	return &Container{
		Settings: settings,
		Logger:   logger,
		Store:    repo,
		SQS:      sqs.NewFromConfig(awsCfg),
		Service:  service.New(repo, directory),
	}, nil
}

func (c *Container) ServeRunner() func(context.Context) error {
	addr := c.Settings.GRPCAddr
	if addr == "" {
		addr = defaultGRPCAddr
	}
	srv := grpcx.NewServer(c.Logger, grpcx.Verifier(c.Settings), server.New(c.Service).Register)
	return func(ctx context.Context) error {
		c.Logger.Info("audit api listening", "addr", addr)
		return grpcx.Serve(ctx, addr, srv)
	}
}

func (c *Container) IngestRunner() (func(context.Context) error, error) {
	if err := c.Settings.Require("QUEUE_URL_AUDIT"); err != nil {
		return nil, err
	}
	ingest := handlers.NewIngest(c.Service, c.SQS, c.Settings.QueueURL("audit"), c.Logger)
	return ingest.Run, nil
}
