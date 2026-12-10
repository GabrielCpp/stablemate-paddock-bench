package server

import (
	"context"
	"time"

	"google.golang.org/grpc"
	"google.golang.org/protobuf/types/known/timestamppb"

	reportingv1 "example.com/zeta/gen/go/reporting/v1"
	"example.com/zeta/reporting/domain"
	"example.com/zeta/reporting/service"
)

type Server struct {
	reportingv1.UnimplementedReportingServiceServer
	reports *service.Service
}

func New(reports *service.Service) *Server {
	return &Server{reports: reports}
}

func (s *Server) Register(registrar grpc.ServiceRegistrar) {
	reportingv1.RegisterReportingServiceServer(registrar, s)
}

func bounds(p *reportingv1.Period) (time.Time, time.Time) {
	if p == nil {
		return time.Time{}, time.Time{}
	}
	var from, to time.Time
	if p.GetFrom() != nil {
		from = p.GetFrom().AsTime()
	}
	if p.GetTo() != nil {
		to = p.GetTo().AsTime()
	}
	return from, to
}

func periodProto(p domain.Period) *reportingv1.Period {
	return &reportingv1.Period{From: timestamppb.New(p.From), To: timestamppb.New(p.To)}
}

func counts(in map[string]int) map[string]int32 {
	out := make(map[string]int32, len(in))
	for k, v := range in {
		out[k] = int32(v)
	}
	return out
}

func (s *Server) GetQueueReport(ctx context.Context, req *reportingv1.GetQueueReportRequest) (*reportingv1.QueueReport, error) {
	from, to := bounds(req.GetPeriod())
	q, err := s.reports.Queue(ctx, from, to)
	if err != nil {
		return nil, err
	}
	return &reportingv1.QueueReport{
		Period:     periodProto(q.Period),
		Total:      int32(q.Total),
		ByStatus:   counts(q.ByStatus),
		ByCategory: counts(q.ByCategory),
		ByPriority: counts(q.ByPriority),
		ByTeam:     counts(q.ByTeam),
	}, nil
}

func (s *Server) GetAgentWorkload(ctx context.Context, _ *reportingv1.GetAgentWorkloadRequest) (*reportingv1.WorkloadReport, error) {
	loads, err := s.reports.Workload(ctx)
	if err != nil {
		return nil, err
	}
	resp := &reportingv1.WorkloadReport{}
	for _, l := range loads {
		resp.Agents = append(resp.Agents, &reportingv1.AgentLoad{
			AgentId:          l.AgentID,
			AgentName:        l.AgentName,
			Open:             int32(l.Open),
			InProgress:       int32(l.InProgress),
			MedianAgeSeconds: l.MedianAgeSeconds,
		})
	}
	return resp, nil
}

func (s *Server) GetSlaReport(ctx context.Context, req *reportingv1.GetSlaReportRequest) (*reportingv1.SlaReport, error) {
	from, to := bounds(req.GetPeriod())
	report, err := s.reports.Sla(ctx, req.GetTeamId(), from, to)
	if err != nil {
		return nil, err
	}
	resp := &reportingv1.SlaReport{Period: periodProto(report.Period)}
	for _, t := range report.Teams {
		resp.Teams = append(resp.Teams, &reportingv1.TeamSla{
			TeamId:               t.TeamID,
			ResponseMet:          int32(t.ResponseMet),
			ResponseBreached:     int32(t.ResponseBreached),
			ResolutionMet:        int32(t.ResolutionMet),
			ResolutionBreached:   int32(t.ResolutionBreached),
			AvgResponseMinutes:   t.AvgResponseMinutes,
			AvgResolutionMinutes: t.AvgResolutionMinutes,
		})
	}
	return resp, nil
}

func scheduleProto(sc domain.Schedule) *reportingv1.ScheduledReport {
	out := &reportingv1.ScheduledReport{
		Id:         sc.ID,
		Kind:       sc.Kind,
		Cron:       sc.Cron,
		Recipients: sc.Recipients,
		CreatedBy:  sc.CreatedBy,
		CreatedAt:  timestamppb.New(sc.CreatedAt),
	}
	if sc.LastRunAt != nil {
		out.LastRunAt = timestamppb.New(*sc.LastRunAt)
	}
	return out
}

func (s *Server) ListScheduledReports(ctx context.Context, _ *reportingv1.ListScheduledReportsRequest) (*reportingv1.ListScheduledReportsResponse, error) {
	rows, err := s.reports.Schedules(ctx)
	if err != nil {
		return nil, err
	}
	resp := &reportingv1.ListScheduledReportsResponse{}
	for _, sc := range rows {
		resp.Reports = append(resp.Reports, scheduleProto(sc))
	}
	return resp, nil
}

func (s *Server) CreateScheduledReport(ctx context.Context, req *reportingv1.CreateScheduledReportRequest) (*reportingv1.ScheduledReport, error) {
	sc, err := s.reports.CreateSchedule(ctx, req.GetKind(), req.GetCron(), req.GetRecipients())
	if err != nil {
		return nil, err
	}
	return scheduleProto(sc), nil
}

func (s *Server) DeleteScheduledReport(ctx context.Context, req *reportingv1.DeleteScheduledReportRequest) (*reportingv1.DeleteScheduledReportResponse, error) {
	if err := s.reports.DeleteSchedule(ctx, req.GetId()); err != nil {
		return nil, err
	}
	return &reportingv1.DeleteScheduledReportResponse{}, nil
}

func (s *Server) RunReport(ctx context.Context, req *reportingv1.RunReportRequest) (*reportingv1.ReportResult, error) {
	r, err := s.reports.Run(ctx, req.GetKind(), req.GetRecipients())
	if err != nil {
		return nil, err
	}
	return &reportingv1.ReportResult{
		Id:          r.ID,
		ScheduleId:  r.ScheduleID,
		Kind:        r.Kind,
		PayloadJson: r.PayloadJSON,
		CreatedAt:   timestamppb.New(r.CreatedAt),
	}, nil
}
