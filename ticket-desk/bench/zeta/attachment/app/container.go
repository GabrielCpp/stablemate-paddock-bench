package app

import (
	"context"
	"log/slog"
	"time"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/eventbridge"
	"github.com/aws/aws-sdk-go-v2/service/s3"
	"github.com/aws/aws-sdk-go-v2/service/sqs"

	"example.com/zeta/attachment/handlers"
	"example.com/zeta/attachment/server"
	"example.com/zeta/attachment/service"
	"example.com/zeta/attachment/store"
	ticketv1 "example.com/zeta/gen/go/ticket/v1"
	userv1 "example.com/zeta/gen/go/user/v1"
	"example.com/zeta/internal/awsx"
	"example.com/zeta/internal/bus"
	"example.com/zeta/internal/clock"
	"example.com/zeta/internal/config"
	"example.com/zeta/internal/grpcx"
	"example.com/zeta/internal/userdir"
)

const (
	defaultGRPCAddr = ":50057"
	callerCacheTTL  = 30 * time.Second
)

type Container struct {
	Settings config.Settings
	Logger   *slog.Logger
	Store    *store.Store
	Objects  *store.Objects
	Service  *service.Service
	SQS      *sqs.Client
	Tickets  ticketv1.TicketServiceClient
}

func s3Client(awsCfg aws.Config, endpoint string) *s3.Client {
	return s3.NewFromConfig(awsCfg, func(o *s3.Options) {
		o.UsePathStyle = true
		if endpoint != "" {
			o.BaseEndpoint = aws.String(endpoint)
		}
	})
}

func NewContainer(ctx context.Context, settings config.Settings, logger *slog.Logger) (*Container, error) {
	awsCfg, err := awsx.Load(ctx, settings)
	if err != nil {
		return nil, err
	}
	repo := store.New(dynamodb.NewFromConfig(awsCfg), settings.Table("attachments"))
	public := settings.S3PublicEndpoint
	if public == "" {
		public = settings.AWSEndpointURL
	}
	objects := store.NewObjects(s3Client(awsCfg, settings.AWSEndpointURL), s3Client(awsCfg, public), settings.S3BucketAttachments)
	userConn, err := grpcx.DialService(settings, "user")
	if err != nil {
		return nil, err
	}
	ticketConn, err := grpcx.DialService(settings, "ticket")
	if err != nil {
		return nil, err
	}
	directory := userdir.New(userv1.NewUserServiceClient(userConn), callerCacheTTL)
	tickets := ticketv1.NewTicketServiceClient(ticketConn)
	publisher := bus.NewEventBridge(eventbridge.NewFromConfig(awsCfg), settings.EventBusName)
	return &Container{
		Settings: settings,
		Logger:   logger,
		Store:    repo,
		Objects:  objects,
		SQS:      sqs.NewFromConfig(awsCfg),
		Tickets:  tickets,
		Service:  service.New(repo, objects, directory, ticketAccess{client: tickets}, publisher, settings.S3BucketAttachments, clock.Real{}),
	}, nil
}

func (c *Container) ServeRunner() func(context.Context) error {
	addr := c.Settings.GRPCAddr
	if addr == "" {
		addr = defaultGRPCAddr
	}
	srv := grpcx.NewServer(c.Logger, grpcx.Verifier(c.Settings), server.New(c.Service).Register)
	return func(ctx context.Context) error {
		c.Logger.Info("attachment api listening", "addr", addr)
		return grpcx.Serve(ctx, addr, srv)
	}
}

func (c *Container) ScanRunner() (func(context.Context) error, error) {
	if err := c.Settings.Require("QUEUE_URL_ATTACHMENT"); err != nil {
		return nil, err
	}
	scan := handlers.NewScan(c.Service, c.SQS, c.Settings.QueueURL("attachment"), c.Logger)
	return scan.Run, nil
}
