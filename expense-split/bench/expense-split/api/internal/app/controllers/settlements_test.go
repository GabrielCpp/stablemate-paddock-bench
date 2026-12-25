package controllers_test

import (
	"encoding/json"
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
	"example.com/expense-split/api/pkg/api"
)

func Test_SettlementsController_ShouldHandleGetSettlementScenarios(t *testing.T) {
	get := func(t *testing.T, balances []domain.Balance, err error) *httptest.ResponseRecorder {
		t.Helper()
		svc := mocks.NewMockSettlementsService(t)
		svc.EXPECT().Settle(mock.Anything, "group-1").Return(balances, err).Once()
		rr := httptest.NewRecorder()
		controllers.NewSettlementsController(svc).GetSettlement(
			rr, httptest.NewRequest(http.MethodGet, "/groups/group-1/settlement", nil), "group-1")
		return rr
	}

	t.Run("GetSettlement_ShouldReturn200WithSignedAmounts_WhenTheGroupHasBalances", func(t *testing.T) {
		// Wider than an int64, and still a plain JSON number.
		owed, ok := new(big.Int).SetString("18446744073709551614", 10)
		require.True(t, ok)
		rr := get(t, []domain.Balance{
			{GroupID: "group-1", MemberID: "member-1", AmountCents: owed},
			{GroupID: "group-1", MemberID: "member-2", AmountCents: new(big.Int).Neg(owed)},
		}, nil)

		require.Equal(t, http.StatusOK, rr.Code)
		// JSONEq reads numbers as float64, which would round these two.
		require.Equal(t, `[{"amountCents":18446744073709551614,"groupId":"group-1","memberId":"member-1"},`+
			`{"amountCents":-18446744073709551614,"groupId":"group-1","memberId":"member-2"}]`+"\n", rr.Body.String())
	})

	t.Run("GetSettlement_ShouldReturn200WithAnEmptyList_WhenTheGroupHasNoMember", func(t *testing.T) {
		rr := get(t, []domain.Balance{}, nil)

		require.Equal(t, http.StatusOK, rr.Code)
		require.JSONEq(t, `[]`, rr.Body.String())
	})

	t.Run("GetSettlement_ShouldReturn404Problem_WhenGroupNotFound", func(t *testing.T) {
		rr := get(t, nil, settlement.ErrGroupNotFound)

		require.Equal(t, http.StatusNotFound, rr.Code)
		require.Equal(t, "application/problem+json", rr.Header().Get("Content-Type"))
		var problem api.Error
		require.NoError(t, json.Unmarshal(rr.Body.Bytes(), &problem))
		require.Equal(t, "group not found", *problem.Detail)
	})

	t.Run("GetSettlement_ShouldReturn500_WhenServiceReturnsUnexpectedError", func(t *testing.T) {
		rr := get(t, nil, errors.New("store down"))

		require.Equal(t, http.StatusInternalServerError, rr.Code)
		require.NotContains(t, rr.Body.String(), "store down")
	})
}
