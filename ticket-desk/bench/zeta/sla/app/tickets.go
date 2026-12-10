package app

import (
	"context"
	"strings"

	"google.golang.org/grpc/codes"
	"google.golang.org/grpc/status"
	"google.golang.org/protobuf/types/known/fieldmaskpb"
	"google.golang.org/protobuf/types/known/timestamppb"

	ticketv1 "example.com/zeta/gen/go/ticket/v1"
	"example.com/zeta/internal/apperr"
	"example.com/zeta/sla/service"
)

type ticketClient struct {
	client ticketv1.TicketServiceClient
}

func enumName(text, prefix string) string {
	return strings.ToLower(strings.TrimPrefix(text, prefix))
}

func (t ticketClient) Get(ctx context.Context, id string) (service.TicketView, error) {
	res, err := t.client.GetTicket(ctx, &ticketv1.GetTicketRequest{TicketId: id})
	if status.Code(err) == codes.NotFound {
		return service.TicketView{}, apperr.NotFound("ticket %s not found", id)
	}
	if err != nil {
		return service.TicketView{}, err
	}
	ticket := res.GetTicket()
	return service.TicketView{
		ID:         ticket.GetId(),
		Title:      ticket.GetTitle(),
		CustomerID: ticket.GetCustomerId(),
		AssigneeID: ticket.GetAssigneeId(),
		TeamID:     ticket.GetTeamId(),
		Category:   enumName(ticket.GetCategory().String(), "TICKET_CATEGORY_"),
		Priority:   enumName(ticket.GetPriority().String(), "TICKET_PRIORITY_"),
		Status:     enumName(ticket.GetStatus().String(), "TICKET_STATUS_"),
		CreatedAt:  ticket.GetCreatedAt().AsTime(),
	}, nil
}

func stamp(state *service.SlaState) *ticketv1.SlaState {
	out := &ticketv1.SlaState{
		ResponseBreached:   state.ResponseBreached,
		ResolutionBreached: state.ResolutionBreached,
		Paused:             state.Paused,
	}
	if state.ResponseDue != nil {
		out.ResponseDue = timestamppb.New(*state.ResponseDue)
	}
	if state.ResolutionDue != nil {
		out.ResolutionDue = timestamppb.New(*state.ResolutionDue)
	}
	return out
}

func (t ticketClient) Sync(ctx context.Context, id string, state service.SlaState) error {
	_, err := t.client.SyncSla(ctx, &ticketv1.SyncSlaRequest{TicketId: id, Sla: stamp(&state)})
	return err
}

func (t ticketClient) SetPriority(ctx context.Context, id, priority string) error {
	value, ok := ticketv1.TicketPriority_value["TICKET_PRIORITY_"+strings.ToUpper(priority)]
	if !ok {
		return apperr.Invalid("unknown priority %s", priority)
	}
	_, err := t.client.UpdateTicket(ctx, &ticketv1.UpdateTicketRequest{
		TicketId:   id,
		Priority:   ticketv1.TicketPriority(value),
		UpdateMask: &fieldmaskpb.FieldMask{Paths: []string{"priority"}},
	})
	return err
}
