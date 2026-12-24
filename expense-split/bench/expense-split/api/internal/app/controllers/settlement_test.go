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
	const internalProblem = `{"type":"about:blank#internal-error","title":"Internal Server Error","status":500,"detail":"An unexpected error occurred"}`

	tests := []struct {
		name        string
		balances    []domain.Balance
		err         error
		wantStatus  int
		wantContent string
		wantBody    string
	}{
		{
			name:        "GetSettlement_ShouldReturn200WithSignedAmountsInOrder_WhenGroupHasMembers",
			balances:    []domain.Balance{{MemberID: "zoe", AmountCents: 66}, {MemberID: "ana", AmountCents: -66}, {MemberID: "ben"}},
			wantStatus:  http.StatusOK,
			wantContent: "application/json",
			wantBody:    `[{"memberId":"zoe","amountCents":66},{"memberId":"ana","amountCents":-66},{"memberId":"ben","amountCents":0}]`,
		},
		{
			name:        "GetSettlement_ShouldReturn200WithEmptyArray_WhenGroupHasNoMember",
			balances:    nil,
			wantStatus:  http.StatusOK,
			wantContent: "application/json",
			wantBody:    `[]`,
		},
		{
			name:        "GetSettlement_ShouldReturn404_WhenGroupDoesNotExist",
			err:         settlement.ErrGroupNotFound,
			wantStatus:  http.StatusNotFound,
			wantContent: "application/problem+json",
			wantBody:    `{"type":"about:blank#not-found","title":"Not Found","status":404,"detail":"group not found"}`,
		},
		{
			name:        "GetSettlement_ShouldReturn500_WhenPayerIsNotAMember",
			err:         settlement.ErrPayerNotMember,
			wantStatus:  http.StatusInternalServerError,
			wantContent: "application/problem+json",
			wantBody:    internalProblem,
		},
		{
			name:        "GetSettlement_ShouldReturn500WithoutTheCause_WhenServiceFails",
			err:         errors.New("firestore: deadline exceeded"),
			wantStatus:  http.StatusInternalServerError,
			wantContent: "application/problem+json",
			wantBody:    internalProblem,
		},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			svc := mocks.NewMockSettlementService(t)
			svc.EXPECT().Settle(mock.Anything, "group-1").Return(tt.balances, tt.err).Once()
			c := controllers.NewSettlementController(svc)

			req := httptest.NewRequest(http.MethodGet, "/groups/group-1/settlement", http.NoBody)
			rr := httptest.NewRecorder()

			c.GetSettlement(rr, req, "group-1")

			require.Equal(t, tt.wantStatus, rr.Code)
			require.Equal(t, tt.wantContent, rr.Header().Get("Content-Type"))
			require.JSONEq(t, tt.wantBody, rr.Body.String())
		})
	}
}
