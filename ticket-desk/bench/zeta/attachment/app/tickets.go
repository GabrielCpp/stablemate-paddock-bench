package app

import (
	"context"

	"google.golang.org/grpc/codes"
	"google.golang.org/grpc/status"

	ticketv1 "example.com/zeta/gen/go/ticket/v1"
	"example.com/zeta/internal/apperr"
)

type ticketAccess struct {
	client ticketv1.TicketServiceClient
}

func (t ticketAccess) Access(ctx context.Context, ticketID string) error {
	_, err := t.client.GetTicket(ctx, &ticketv1.GetTicketRequest{TicketId: ticketID})
	switch status.Code(err) {
	case codes.OK:
		return nil
	case codes.NotFound, codes.PermissionDenied:
		return apperr.NotFound("ticket %s not found", ticketID)
	}
	return err
}
