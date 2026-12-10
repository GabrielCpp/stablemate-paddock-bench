package app

import (
	"context"
	"log/slog"
	"time"

	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/sqs"

	userv1 "example.com/zeta/gen/go/user/v1"
	"example.com/zeta/internal/awsx"
	"example.com/zeta/internal/clock"
	"example.com/zeta/internal/config"
	"example.com/zeta/internal/grpcx"
	"example.com/zeta/internal/userdir"
	"example.com/zeta/knowledge/handlers"
	"example.com/zeta/knowledge/server"
	"example.com/zeta/knowledge/service"
	"example.com/zeta/knowledge/store"
)

const (
	defaultGRPCAddr = ":50056"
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
	repo := store.New(dynamodb.NewFromConfig(awsCfg), settings.Table("articles"))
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
		c.Logger.Info("knowledge api listening", "addr", addr)
		return grpcx.Serve(ctx, addr, srv)
	}
}

func (c *Container) LinksRunner() (func(context.Context) error, error) {
	if err := c.Settings.Require("QUEUE_URL_KNOWLEDGE"); err != nil {
		return nil, err
	}
	links := handlers.NewLinks(c.Store, c.SQS, c.Settings.QueueURL("knowledge"), clock.Real{}, c.Logger)
	return links.Run, nil
}
