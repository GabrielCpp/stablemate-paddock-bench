package server

import (
	"context"
	"time"

	"google.golang.org/grpc"
	"google.golang.org/protobuf/types/known/timestamppb"

	notificationsv1 "example.com/zeta/gen/go/notifications/v1"
	"example.com/zeta/notifications/domain"
	"example.com/zeta/notifications/service"
)

const (
	keepaliveEvery = 25 * time.Second
	pollEvery      = time.Second
)

type Server struct {
	notificationsv1.UnimplementedNotificationsServiceServer
	svc *service.Service
}

func New(svc *service.Service) *Server {
	return &Server{svc: svc}
}

func (s *Server) Register(registrar grpc.ServiceRegistrar) {
	notificationsv1.RegisterNotificationsServiceServer(registrar, s)
}

func toProto(n domain.Notification) *notificationsv1.Notification {
	return &notificationsv1.Notification{
		Id:          n.ID,
		RecipientId: n.RecipientID,
		Kind:        n.Kind,
		Title:       n.Title,
		Body:        n.Body,
		TicketId:    n.TicketID,
		AssetId:     n.AssetID,
		Channels:    n.Channels,
		Read:        n.Read,
		CreatedAt:   timestamppb.New(n.CreatedAt),
	}
}

func listToProto(items []domain.Notification) []*notificationsv1.Notification {
	out := make([]*notificationsv1.Notification, 0, len(items))
	for _, n := range items {
		out = append(out, toProto(n))
	}
	return out
}

func (s *Server) SendNotification(ctx context.Context, req *notificationsv1.SendNotificationRequest) (*notificationsv1.SendNotificationResponse, error) {
	id, err := s.svc.Send(ctx, service.SendInput{
		Recipients: req.GetRecipientIds(),
		Kind:       req.GetKind(),
		Title:      req.GetTitle(),
		Body:       req.GetBody(),
		TicketID:   req.GetTicketId(),
		AssetID:    req.GetAssetId(),
	})
	if err != nil {
		return nil, err
	}
	return &notificationsv1.SendNotificationResponse{EventId: id}, nil
}

func (s *Server) ListNotifications(ctx context.Context, req *notificationsv1.ListNotificationsRequest) (*notificationsv1.ListNotificationsResponse, error) {
	page, err := s.svc.List(ctx, false, req.GetPageSize(), req.GetPageToken())
	if err != nil {
		return nil, err
	}
	return &notificationsv1.ListNotificationsResponse{Notifications: listToProto(page.Items), NextPageToken: page.NextToken}, nil
}

func (s *Server) ListUnread(ctx context.Context, req *notificationsv1.ListUnreadRequest) (*notificationsv1.ListUnreadResponse, error) {
	page, err := s.svc.List(ctx, true, req.GetPageSize(), req.GetPageToken())
	if err != nil {
		return nil, err
	}
	return &notificationsv1.ListUnreadResponse{Notifications: listToProto(page.Items), NextPageToken: page.NextToken, UnreadCount: page.Unread}, nil
}

func (s *Server) MarkRead(ctx context.Context, req *notificationsv1.MarkReadRequest) (*notificationsv1.MarkReadResponse, error) {
	marked, err := s.svc.MarkRead(ctx, req.GetIds())
	if err != nil {
		return nil, err
	}
	return &notificationsv1.MarkReadResponse{Marked: marked}, nil
}

func (s *Server) MarkAllRead(ctx context.Context, _ *notificationsv1.MarkAllReadRequest) (*notificationsv1.MarkAllReadResponse, error) {
	marked, err := s.svc.MarkAllRead(ctx)
	if err != nil {
		return nil, err
	}
	return &notificationsv1.MarkAllReadResponse{Marked: marked}, nil
}

func (s *Server) RegisterDevice(ctx context.Context, req *notificationsv1.RegisterDeviceRequest) (*notificationsv1.Device, error) {
	device, err := s.svc.RegisterDevice(ctx, req.GetPlatform(), req.GetPushToken(), req.GetAppVersion())
	if err != nil {
		return nil, err
	}
	return &notificationsv1.Device{
		PushToken:    device.PushToken,
		Platform:     device.Platform,
		AppVersion:   device.AppVersion,
		RegisteredAt: timestamppb.New(device.RegisteredAt),
	}, nil
}

func (s *Server) UnregisterDevice(ctx context.Context, req *notificationsv1.UnregisterDeviceRequest) (*notificationsv1.UnregisterDeviceResponse, error) {
	if err := s.svc.UnregisterDevice(ctx, req.GetPushToken()); err != nil {
		return nil, err
	}
	return &notificationsv1.UnregisterDeviceResponse{}, nil
}

func (s *Server) StreamNotifications(_ *notificationsv1.StreamNotificationsRequest, stream grpc.ServerStreamingServer[notificationsv1.StreamNotificationsResponse]) error {
	ctx := stream.Context()
	sub, err := s.svc.Subscribe(ctx)
	if err != nil {
		return err
	}
	seen := map[string]bool{}
	poll := time.NewTicker(pollEvery)
	defer poll.Stop()
	keepalive := time.NewTicker(keepaliveEvery)
	defer keepalive.Stop()
	for {
		select {
		case <-ctx.Done():
			return nil
		case <-keepalive.C:
			if err := stream.Send(&notificationsv1.StreamNotificationsResponse{Keepalive: true}); err != nil {
				return err
			}
		case <-poll.C:
			rows, err := s.svc.Since(ctx, sub)
			if err != nil {
				return err
			}
			for _, n := range rows {
				if seen[n.ID] {
					continue
				}
				seen[n.ID] = true
				if err := stream.Send(&notificationsv1.StreamNotificationsResponse{Notification: toProto(n)}); err != nil {
					return err
				}
			}
		}
	}
}
