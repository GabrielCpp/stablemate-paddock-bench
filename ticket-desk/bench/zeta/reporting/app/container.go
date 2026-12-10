package app

import (
	"context"
	"log/slog"
	"time"

	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/eventbridge"

	slav1 "example.com/zeta/gen/go/sla/v1"
	ticketv1 "example.com/zeta/gen/go/ticket/v1"
	userv1 "example.com/zeta/gen/go/user/v1"
	"example.com/zeta/internal/awsx"
	"example.com/zeta/internal/bus"
	"example.com/zeta/internal/clock"
	"example.com/zeta/internal/config"
	"example.com/zeta/internal/grpcx"
	"example.com/zeta/internal/userdir"
	"example.com/zeta/reporting/handlers"
	"example.com/zeta/reporting/server"
	"example.com/zeta/reporting/service"
	"example.com/zeta/reporting/store"
)

const (
	defaultGRPCAddr = ":50059"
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
	repo := store.New(dynamodb.NewFromConfig(awsCfg), settings.Table("reports"))
	userConn, err := grpcx.DialService(settings, "user")
	if err != nil {
		return nil, err
	}
	ticketConn, err := grpcx.DialService(settings, "ticket")
	if err != nil {
		return nil, err
	}
	slaConn, err := grpcx.DialService(settings, "sla")
	if err != nil {
		return nil, err
	}
	users := userv1.NewUserServiceClient(userConn)
	src := source{tickets: ticketv1.NewTicketServiceClient(ticketConn), users: users, sla: slav1.NewSlaServiceClient(slaConn)}
	publisher := bus.NewEventBridge(eventbridge.NewFromConfig(awsCfg), settings.EventBusName)
	return &Container{
		Settings: settings,
		Logger:   logger,
		Store:    repo,
		Service:  service.New(repo, userdir.New(users, callerCacheTTL), src, publisher, clock.Real{}),
	}, nil
}

func (c *Container) ServeRunner() func(context.Context) error {
	addr := c.Settings.GRPCAddr
	if addr == "" {
		addr = defaultGRPCAddr
	}
	srv := grpcx.NewServer(c.Logger, grpcx.Verifier(c.Settings), server.New(c.Service).Register)
	return func(ctx context.Context) error {
		c.Logger.Info("reporting api listening", "addr", addr)
		return grpcx.Serve(ctx, addr, srv)
	}
}

func (c *Container) SchedulerRunner() func(context.Context) error {
	scheduler := handlers.NewScheduler(c.Service, c.Settings.ServiceToken.Reveal(), c.Settings.ClockInterval, c.Logger)
	return scheduler.Run
}
