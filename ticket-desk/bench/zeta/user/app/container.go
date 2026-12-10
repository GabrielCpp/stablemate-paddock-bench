package app

import (
	"context"
	"log/slog"

	"github.com/aws/aws-sdk-go-v2/service/dynamodb"

	"example.com/zeta/internal/awsx"
	"example.com/zeta/internal/clock"
	"example.com/zeta/internal/config"
	"example.com/zeta/internal/grpcx"
	"example.com/zeta/user/server"
	"example.com/zeta/user/service"
	"example.com/zeta/user/store"
)

const defaultGRPCAddr = ":50052"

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
	repo := store.New(dynamodb.NewFromConfig(awsCfg), settings.Table("users"), settings.Table("teams"))
	return &Container{
		Settings: settings,
		Logger:   logger,
		Store:    repo,
		Service:  service.New(repo, clock.Real{}),
	}, nil
}

func (c *Container) ServeRunner() func(context.Context) error {
	addr := c.Settings.GRPCAddr
	if addr == "" {
		addr = defaultGRPCAddr
	}
	srv := grpcx.NewServer(c.Logger, grpcx.Verifier(c.Settings), server.New(c.Service).Register)
	return func(ctx context.Context) error {
		c.Logger.Info("user api listening", "addr", addr)
		return grpcx.Serve(ctx, addr, srv)
	}
}
