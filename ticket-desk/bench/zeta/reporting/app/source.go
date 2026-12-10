package app

import (
	"context"
	"strings"
	"time"

	"google.golang.org/protobuf/types/known/timestamppb"

	slav1 "example.com/zeta/gen/go/sla/v1"
	ticketv1 "example.com/zeta/gen/go/ticket/v1"
	userv1 "example.com/zeta/gen/go/user/v1"
	"example.com/zeta/reporting/domain"
)

const listPage = 200

type source struct {
	tickets ticketv1.TicketServiceClient
	users   userv1.UserServiceClient
	sla     slav1.SlaServiceClient
}

func enumName(text, prefix string) string {
	return strings.ToLower(strings.TrimPrefix(text, prefix))
}

func rowOf(t *ticketv1.Ticket) domain.Row {
	return domain.Row{
		Status:    enumName(t.GetStatus().String(), "TICKET_STATUS_"),
		Category:  enumName(t.GetCategory().String(), "TICKET_CATEGORY_"),
		Priority:  enumName(t.GetPriority().String(), "TICKET_PRIORITY_"),
		Team:      t.GetTeamId(),
		Assignee:  t.GetAssigneeId(),
		CreatedAt: t.GetCreatedAt().AsTime(),
	}
}

func (s source) list(ctx context.Context, req *ticketv1.ListTicketsRequest) ([]domain.Row, error) {
	var rows []domain.Row
	for {
		req.PageSize = listPage
		res, err := s.tickets.ListTickets(ctx, req)
		if err != nil {
			return nil, err
		}
		for _, t := range res.GetTickets() {
			rows = append(rows, rowOf(t))
		}
		if res.GetNextPageToken() == "" {
			return rows, nil
		}
		req.PageToken = res.GetNextPageToken()
	}
}

func (s source) Created(ctx context.Context, from, to time.Time) ([]domain.Row, error) {
	return s.list(ctx, &ticketv1.ListTicketsRequest{CreatedAfter: timestamppb.New(from), CreatedBefore: timestamppb.New(to)})
}

func (s source) Active(ctx context.Context) ([]domain.Row, error) {
	return s.list(ctx, &ticketv1.ListTicketsRequest{Statuses: []ticketv1.TicketStatus{
		ticketv1.TicketStatus_TICKET_STATUS_OPEN,
		ticketv1.TicketStatus_TICKET_STATUS_TRIAGED,
		ticketv1.TicketStatus_TICKET_STATUS_IN_PROGRESS,
		ticketv1.TicketStatus_TICKET_STATUS_PENDING_CUSTOMER,
	}})
}

func (s source) AgentNames(ctx context.Context) (map[string]string, error) {
	res, err := s.users.ListAgents(ctx, &userv1.ListAgentsRequest{})
	if err != nil {
		return nil, err
	}
	names := map[string]string{}
	for _, a := range res.GetAgents() {
		names[a.GetSub()] = a.GetName()
	}
	return names, nil
}

func (s source) Attainment(ctx context.Context, team string, from, to time.Time) ([]domain.TeamSla, error) {
	res, err := s.sla.GetAttainment(ctx, &slav1.GetAttainmentRequest{TeamId: team, From: timestamppb.New(from), To: timestamppb.New(to)})
	if err != nil {
		return nil, err
	}
	var out []domain.TeamSla
	for _, t := range res.GetTeams() {
		out = append(out, domain.TeamSla{
			TeamID:               t.GetTeamId(),
			ResponseMet:          int(t.GetResponseMet()),
			ResponseBreached:     int(t.GetResponseBreached()),
			ResolutionMet:        int(t.GetResolutionMet()),
			ResolutionBreached:   int(t.GetResolutionBreached()),
			AvgResponseMinutes:   t.GetAvgResponseMinutes(),
			AvgResolutionMinutes: t.GetAvgResolutionMinutes(),
		})
	}
	return out, nil
}
