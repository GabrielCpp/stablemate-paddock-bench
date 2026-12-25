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

func Test_SettlementController_ShouldHandleGetSettlementScenarios(t *testing.T) {
	cases := map[string]struct {
		balances   []domain.Balance
		err        error
		wantStatus int
		wantBody   string
	}{
		"ShouldReturn200WithSignedAmounts_WhenGroupHasMembers": {
			balances: []domain.Balance{
				{MemberID: "ana", GroupID: "group-1", AmountCents: big.NewInt(66)},
				{MemberID: "ben", GroupID: "group-1", AmountCents: big.NewInt(-66)},
				{MemberID: "chloe", GroupID: "group-1", AmountCents: new(big.Int)},
			},
			wantStatus: http.StatusOK,
			wantBody: `[{"memberId":"ana","groupId":"group-1","amountCents":66},
				{"memberId":"ben","groupId":"group-1","amountCents":-66},
				{"memberId":"chloe","groupId":"group-1","amountCents":0}]`,
		},
		"ShouldReturn200WithEmptyArray_WhenGroupHasNoMembers": {
			balances:   []domain.Balance{},
			wantStatus: http.StatusOK,
			wantBody:   `[]`,
		},
		"ShouldReturn404_WhenGroupDoesNotExist": {
			err:        settlement.ErrGroupNotFound,
			wantStatus: http.StatusNotFound,
			wantBody:   `{"type":"about:blank#not-found","title":"Not Found","status":404,"detail":"group not found"}`,
		},
		"ShouldReturn500WithoutTheCause_WhenServiceFailsUnexpectedly": {
			err:        errors.New("boom"),
			wantStatus: http.StatusInternalServerError,
			wantBody: `{"type":"about:blank#internal-error","title":"Internal Server Error","status":500,
				"detail":"An unexpected error occurred"}`,
		},
	}

	for name, tc := range cases {
		t.Run(name, func(t *testing.T) {
			svc := mocks.NewMockSettlementService(t)
			svc.EXPECT().Settle(mock.Anything, "group-1").Return(tc.balances, tc.err).Once()

			req := httptest.NewRequest(http.MethodGet, "/groups/group-1/settlement", nil)
			rr := httptest.NewRecorder()
			controllers.NewSettlementController(svc).GetSettlement(rr, req, "group-1")

			require.Equal(t, tc.wantStatus, rr.Code)
			require.JSONEq(t, tc.wantBody, rr.Body.String())
		})
	}
}
