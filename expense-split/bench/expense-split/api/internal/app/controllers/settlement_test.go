package controllers_test

import (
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
)

func Test_SettlementController_ShouldHandleGetSettlementScenarios(t *testing.T) {
	tests := []struct {
		name            string
		balances        []domain.Balance
		err             error
		wantStatus      int
		wantContentType string
		wantBody        string
	}{
		{
			name:            "ShouldReturn200WithSignedBalances_WhenGroupHasMembers",
			balances:        []domain.Balance{{MemberID: "ben", AmountCents: 133}, {MemberID: "ana", AmountCents: -133}},
			wantStatus:      http.StatusOK,
			wantContentType: "application/json",
			wantBody:        `[{"memberId":"ben","amountCents":133},{"memberId":"ana","amountCents":-133}]`,
		},
		{
			name:            "ShouldReturn200WithEmptyArray_WhenThereIsNoBalance",
			wantStatus:      http.StatusOK,
			wantContentType: "application/json",
			wantBody:        `[]`,
		},
		{
			name:            "ShouldReturn404Problem_WhenGroupDoesNotExist",
			err:             settlement.ErrGroupNotFound,
			wantStatus:      http.StatusNotFound,
			wantContentType: "application/problem+json",
			wantBody:        `{"type":"about:blank#not-found","title":"Not Found","status":404,"detail":"group not found"}`,
		},
		{
			name:            "ShouldReturn500WithoutTheCause_WhenServiceFails",
			err:             errors.New("firestore: deadline exceeded"),
			wantStatus:      http.StatusInternalServerError,
			wantContentType: "application/problem+json",
			wantBody:        `{"type":"about:blank#internal-error","title":"Internal Server Error","status":500,"detail":"An unexpected error occurred"}`,
		},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			svc := mocks.NewMockSettlementService(t)
			svc.EXPECT().Settle(mock.Anything, "group-1").Return(tt.balances, tt.err).Once()

			req := httptest.NewRequest(http.MethodGet, "/groups/group-1/settlement", nil)
			rr := httptest.NewRecorder()
			controllers.NewSettlementController(svc).GetSettlement(rr, req, "group-1")

			require.Equal(t, tt.wantStatus, rr.Code)
			require.Equal(t, tt.wantContentType, rr.Header().Get("Content-Type"))
			require.JSONEq(t, tt.wantBody, rr.Body.String())
		})
	}
}
