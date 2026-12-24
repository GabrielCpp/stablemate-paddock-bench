package settlement_test

import (
	"errors"
	"testing"

	"github.com/stretchr/testify/mock"
	"github.com/stretchr/testify/require"
	"go.uber.org/zap/zaptest"

	"example.com/expense-split/api/internal/core/domain"
	"example.com/expense-split/api/internal/core/services/settlement"
	"example.com/expense-split/api/internal/core/services/settlement/mocks"
	"example.com/expense-split/api/internal/io/db"
)

func Test_Service_Settle_ShouldHandleSettleScenarios(t *testing.T) {
	infraErr := errors.New("firestore: deadline exceeded")
	group := &domain.Group{ID: "group-1"}
	alice := domain.Member{ID: "alice", GroupID: "group-1"}
	bob := domain.Member{ID: "bob", GroupID: "group-1"}

	type ports struct {
		groups   *mocks.MockGroupRepository
		expenses *mocks.MockExpenseRepository
		members  *mocks.MockMemberRepository
	}
	setup := func(t *testing.T) (ports, *settlement.Service) {
		t.Helper()
		p := ports{mocks.NewMockGroupRepository(t), mocks.NewMockExpenseRepository(t), mocks.NewMockMemberRepository(t)}
		return p, settlement.NewService(p.groups, p.expenses, p.members, zaptest.NewLogger(t))
	}

	// Members read first could miss somebody who joined and paid between the two reads.
	t.Run("ShouldReadExpensesBeforeMembers_WhenGroupExists", func(t *testing.T) {
		p, svc := setup(t)
		p.groups.EXPECT().Get(mock.Anything, "group-1").Return(group, nil).Once()
		expensesRead := p.expenses.EXPECT().ListByGroup(mock.Anything, "group-1").
			Return([]domain.Expense{{ID: "expense-1", PayerID: "bob", AmountCents: 101}}, nil).Once()
		p.members.EXPECT().ListByGroup(mock.Anything, "group-1").
			Return([]domain.Member{alice, bob}, nil).Once().NotBefore(expensesRead)

		got, err := svc.Settle(t.Context(), "group-1")

		require.NoError(t, err)
		require.Equal(t, []domain.Balance{{MemberID: "alice", AmountCents: -50}, {MemberID: "bob", AmountCents: 50}}, got)
	})

	t.Run("ShouldReturnZeroes_WhenGroupHasNoExpense", func(t *testing.T) {
		p, svc := setup(t)
		p.groups.EXPECT().Get(mock.Anything, "group-1").Return(group, nil).Once()
		p.expenses.EXPECT().ListByGroup(mock.Anything, "group-1").Return([]domain.Expense{}, nil).Once()
		p.members.EXPECT().ListByGroup(mock.Anything, "group-1").Return([]domain.Member{alice, bob}, nil).Once()

		got, err := svc.Settle(t.Context(), "group-1")

		require.NoError(t, err)
		require.Equal(t, []domain.Balance{{MemberID: "alice"}, {MemberID: "bob"}}, got)
	})

	t.Run("ShouldReturnEmpty_WhenGroupHasNoMember", func(t *testing.T) {
		p, svc := setup(t)
		p.groups.EXPECT().Get(mock.Anything, "group-1").Return(group, nil).Once()
		p.expenses.EXPECT().ListByGroup(mock.Anything, "group-1").Return([]domain.Expense{}, nil).Once()
		p.members.EXPECT().ListByGroup(mock.Anything, "group-1").Return([]domain.Member{}, nil).Once()

		got, err := svc.Settle(t.Context(), "group-1")

		require.NoError(t, err)
		require.Equal(t, []domain.Balance{}, got)
	})

	t.Run("ShouldReturnErrGroupNotFound_WhenGroupDoesNotExist", func(t *testing.T) {
		p, svc := setup(t)
		p.groups.EXPECT().Get(mock.Anything, "missing").Return(nil, db.ErrNotFound).Once()

		got, err := svc.Settle(t.Context(), "missing")

		require.ErrorIs(t, err, settlement.ErrGroupNotFound)
		require.Nil(t, got)
	})

	t.Run("ShouldReturnErrPayerNotMember_WhenPayerIsNotListed", func(t *testing.T) {
		p, svc := setup(t)
		p.groups.EXPECT().Get(mock.Anything, "group-1").Return(group, nil).Once()
		p.expenses.EXPECT().ListByGroup(mock.Anything, "group-1").
			Return([]domain.Expense{{ID: "expense-1", PayerID: "stranger", AmountCents: 100}}, nil).Once()
		p.members.EXPECT().ListByGroup(mock.Anything, "group-1").Return([]domain.Member{alice}, nil).Once()

		got, err := svc.Settle(t.Context(), "group-1")

		require.ErrorIs(t, err, settlement.ErrPayerNotMember)
		require.Nil(t, got)
	})

	t.Run("ShouldReturnUnderlyingError_WhenGroupLookupFails", func(t *testing.T) {
		p, svc := setup(t)
		p.groups.EXPECT().Get(mock.Anything, "group-1").Return(nil, infraErr).Once()

		got, err := svc.Settle(t.Context(), "group-1")

		require.ErrorIs(t, err, infraErr)
		require.Nil(t, got)
	})

	t.Run("ShouldReturnUnderlyingError_WhenExpensesCannotBeRead", func(t *testing.T) {
		p, svc := setup(t)
		p.groups.EXPECT().Get(mock.Anything, "group-1").Return(group, nil).Once()
		p.expenses.EXPECT().ListByGroup(mock.Anything, "group-1").Return(nil, infraErr).Once()

		got, err := svc.Settle(t.Context(), "group-1")

		require.ErrorIs(t, err, infraErr)
		require.Nil(t, got)
	})

	t.Run("ShouldReturnUnderlyingError_WhenMembersCannotBeRead", func(t *testing.T) {
		p, svc := setup(t)
		p.groups.EXPECT().Get(mock.Anything, "group-1").Return(group, nil).Once()
		p.expenses.EXPECT().ListByGroup(mock.Anything, "group-1").Return([]domain.Expense{}, nil).Once()
		p.members.EXPECT().ListByGroup(mock.Anything, "group-1").Return(nil, infraErr).Once()

		got, err := svc.Settle(t.Context(), "group-1")

		require.ErrorIs(t, err, infraErr)
		require.Nil(t, got)
	})
}
