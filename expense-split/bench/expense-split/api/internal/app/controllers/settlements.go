package controllers

import (
	"context"
	"errors"
	"net/http"

	"example.com/expense-split/api/internal/app/exceptions"
	"example.com/expense-split/api/internal/core/domain"
	"example.com/expense-split/api/internal/core/services/settlement"
	"example.com/expense-split/api/pkg/api"
)

// SettlementsService is the narrow interface SettlementsController needs from the settlement
// business logic. Declared here (the consumer) rather than depending on the concrete
// *settlement.Service type.
type SettlementsService interface {
	Settle(ctx context.Context, groupID string) ([]domain.Balance, error)
}

// SettlementsController is the thin HTTP adapter for the /groups/{groupId}/settlement endpoint.
type SettlementsController struct {
	service SettlementsService
}

// NewSettlementsController builds a SettlementsController.
func NewSettlementsController(service SettlementsService) *SettlementsController {
	return &SettlementsController{service: service}
}

// GetSettlement handles GET /groups/{groupId}/settlement.
func (c *SettlementsController) GetSettlement(w http.ResponseWriter, r *http.Request, groupID string) {
	if err := c.getSettlement(w, r, groupID); err != nil {
		exceptions.WriteError(w, err)
	}
}

func (c *SettlementsController) getSettlement(w http.ResponseWriter, r *http.Request, groupID string) error {
	balances, err := c.service.Settle(r.Context(), groupID)
	if err != nil {
		if errors.Is(err, settlement.ErrGroupNotFound) {
			return exceptions.NotFound("group")
		}
		return exceptions.ErrInternal.Wrap(err)
	}

	return writeJSON(w, http.StatusOK, domainToAPIBalances(balances))
}

func domainToAPIBalances(balances []domain.Balance) []api.Balance {
	resp := make([]api.Balance, 0, len(balances))
	for _, b := range balances {
		resp = append(resp, api.Balance{
			GroupId:     b.GroupID,
			MemberId:    b.MemberID,
			AmountCents: b.AmountCents,
		})
	}
	return resp
}
