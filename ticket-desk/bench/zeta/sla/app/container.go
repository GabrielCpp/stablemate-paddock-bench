package app

import (
	"context"
	"log/slog"
	"time"

	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/eventbridge"
	"github.com/aws/aws-sdk-go-v2/service/sqs"

	ticketv1 "example.com/zeta/gen/go/ticket/v1"
	userv1 "example.com/zeta/gen/go/user/v1"
	"example.com/zeta/internal/awsx"
	"example.com/zeta/internal/bus"
	"example.com/zeta/internal/clock"
	"example.com/zeta/internal/config"
	"example.com/zeta/internal/grpcx"
	"example.com/zeta/internal/userdir"
	"example.com/zeta/sla/domain"
	"example.com/zeta/sla/handlers"
	"example.com/zeta/sla/server"
	"example.com/zeta/sla/service"
	"example.com/zeta/sla/store"
)

const (
	defaultGRPCAddr = ":50055"
	callerCacheTTL  = 30 * time.Second
)

type Container struct {
	Settings config.Settings
	Logger   *slog.Logger
	Store    *store.Store
	Service  *service.Service
	Tickets  service.Tickets
	Calendar domain.Calendar
	SQS      *sqs.Client
}

func NewContainer(ctx context.Context, settings config.Settings, logger *slog.Logger) (*Container, error) {
	awsCfg, err := awsx.Load(ctx, settings)
	if err != nil {
		return nil, err
	}
	loc, err := settings.Location()
	if err != nil {
		return nil, err
	}
	calendar, err := domain.NewCalendar(loc, settings.SLABusinessHours)
	if err != nil {
		return nil, err
	}
	repo := store.New(dynamodb.NewFromConfig(awsCfg), settings.Table("sla_timers"), settings.Table("sla_policies"))
	userConn, err := grpcx.DialService(settings, "user")
	if err != nil {
		return nil, err
	}
	ticketConn, err := grpcx.DialService(settings, "ticket")
	if err != nil {
		return nil, err
	}
	directory := userdir.New(userv1.NewUserServiceClient(userConn), callerCacheTTL)
	tickets := ticketClient{client: ticketv1.NewTicketServiceClient(ticketConn)}
	publisher := bus.NewEventBridge(eventbridge.NewFromConfig(awsCfg), settings.EventBusName)
	return &Container{
		Settings: settings,
		Logger:   logger,
		Store:    repo,
		Tickets:  tickets,
		Calendar: calendar,
		SQS:      sqs.NewFromConfig(awsCfg),
		Service:  service.New(repo, calendar, directory, tickets, publisher, clock.Real{}, logger),
	}, nil
}

func (c *Container) ServeRunner() func(context.Context) error {
	addr := c.Settings.GRPCAddr
	if addr == "" {
		addr = defaultGRPCAddr
	}
	srv := grpcx.NewServer(c.Logger, grpcx.Verifier(c.Settings), server.New(c.Service).Register)
	return func(ctx context.Context) error {
		c.Logger.Info("sla api listening", "addr", addr)
		return grpcx.Serve(ctx, addr, srv)
	}
}

func (c *Container) ClockRunner() (func(context.Context) error, error) {
	if err := c.Settings.Require("SERVICE_TOKEN", "QUEUE_URL_SLA"); err != nil {
		return nil, err
	}
	clk := handlers.NewClock(c.Service, c.SQS, c.Settings.QueueURL("sla"), c.Settings.ServiceToken.Reveal(), c.Settings.ClockInterval, c.Logger)
	return clk.Run, nil
}

func (c *Container) EscalateRunner() (func(context.Context) error, error) {
	if err := c.Settings.Require("SERVICE_TOKEN", "QUEUE_URL_SLA_ESCALATE"); err != nil {
		return nil, err
	}
	esc := handlers.NewEscalate(c.Service, c.SQS, c.Settings.QueueURL("sla_escalate"), c.Settings.ServiceToken.Reveal(), c.Logger)
	return esc.Run, nil
}
