package app

import (
	"context"
	"log/slog"

	"golang.org/x/sync/errgroup"
	"google.golang.org/grpc"

	assetv1 "example.com/zeta/gen/go/asset/v1"
	attachmentv1 "example.com/zeta/gen/go/attachment/v1"
	knowledgev1 "example.com/zeta/gen/go/knowledge/v1"
	notificationsv1 "example.com/zeta/gen/go/notifications/v1"
	slav1 "example.com/zeta/gen/go/sla/v1"
	ticketv1 "example.com/zeta/gen/go/ticket/v1"
	userv1 "example.com/zeta/gen/go/user/v1"
	"example.com/zeta/internal/config"
	"example.com/zeta/internal/grpcx"
	"example.com/zeta/mobile-gateway/rest"
	"example.com/zeta/mobile-gateway/server"
	"example.com/zeta/mobile-gateway/service"
)

const (
	defaultGRPCAddr = ":50060"
	defaultHTTPAddr = ":8060"
)

type Container struct {
	Settings config.Settings
	Logger   *slog.Logger
	Service  *service.Service
}

func NewContainer(_ context.Context, settings config.Settings, logger *slog.Logger) (*Container, error) {
	dial := func(name string) (*grpc.ClientConn, error) {
		return grpcx.DialService(settings, name)
	}
	conns := map[string]*grpc.ClientConn{}
	for _, name := range []string{"ticket", "user", "notifications", "asset", "sla", "knowledge", "attachment"} {
		conn, err := dial(name)
		if err != nil {
			return nil, err
		}
		conns[name] = conn
	}
	clients := service.Clients{
		Tickets:       ticketv1.NewTicketServiceClient(conns["ticket"]),
		Users:         userv1.NewUserServiceClient(conns["user"]),
		Notifications: notificationsv1.NewNotificationsServiceClient(conns["notifications"]),
		Assets:        assetv1.NewAssetServiceClient(conns["asset"]),
		Sla:           slav1.NewSlaServiceClient(conns["sla"]),
		Knowledge:     knowledgev1.NewKnowledgeServiceClient(conns["knowledge"]),
		Attachments:   attachmentv1.NewAttachmentServiceClient(conns["attachment"]),
	}
	return &Container{Settings: settings, Logger: logger, Service: service.New(clients)}, nil
}

func (c *Container) ServeRunner() func(context.Context) error {
	grpcAddr := c.Settings.GRPCAddr
	if grpcAddr == "" {
		grpcAddr = defaultGRPCAddr
	}
	httpAddr := c.Settings.HTTPAddr
	if httpAddr == "" {
		httpAddr = defaultHTTPAddr
	}
	srv := grpcx.NewServer(c.Logger, grpcx.Verifier(c.Settings), server.New(c.Service).Register)
	return func(ctx context.Context) error {
		handler, err := rest.NewHandler(ctx, rest.Endpoint(grpcAddr))
		if err != nil {
			return err
		}
		group, ctx := errgroup.WithContext(ctx)
		group.Go(func() error {
			c.Logger.Info("mobile-gateway grpc listening", "addr", grpcAddr)
			return grpcx.Serve(ctx, grpcAddr, srv)
		})
		group.Go(func() error {
			c.Logger.Info("mobile-gateway rest listening", "addr", httpAddr)
			return rest.Serve(ctx, httpAddr, handler)
		})
		return group.Wait()
	}
}
