package server

import (
	"context"
	"time"

	"google.golang.org/grpc"
	"google.golang.org/protobuf/types/known/timestamppb"

	slav1 "example.com/zeta/gen/go/sla/v1"
	"example.com/zeta/sla/domain"
	"example.com/zeta/sla/service"
)

type Server struct {
	slav1.UnimplementedSlaServiceServer
	sla *service.Service
}

func New(sla *service.Service) *Server {
	return &Server{sla: sla}
}

func (s *Server) Register(registrar grpc.ServiceRegistrar) {
	slav1.RegisterSlaServiceServer(registrar, s)
}

func policyToProto(p domain.Policy) *slav1.Policy {
	return &slav1.Policy{
		Category:             p.Category,
		Priority:             p.Priority,
		FirstResponseMinutes: int32(p.FirstResponseMinutes),
		ResolutionMinutes:    int32(p.ResolutionMinutes),
		NotifyTeamLead:       p.NotifyTeamLead,
		RaisePriority:        p.RaisePriority,
	}
}

func (s *Server) timerToProto(t *domain.Timer, now time.Time) *slav1.TimerState {
	if t == nil {
		return nil
	}
	state := &slav1.TimerState{
		Due:              timestamppb.New(t.Due),
		RemainingMinutes: int64(t.Remaining(s.sla.Calendar(), now)),
		TargetMinutes:    int32(t.TargetMinutes),
		Running:          t.Running,
		Stopped:          t.Stopped,
		Warned:           t.Warned,
		Breached:         t.Breached,
	}
	if t.StoppedAt != nil {
		state.StoppedAt = timestamppb.New(*t.StoppedAt)
	}
	return state
}

func (s *Server) ticketToProto(t service.TicketTimers) *slav1.TicketSla {
	now := time.Now().UTC()
	return &slav1.TicketSla{
		TicketId:   t.TicketID,
		TeamId:     t.TeamID,
		Paused:     t.Paused,
		Response:   s.timerToProto(t.Response, now),
		Resolution: s.timerToProto(t.Resolve, now),
	}
}

func (s *Server) ListPolicies(ctx context.Context, _ *slav1.ListPoliciesRequest) (*slav1.ListPoliciesResponse, error) {
	policies, err := s.sla.ListPolicies(ctx)
	if err != nil {
		return nil, err
	}
	resp := &slav1.ListPoliciesResponse{}
	for _, p := range policies {
		resp.Policies = append(resp.Policies, policyToProto(p))
	}
	return resp, nil
}

func (s *Server) GetPolicy(ctx context.Context, req *slav1.GetPolicyRequest) (*slav1.Policy, error) {
	p, err := s.sla.GetPolicy(ctx, req.GetCategory(), req.GetPriority())
	if err != nil {
		return nil, err
	}
	return policyToProto(p), nil
}

func (s *Server) UpsertPolicy(ctx context.Context, req *slav1.UpsertPolicyRequest) (*slav1.Policy, error) {
	in := req.GetPolicy()
	p, err := s.sla.UpsertPolicy(ctx, domain.NewPolicy(in.GetCategory(), in.GetPriority(), int(in.GetFirstResponseMinutes()), int(in.GetResolutionMinutes()), in.GetNotifyTeamLead(), in.GetRaisePriority()))
	if err != nil {
		return nil, err
	}
	return policyToProto(p), nil
}

func (s *Server) DeletePolicy(ctx context.Context, req *slav1.DeletePolicyRequest) (*slav1.DeletePolicyResponse, error) {
	if err := s.sla.DeletePolicy(ctx, req.GetCategory(), req.GetPriority()); err != nil {
		return nil, err
	}
	return &slav1.DeletePolicyResponse{}, nil
}

func (s *Server) GetTicketSla(ctx context.Context, req *slav1.GetTicketSlaRequest) (*slav1.TicketSla, error) {
	timers, err := s.sla.GetTicketSla(ctx, req.GetTicketId())
	if err != nil {
		return nil, err
	}
	return s.ticketToProto(timers), nil
}

func (s *Server) ListAtRisk(ctx context.Context, req *slav1.ListAtRiskRequest) (*slav1.ListAtRiskResponse, error) {
	within := int(req.GetWithinMinutes())
	if within <= 0 {
		within = 60
	}
	rows, err := s.sla.ListAtRisk(ctx, within, req.GetTeamId())
	if err != nil {
		return nil, err
	}
	resp := &slav1.ListAtRiskResponse{}
	for _, r := range rows {
		resp.Tickets = append(resp.Tickets, &slav1.AtRiskTicket{
			Sla:              s.ticketToProto(r.Timers),
			Timer:            string(r.Kind),
			Due:              timestamppb.New(r.Due),
			RemainingMinutes: int64(r.Remaining),
		})
	}
	return resp, nil
}

func optional(ts *timestamppb.Timestamp) *time.Time {
	if ts == nil {
		return nil
	}
	t := ts.AsTime()
	return &t
}

func (s *Server) GetAttainment(ctx context.Context, req *slav1.GetAttainmentRequest) (*slav1.GetAttainmentResponse, error) {
	rows, err := s.sla.GetAttainment(ctx, req.GetTeamId(), req.GetPeriod(), optional(req.GetFrom()), optional(req.GetTo()))
	if err != nil {
		return nil, err
	}
	resp := &slav1.GetAttainmentResponse{}
	for _, r := range rows {
		resp.Teams = append(resp.Teams, &slav1.TeamAttainment{
			TeamId:               r.TeamID,
			Period:               r.Period,
			ResponseMet:          int32(r.ResponseMet),
			ResponseBreached:     int32(r.ResponseBreached),
			ResolutionMet:        int32(r.ResolutionMet),
			ResolutionBreached:   int32(r.ResolutionMissed),
			AvgResponseMinutes:   r.AvgResponseMins,
			AvgResolutionMinutes: r.AvgResolutionMins,
		})
	}
	return resp, nil
}
