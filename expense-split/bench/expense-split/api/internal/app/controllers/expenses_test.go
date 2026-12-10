package controllers_test

import (
	"bytes"
	"encoding/json"
	"errors"
	"net/http"
	"net/http/httptest"
	"testing"
	"time"

	"github.com/stretchr/testify/mock"
	"github.com/stretchr/testify/require"

	"example.com/expense-split/api/internal/app/controllers"
	"example.com/expense-split/api/internal/app/controllers/mocks"
	"example.com/expense-split/api/internal/core/domain"
	"example.com/expense-split/api/internal/core/services/expense"
	"example.com/expense-split/api/pkg/api"
)

func Test_ExpensesController_ShouldHandleCreateExpenseScenarios(t *testing.T) {
	sampleExpense := &domain.Expense{
		ID:          "expense-1",
		GroupID:     "group-1",
		PayerID:     "member-1",
		AmountCents: 1500,
		Description: "Dinner",
		CreatedAt:   time.Date(2024, 1, 1, 0, 0, 0, 0, time.UTC),
		UpdatedAt:   time.Date(2024, 1, 1, 0, 0, 0, 0, time.UTC),
	}

	t.Run("CreateExpense_ShouldReturn201WithExpense_WhenInputIsValid", func(t *testing.T) {
		svc := mocks.NewMockExpensesService(t)
		svc.EXPECT().Create(mock.Anything, "group-1", "member-1", int64(1500), "Dinner").Return(sampleExpense, nil).Once()
		c := controllers.NewExpensesController(svc)

		body, err := json.Marshal(api.CreateExpenseRequest{PayerId: "member-1", AmountCents: 1500, Description: "Dinner"})
		require.NoError(t, err)

		req := httptest.NewRequest(http.MethodPost, "/groups/group-1/expenses", bytes.NewReader(body))
		rr := httptest.NewRecorder()

		c.CreateExpense(rr, req, "group-1")

		require.Equal(t, http.StatusCreated, rr.Code)
		var got api.Expense
		require.NoError(t, json.Unmarshal(rr.Body.Bytes(), &got))
		require.Equal(t, "expense-1", got.Id)
		require.Equal(t, "group-1", got.GroupId)
		require.Equal(t, "member-1", got.PayerId)
		require.Equal(t, int64(1500), got.AmountCents)
		require.Equal(t, "Dinner", got.Description)
	})

	t.Run("CreateExpense_ShouldReturn400_WhenAmountIsInvalid", func(t *testing.T) {
		svc := mocks.NewMockExpensesService(t)
		svc.EXPECT().Create(mock.Anything, "group-1", "member-1", int64(0), "Dinner").
			Return(nil, &expense.ValidationError{Fields: map[string]string{"amountCents": "must be a positive integer"}}).Once()
		c := controllers.NewExpensesController(svc)

		body, err := json.Marshal(api.CreateExpenseRequest{PayerId: "member-1", AmountCents: 0, Description: "Dinner"})
		require.NoError(t, err)

		req := httptest.NewRequest(http.MethodPost, "/groups/group-1/expenses", bytes.NewReader(body))
		rr := httptest.NewRecorder()

		c.CreateExpense(rr, req, "group-1")

		require.Equal(t, http.StatusBadRequest, rr.Code)
	})

	t.Run("CreateExpense_ShouldNameOnlyTheInvalidFields_WhenAmountIsInvalidButOthersAreValid", func(t *testing.T) {
		svc := mocks.NewMockExpensesService(t)
		svc.EXPECT().Create(mock.Anything, "group-1", "member-1", int64(0), "Dinner").
			Return(nil, &expense.ValidationError{Fields: map[string]string{"amountCents": "must be a positive integer"}}).Once()
		c := controllers.NewExpensesController(svc)

		body, err := json.Marshal(api.CreateExpenseRequest{PayerId: "member-1", AmountCents: 0, Description: "Dinner"})
		require.NoError(t, err)

		req := httptest.NewRequest(http.MethodPost, "/groups/group-1/expenses", bytes.NewReader(body))
		rr := httptest.NewRecorder()

		c.CreateExpense(rr, req, "group-1")

		require.Equal(t, http.StatusBadRequest, rr.Code)
		respBody := rr.Body.String()
		require.Contains(t, respBody, "amountCents")
		require.NotContains(t, respBody, "payerId")
		require.NotContains(t, respBody, "description")
	})

	t.Run("CreateExpense_ShouldReturn404_WhenGroupDoesNotExist", func(t *testing.T) {
		svc := mocks.NewMockExpensesService(t)
		svc.EXPECT().Create(mock.Anything, "missing", "member-1", int64(1500), "Dinner").Return(nil, expense.ErrGroupNotFound).Once()
		c := controllers.NewExpensesController(svc)

		body, err := json.Marshal(api.CreateExpenseRequest{PayerId: "member-1", AmountCents: 1500, Description: "Dinner"})
		require.NoError(t, err)

		req := httptest.NewRequest(http.MethodPost, "/groups/missing/expenses", bytes.NewReader(body))
		rr := httptest.NewRecorder()

		c.CreateExpense(rr, req, "missing")

		require.Equal(t, http.StatusNotFound, rr.Code)
	})

	t.Run("CreateExpense_ShouldReturn404_WhenPayerIsNotAMember", func(t *testing.T) {
		svc := mocks.NewMockExpensesService(t)
		svc.EXPECT().Create(mock.Anything, "group-1", "stranger", int64(1500), "Dinner").Return(nil, expense.ErrPayerNotMember).Once()
		c := controllers.NewExpensesController(svc)

		body, err := json.Marshal(api.CreateExpenseRequest{PayerId: "stranger", AmountCents: 1500, Description: "Dinner"})
		require.NoError(t, err)

		req := httptest.NewRequest(http.MethodPost, "/groups/group-1/expenses", bytes.NewReader(body))
		rr := httptest.NewRecorder()

		c.CreateExpense(rr, req, "group-1")

		require.Equal(t, http.StatusNotFound, rr.Code)
	})

	t.Run("CreateExpense_ShouldReturn500_WhenServiceFailsUnexpectedly", func(t *testing.T) {
		svc := mocks.NewMockExpensesService(t)
		svc.EXPECT().Create(mock.Anything, "group-1", "member-1", int64(1500), "Dinner").Return(nil, errors.New("boom")).Once()
		c := controllers.NewExpensesController(svc)

		body, err := json.Marshal(api.CreateExpenseRequest{PayerId: "member-1", AmountCents: 1500, Description: "Dinner"})
		require.NoError(t, err)

		req := httptest.NewRequest(http.MethodPost, "/groups/group-1/expenses", bytes.NewReader(body))
		rr := httptest.NewRecorder()

		c.CreateExpense(rr, req, "group-1")

		require.Equal(t, http.StatusInternalServerError, rr.Code)
	})

	t.Run("CreateExpense_ShouldReturn400_WhenBodyIsInvalidJSON", func(t *testing.T) {
		svc := mocks.NewMockExpensesService(t)
		c := controllers.NewExpensesController(svc)

		req := httptest.NewRequest(http.MethodPost, "/groups/group-1/expenses", bytes.NewReader([]byte("{")))
		rr := httptest.NewRecorder()

		c.CreateExpense(rr, req, "group-1")

		require.Equal(t, http.StatusBadRequest, rr.Code)
	})
}

func Test_ExpensesController_ShouldHandleListExpensesScenarios(t *testing.T) {
	sampleExpenses := []domain.Expense{
		{
			ID: "expense-2", GroupID: "group-1", PayerID: "member-2",
			AmountCents: 2500, Description: "Taxi",
			CreatedAt: time.Date(2024, 1, 2, 0, 0, 0, 0, time.UTC),
			UpdatedAt: time.Date(2024, 1, 2, 0, 0, 0, 0, time.UTC),
		},
		{
			ID: "expense-1", GroupID: "group-1", PayerID: "member-1",
			AmountCents: 1500, Description: "Dinner",
			CreatedAt: time.Date(2024, 1, 1, 0, 0, 0, 0, time.UTC),
			UpdatedAt: time.Date(2024, 1, 1, 0, 0, 0, 0, time.UTC),
		},
	}

	t.Run("ListExpenses_ShouldReturn200WithExpenses_WhenGroupHasExpenses", func(t *testing.T) {
		svc := mocks.NewMockExpensesService(t)
		svc.EXPECT().List(mock.Anything, "group-1").Return(sampleExpenses, nil).Once()
		c := controllers.NewExpensesController(svc)

		req := httptest.NewRequest(http.MethodGet, "/groups/group-1/expenses", nil)
		rr := httptest.NewRecorder()

		c.ListExpenses(rr, req, "group-1")

		require.Equal(t, http.StatusOK, rr.Code)
		var got []api.Expense
		require.NoError(t, json.Unmarshal(rr.Body.Bytes(), &got))
		require.Len(t, got, 2)
		require.Equal(t, "expense-2", got[0].Id)
		require.Equal(t, "member-2", got[0].PayerId)
		require.Equal(t, int64(2500), got[0].AmountCents)
		require.Equal(t, "expense-1", got[1].Id)
		require.Equal(t, "member-1", got[1].PayerId)
		require.Equal(t, int64(1500), got[1].AmountCents)
	})

	t.Run("ListExpenses_ShouldReturn200WithEmptyArray_WhenGroupHasNoExpenses", func(t *testing.T) {
		svc := mocks.NewMockExpensesService(t)
		svc.EXPECT().List(mock.Anything, "group-1").Return([]domain.Expense{}, nil).Once()
		c := controllers.NewExpensesController(svc)

		req := httptest.NewRequest(http.MethodGet, "/groups/group-1/expenses", nil)
		rr := httptest.NewRecorder()

		c.ListExpenses(rr, req, "group-1")

		require.Equal(t, http.StatusOK, rr.Code)
		var got []api.Expense
		require.NoError(t, json.Unmarshal(rr.Body.Bytes(), &got))
		require.Empty(t, got)
	})

	t.Run("ListExpenses_ShouldReturn404_WhenGroupDoesNotExist", func(t *testing.T) {
		svc := mocks.NewMockExpensesService(t)
		svc.EXPECT().List(mock.Anything, "missing").Return(nil, expense.ErrGroupNotFound).Once()
		c := controllers.NewExpensesController(svc)

		req := httptest.NewRequest(http.MethodGet, "/groups/missing/expenses", nil)
		rr := httptest.NewRecorder()

		c.ListExpenses(rr, req, "missing")

		require.Equal(t, http.StatusNotFound, rr.Code)
	})

	t.Run("ListExpenses_ShouldReturn400_WhenGroupIDIsBlank", func(t *testing.T) {
		svc := mocks.NewMockExpensesService(t)
		svc.EXPECT().List(mock.Anything, "   ").Return(nil, expense.ErrValidation).Once()
		c := controllers.NewExpensesController(svc)

		req := httptest.NewRequest(http.MethodGet, "/groups/blank/expenses", nil)
		rr := httptest.NewRecorder()

		c.ListExpenses(rr, req, "   ")

		require.Equal(t, http.StatusBadRequest, rr.Code)
	})

	t.Run("ListExpenses_ShouldReturn500_WhenServiceFailsUnexpectedly", func(t *testing.T) {
		svc := mocks.NewMockExpensesService(t)
		svc.EXPECT().List(mock.Anything, "group-1").Return(nil, errors.New("boom")).Once()
		c := controllers.NewExpensesController(svc)

		req := httptest.NewRequest(http.MethodGet, "/groups/group-1/expenses", nil)
		rr := httptest.NewRecorder()

		c.ListExpenses(rr, req, "group-1")

		require.Equal(t, http.StatusInternalServerError, rr.Code)
	})
}
