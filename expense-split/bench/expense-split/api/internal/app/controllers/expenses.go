package controllers

import (
	"context"
	"encoding/json"
	"errors"
	"net/http"

	"example.com/expense-split/api/internal/app/exceptions"
	"example.com/expense-split/api/internal/core/domain"
	"example.com/expense-split/api/internal/core/services/expense"
	"example.com/expense-split/api/pkg/api"
)

// ExpensesService is the narrow interface ExpensesController needs from the expense business
// logic. Declared here (the consumer) rather than depending on the concrete *expense.Service
// type.
type ExpensesService interface {
	Create(ctx context.Context, groupID, payerID string, amountCents int64, description string) (*domain.Expense, error)
	List(ctx context.Context, groupID string) ([]domain.Expense, error)
}

// ExpensesController is the thin HTTP adapter for the /groups/{groupId}/expenses endpoints.
type ExpensesController struct {
	service ExpensesService
}

// NewExpensesController builds an ExpensesController.
func NewExpensesController(service ExpensesService) *ExpensesController {
	return &ExpensesController{service: service}
}

// CreateExpense handles POST /groups/{groupId}/expenses.
func (c *ExpensesController) CreateExpense(w http.ResponseWriter, r *http.Request, groupID string) {
	if err := c.createExpense(w, r, groupID); err != nil {
		exceptions.WriteError(w, err)
	}
}

func (c *ExpensesController) createExpense(w http.ResponseWriter, r *http.Request, groupID string) error {
	var req api.CreateExpenseRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		return exceptions.BadRequest("invalid JSON body")
	}

	e, err := c.service.Create(r.Context(), groupID, req.PayerId, req.AmountCents, req.Description)
	if err != nil {
		var validationErr *expense.ValidationError
		if errors.As(err, &validationErr) {
			return exceptions.ValidationError("invalid expense", validationErr.Fields)
		}
		if errors.Is(err, expense.ErrGroupNotFound) {
			return exceptions.NotFound("group")
		}
		if errors.Is(err, expense.ErrPayerNotMember) {
			return exceptions.NotFound("payer")
		}
		return exceptions.ErrInternal.Wrap(err)
	}

	return writeJSON(w, http.StatusCreated, domainToAPIExpense(e))
}

// ListExpenses handles GET /groups/{groupId}/expenses.
func (c *ExpensesController) ListExpenses(w http.ResponseWriter, r *http.Request, groupID string) {
	if err := c.listExpenses(w, r, groupID); err != nil {
		exceptions.WriteError(w, err)
	}
}

func (c *ExpensesController) listExpenses(w http.ResponseWriter, r *http.Request, groupID string) error {
	expenses, err := c.service.List(r.Context(), groupID)
	if err != nil {
		if errors.Is(err, expense.ErrValidation) {
			return exceptions.ValidationError("invalid group", map[string]string{
				"groupId": "must not be empty",
			})
		}
		if errors.Is(err, expense.ErrGroupNotFound) {
			return exceptions.NotFound("group")
		}
		return exceptions.ErrInternal.Wrap(err)
	}

	return writeJSON(w, http.StatusOK, domainToAPIExpenses(expenses))
}

func domainToAPIExpenses(expenses []domain.Expense) []api.Expense {
	resp := make([]api.Expense, 0, len(expenses))
	for i := range expenses {
		resp = append(resp, domainToAPIExpense(&expenses[i]))
	}
	return resp
}

func domainToAPIExpense(e *domain.Expense) api.Expense {
	resp := api.Expense{
		Id:          e.ID,
		GroupId:     e.GroupID,
		PayerId:     e.PayerID,
		AmountCents: e.AmountCents,
		Description: e.Description,
	}
	if !e.CreatedAt.IsZero() {
		resp.CreatedAt = &e.CreatedAt
	}
	if !e.UpdatedAt.IsZero() {
		resp.UpdatedAt = &e.UpdatedAt
	}
	return resp
}
