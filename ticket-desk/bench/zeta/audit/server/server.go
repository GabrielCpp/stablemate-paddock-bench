package server

import (
	"context"
	"time"

	"google.golang.org/grpc"
	"google.golang.org/protobuf/types/known/timestamppb"

	"example.com/zeta/audit/domain"
	"example.com/zeta/audit/service"
	auditv1 "example.com/zeta/gen/go/audit/v1"
)

type Server struct {
	auditv1.UnimplementedAuditServiceServer
	events *service.Service
}

func New(events *service.Service) *Server {
	return &Server{events: events}
}

func (s *Server) Register(registrar grpc.ServiceRegistrar) {
	auditv1.RegisterAuditServiceServer(registrar, s)
}

func toProto(e domain.Event) *auditv1.AuditEvent {
	return &auditv1.AuditEvent{
		Id:         e.ID,
		Actor:      e.Actor,
		Action:     e.Action,
		ObjectKind: e.ObjectKind,
		ObjectId:   e.ObjectID,
		BeforeJson: e.BeforeJSON,
		AfterJson:  e.AfterJSON,
		RequestId:  e.RequestID,
		Source:     e.Source,
		At:         timestamppb.New(e.At),
	}
}

func moment(ts *timestamppb.Timestamp) time.Time {
	if ts == nil {
		return time.Time{}
	}
	return ts.AsTime()
}

func (s *Server) ListAuditEvents(ctx context.Context, req *auditv1.ListAuditEventsRequest) (*auditv1.ListAuditEventsResponse, error) {
	page, err := s.events.List(ctx, service.Filter{
		ObjectKind: req.GetObjectKind(),
		ObjectID:   req.GetObjectId(),
		Actor:      req.GetActor(),
		Action:     req.GetAction(),
		From:       moment(req.GetFrom()),
		To:         moment(req.GetTo()),
	}, req.GetPageSize(), req.GetPageToken())
	if err != nil {
		return nil, err
	}
	resp := &auditv1.ListAuditEventsResponse{NextPageToken: page.NextToken}
	for _, e := range page.Events {
		resp.Events = append(resp.Events, toProto(e))
	}
	return resp, nil
}

func (s *Server) GetAuditEvent(ctx context.Context, req *auditv1.GetAuditEventRequest) (*auditv1.AuditEvent, error) {
	e, err := s.events.Get(ctx, req.GetObjectKind(), req.GetObjectId(), req.GetEventId())
	if err != nil {
		return nil, err
	}
	return toProto(e), nil
}

func (s *Server) ExportAuditEvents(req *auditv1.ExportAuditEventsRequest, stream grpc.ServerStreamingServer[auditv1.AuditEvent]) error {
	rows, err := s.events.Export(stream.Context(), moment(req.GetFrom()), moment(req.GetTo()))
	if err != nil {
		return err
	}
	for _, e := range rows {
		if err := stream.Send(toProto(e)); err != nil {
			return err
		}
	}
	return nil
}
