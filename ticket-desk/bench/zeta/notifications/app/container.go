package app

import (
	"context"
	"log/slog"
	"time"

	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/eventbridge"
	"github.com/aws/aws-sdk-go-v2/service/sqs"

	userv1 "example.com/zeta/gen/go/user/v1"
	"example.com/zeta/internal/auth"
	"example.com/zeta/internal/awsx"
	"example.com/zeta/internal/bus"
	"example.com/zeta/internal/clock"
	"example.com/zeta/internal/config"
	"example.com/zeta/internal/grpcx"
	"example.com/zeta/internal/queue"
	"example.com/zeta/internal/userdir"
	"example.com/zeta/notifications/handlers"
	"example.com/zeta/notifications/server"
	"example.com/zeta/notifications/service"
	"example.com/zeta/notifications/store"
)

const (
	defaultGRPCAddr = ":50053"
	serviceName     = "notifications"
	callerCacheTTL  = 30 * time.Second
)

type Container struct {
	Settings config.Settings
	Logger   *slog.Logger
	Store    *store.Store
	Service  *service.Service
	SQS      *sqs.Client
	Bus      bus.Publisher
}

func NewContainer(ctx context.Context, settings config.Settings, logger *slog.Logger) (*Container, error) {
	awsCfg, err := awsx.Load(ctx, settings)
	if err != nil {
		return nil, err
	}
	repo := store.New(dynamodb.NewFromConfig(awsCfg), settings.Table("notifications"), settings.Table("devices"))
	publisher := bus.NewEventBridge(eventbridge.NewFromConfig(awsCfg), settings.EventBusName)
	return &Container{
		Settings: settings,
		Logger:   logger,
		Store:    repo,
		SQS:      sqs.NewFromConfig(awsCfg),
		Bus:      publisher,
		Service:  service.New(repo, publisher, clock.Real{}),
	}, nil
}

func (c *Container) ServeRunner() func(context.Context) error {
	addr := c.Settings.GRPCAddr
	if addr == "" {
		addr = defaultGRPCAddr
	}
	srv := grpcx.NewServer(c.Logger, grpcx.Verifier(c.Settings), server.New(c.Service).Register)
	return func(ctx context.Context) error {
		c.Logger.Info("notifications api listening", "addr", addr)
		return grpcx.Serve(ctx, addr, srv)
	}
}

func (c *Container) DispatchRunner() (func(context.Context) error, error) {
	if err := c.Settings.Require("SERVICE_TOKEN", "MESSAGING_API_URL", "MESSAGING_API_TOKEN", "PUSH_API_URL", "PUSH_API_KEY", "QUEUE_URL_NOTIFICATIONS"); err != nil {
		return nil, err
	}
	conn, err := grpcx.DialService(c.Settings, "user")
	if err != nil {
		return nil, err
	}
	users := &userDirectory{
		client: userv1.NewUserServiceClient(conn),
		people: userdir.New(userv1.NewUserServiceClient(conn), callerCacheTTL),
	}
	dispatch := handlers.NewDispatch(c.Store, users,
		handlers.NewMessagingProvider(c.Settings.MessagingAPIURL, c.Settings.MessagingAPIToken),
		handlers.NewPushProvider(c.Settings.PushAPIURL, c.Settings.PushAPIKey),
		c.Bus, c.Logger)
	token := c.Settings.ServiceToken.Reveal()
	consumer := queue.NewConsumer(c.SQS, c.Settings.QueueURL("notifications"), func(ctx context.Context, ev bus.Envelope) error {
		return dispatch.Handle(auth.AsService(ctx, token, serviceName), ev)
	}, c.Logger)
	return consumer.Run, nil
}
