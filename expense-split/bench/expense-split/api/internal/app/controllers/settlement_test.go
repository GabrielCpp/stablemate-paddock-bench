package controllers_test

import (
	"encoding/json"
	"errors"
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

func Test_SettlementController_ShouldHandleGetSettlementScenarios(t *testing.T) {
	sampleBalances := []domain.Balance{
		{MemberID: "member-1", GroupID: "group-1", AmountCents: 500, Owed: true},
		{MemberID: "member-2", GroupID: "group-1", AmountCents: 500, Owed: false},
	}

	t.Run("GetSettlement_ShouldReturn200WithBalances_WhenGroupExists", func(t *testing.T) {
		svc := mocks.NewMockSettlementService(t)
		svc.EXPECT().Settle(mock.Anything, "group-1").Return(sampleBalances, nil).Once()
		c := controllers.NewSettlementController(svc)

		req := httptest.NewRequest(http.MethodGet, "/groups/group-1/settlement", nil)
		rr := httptest.NewRecorder()

		c.GetSettlement(rr, req, "group-1")

		require.Equal(t, http.StatusOK, rr.Code)
		var got []api.Balance
		require.NoError(t, json.Unmarshal(rr.Body.Bytes(), &got))
		require.Len(t, got, 2)
		require.Equal(t, "member-1", got[0].MemberId)
		require.Equal(t, "group-1", got[0].GroupId)
		require.Equal(t, int64(500), got[0].AmountCents)
		require.True(t, got[0].Owed)
		require.Equal(t, "member-2", got[1].MemberId)
		require.False(t, got[1].Owed)
	})

	t.Run("GetSettlement_ShouldReturn404_WhenGroupDoesNotExist", func(t *testing.T) {
		svc := mocks.NewMockSettlementService(t)
		svc.EXPECT().Settle(mock.Anything, "missing").Return(nil, settlement.ErrGroupNotFound).Once()
		c := controllers.NewSettlementController(svc)

		req := httptest.NewRequest(http.MethodGet, "/groups/missing/settlement", nil)
		rr := httptest.NewRecorder()

		c.GetSettlement(rr, req, "missing")

		require.Equal(t, http.StatusNotFound, rr.Code)
	})

	t.Run("GetSettlement_ShouldReturn400_WhenGroupIDIsEmpty", func(t *testing.T) {
		svc := mocks.NewMockSettlementService(t)
		svc.EXPECT().Settle(mock.Anything, "").Return(nil, settlement.ErrValidation).Once()
		c := controllers.NewSettlementController(svc)

		req := httptest.NewRequest(http.MethodGet, "/groups//settlement", nil)
		rr := httptest.NewRecorder()

		c.GetSettlement(rr, req, "")

		require.Equal(t, http.StatusBadRequest, rr.Code)
	})

	t.Run("GetSettlement_ShouldReturn500_WhenServiceFailsUnexpectedly", func(t *testing.T) {
		svc := mocks.NewMockSettlementService(t)
		svc.EXPECT().Settle(mock.Anything, "group-1").Return(nil, errors.New("boom")).Once()
		c := controllers.NewSettlementController(svc)

		req := httptest.NewRequest(http.MethodGet, "/groups/group-1/settlement", nil)
		rr := httptest.NewRecorder()

		c.GetSettlement(rr, req, "group-1")

		require.Equal(t, http.StatusInternalServerError, rr.Code)
	})
}
