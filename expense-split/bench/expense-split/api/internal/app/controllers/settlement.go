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

type SettlementService interface {
	Settle(ctx context.Context, groupID string) ([]domain.Balance, error)
}

type SettlementController struct {
	service SettlementService
}

func NewSettlementController(service SettlementService) *SettlementController {
	return &SettlementController{service: service}
}

func (c *SettlementController) GetSettlement(w http.ResponseWriter, r *http.Request, groupID string) {
	if err := c.getSettlement(w, r, groupID); err != nil {
		exceptions.WriteError(w, err)
	}
}

func (c *SettlementController) getSettlement(w http.ResponseWriter, r *http.Request, groupID string) error {
	balances, err := c.service.Settle(r.Context(), groupID)
	if err != nil {
		if errors.Is(err, settlement.ErrGroupNotFound) {
			return exceptions.NotFound("group")
		}
		return exceptions.ErrInternal.Wrap(err)
	}

	resp := make([]api.Balance, 0, len(balances))
	for _, b := range balances {
		resp = append(resp, api.Balance{MemberId: b.MemberID, AmountCents: b.AmountCents})
	}
	return writeJSON(w, http.StatusOK, resp)
}
