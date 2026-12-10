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

// SettlementService is the narrow interface SettlementController needs from the settlement
// business logic. Declared here (the consumer) rather than depending on the concrete
// *settlement.Service type.
type SettlementService interface {
	Settle(ctx context.Context, groupID string) ([]domain.Balance, error)
}

// SettlementController is the thin HTTP adapter for the /groups/{groupId}/settlement endpoint.
type SettlementController struct {
	service SettlementService
}

// NewSettlementController builds a SettlementController.
func NewSettlementController(service SettlementService) *SettlementController {
	return &SettlementController{service: service}
}

// GetSettlement handles GET /groups/{groupId}/settlement.
func (c *SettlementController) GetSettlement(w http.ResponseWriter, r *http.Request, groupID string) {
	if err := c.getSettlement(w, r, groupID); err != nil {
		exceptions.WriteError(w, err)
	}
}

func (c *SettlementController) getSettlement(w http.ResponseWriter, r *http.Request, groupID string) error {
	balances, err := c.service.Settle(r.Context(), groupID)
	if err != nil {
		if errors.Is(err, settlement.ErrValidation) {
			return exceptions.BadRequest("groupId is required")
		}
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
			MemberId:    b.MemberID,
			GroupId:     b.GroupID,
			AmountCents: b.AmountCents,
			Owed:        b.Owed,
		})
	}
	return resp
}
