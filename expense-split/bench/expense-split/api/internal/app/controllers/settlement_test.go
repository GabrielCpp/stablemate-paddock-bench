package controllers_test

import (
	"errors"
	"math/big"
	"net/http"
	"net/http/httptest"
	"testing"

	"github.com/stretchr/testify/mock"
	"github.com/stretchr/testify/require"

	"example.com/expense-split/api/internal/app/controllers"
	"example.com/expense-split/api/internal/app/controllers/mocks"
	"example.com/expense-split/api/internal/core/domain"
	"example.com/expense-split/api/internal/core/services/settlement"
)

func getSettlement(t *testing.T, balances []domain.Balance, failure error) *httptest.ResponseRecorder {
	t.Helper()
	svc := mocks.NewMockSettlementService(t)
	svc.EXPECT().Settle(mock.Anything, "group-1").Return(balances, failure).Once()
	rr := httptest.NewRecorder()
	req := httptest.NewRequest(http.MethodGet, "/groups/group-1/settlement", nil)

	controllers.NewSettlementController(svc).GetSettlement(rr, req, "group-1")

	return rr
}

func Test_SettlementController_ShouldHandleGetSettlementScenarios(t *testing.T) {
	t.Run("ShouldReturn200WithBalances_WhenTheGroupIsSettled", func(t *testing.T) {
		rr := getSettlement(t, []domain.Balance{{MemberID: "a", AmountCents: big.NewInt(66)}, {MemberID: "b", AmountCents: big.NewInt(-33)}, {MemberID: "c", AmountCents: big.NewInt(-33)}}, nil)

		require.Equal(t, http.StatusOK, rr.Code)
		require.JSONEq(t, `[{"memberId":"a","amountCents":66},{"memberId":"b","amountCents":-33},{"memberId":"c","amountCents":-33}]`, rr.Body.String())
	})

	t.Run("ShouldReturnEmptyArray_WhenThereIsNoBalance", func(t *testing.T) {
		rr := getSettlement(t, []domain.Balance{}, nil)

		require.Equal(t, http.StatusOK, rr.Code)
		require.JSONEq(t, `[]`, rr.Body.String())
	})

	t.Run("ShouldReturn404Problem_WhenTheGroupIsUnknown", func(t *testing.T) {
		rr := getSettlement(t, nil, settlement.ErrGroupNotFound)

		require.Equal(t, http.StatusNotFound, rr.Code)
		require.Equal(t, "application/problem+json", rr.Header().Get("Content-Type"))
		require.JSONEq(t, `{"type":"about:blank#not-found","title":"Not Found","status":404,"detail":"group not found"}`, rr.Body.String())
	})

	t.Run("ShouldReturn500WithoutTheCause_WhenTheServiceFails", func(t *testing.T) {
		rr := getSettlement(t, nil, errors.New("boom"))

		require.Equal(t, http.StatusInternalServerError, rr.Code)
		require.Contains(t, rr.Body.String(), "An unexpected error occurred")
		require.NotContains(t, rr.Body.String(), "boom")
	})
}
