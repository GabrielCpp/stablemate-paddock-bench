package settlement_test

import (
	"errors"
	"testing"
	"time"

	"github.com/stretchr/testify/mock"
	"github.com/stretchr/testify/require"
	"go.uber.org/zap/zaptest"

	"example.com/expense-split/api/internal/core/domain"
	"example.com/expense-split/api/internal/core/services/settlement"
	"example.com/expense-split/api/internal/core/services/settlement/mocks"
	"example.com/expense-split/api/internal/io/db"
)

func Test_Service_Settle_ShouldHandleSettleScenarios(t *testing.T) {
	logger := zaptest.NewLogger(t)

	t1 := time.Date(2024, 1, 1, 0, 0, 0, 0, time.UTC)
	t2 := time.Date(2024, 1, 2, 0, 0, 0, 0, time.UTC)
	t3 := time.Date(2024, 1, 3, 0, 0, 0, 0, time.UTC)

	memberA := domain.Member{ID: "member-a", GroupID: "group-1", Name: "Alice", CreatedAt: t1}
	memberB := domain.Member{ID: "member-b", GroupID: "group-1", Name: "Bob", CreatedAt: t2}
	memberC := domain.Member{ID: "member-c", GroupID: "group-1", Name: "Carol", CreatedAt: t3}

	sumBalances := func(balances []domain.Balance) int64 {
		var total int64
		for _, b := range balances {
			if b.Owed {
				total += b.AmountCents
			} else {
				total -= b.AmountCents
			}
		}
		return total
	}

	t.Run("ShouldReturnBalancesSummingToZero_WhenExpensesSplitEvenly", func(t *testing.T) {
		groupRepo := mocks.NewMockGroupRepository(t)
		memberRepo := mocks.NewMockMemberRepository(t)
		expenseRepo := mocks.NewMockExpenseRepository(t)

		groupRepo.EXPECT().Get(mock.Anything, "group-1").Return(&domain.Group{ID: "group-1"}, nil).Once()
		memberRepo.EXPECT().ListByGroup(mock.Anything, "group-1").Return([]domain.Member{memberB, memberA, memberC}, nil).Once()
		expenseRepo.EXPECT().ListByGroup(mock.Anything, "group-1").Return([]domain.Expense{
			{ID: "expense-1", GroupID: "group-1", PayerID: "member-a", AmountCents: 900},
		}, nil).Once()

		svc := settlement.NewService(groupRepo, memberRepo, expenseRepo, logger)
		balances, err := svc.Settle(t.Context(), "group-1")

		require.NoError(t, err)
		require.Len(t, balances, 3)
		require.Equal(t, int64(0), sumBalances(balances))

		byID := make(map[string]domain.Balance, len(balances))
		for _, b := range balances {
			byID[b.MemberID] = b
		}
		require.Equal(t, domain.Balance{MemberID: "member-a", GroupID: "group-1", AmountCents: 600, Owed: true}, byID["member-a"])
		require.Equal(t, domain.Balance{MemberID: "member-b", GroupID: "group-1", AmountCents: 300, Owed: false}, byID["member-b"])
		require.Equal(t, domain.Balance{MemberID: "member-c", GroupID: "group-1", AmountCents: 300, Owed: false}, byID["member-c"])
	})

	t.Run("ShouldAssignLeftoverCentsStartingFromPayerInCreatedAtOrder_WhenAmountNotEvenlyDivisible", func(t *testing.T) {
		groupRepo := mocks.NewMockGroupRepository(t)
		memberRepo := mocks.NewMockMemberRepository(t)
		expenseRepo := mocks.NewMockExpenseRepository(t)

		groupRepo.EXPECT().Get(mock.Anything, "group-1").Return(&domain.Group{ID: "group-1"}, nil).Once()
		// Member order (by CreatedAt): A, B, C. Payer is B (index 1).
		memberRepo.EXPECT().ListByGroup(mock.Anything, "group-1").Return([]domain.Member{memberC, memberA, memberB}, nil).Once()
		// 1000 / 3 = 333 base, remainder 1 -> extra cent goes to payer (B, index 1).
		expenseRepo.EXPECT().ListByGroup(mock.Anything, "group-1").Return([]domain.Expense{
			{ID: "expense-1", GroupID: "group-1", PayerID: "member-b", AmountCents: 1000},
		}, nil).Once()

		svc := settlement.NewService(groupRepo, memberRepo, expenseRepo, logger)
		balances, err := svc.Settle(t.Context(), "group-1")

		require.NoError(t, err)
		require.Equal(t, int64(0), sumBalances(balances))

		byID := make(map[string]domain.Balance, len(balances))
		for _, b := range balances {
			byID[b.MemberID] = b
		}
		// A: paid 0, share 333 -> owes 333
		require.Equal(t, domain.Balance{MemberID: "member-a", GroupID: "group-1", AmountCents: 333, Owed: false}, byID["member-a"])
		// B: paid 1000, share 334 (333 base + 1 leftover) -> owed 666
		require.Equal(t, domain.Balance{MemberID: "member-b", GroupID: "group-1", AmountCents: 666, Owed: true}, byID["member-b"])
		// C: paid 0, share 333 -> owes 333
		require.Equal(t, domain.Balance{MemberID: "member-c", GroupID: "group-1", AmountCents: 333, Owed: false}, byID["member-c"])
	})

	t.Run("ShouldReturnZeroBalanceForEveryMember_WhenNoExpensesRecorded", func(t *testing.T) {
		groupRepo := mocks.NewMockGroupRepository(t)
		memberRepo := mocks.NewMockMemberRepository(t)
		expenseRepo := mocks.NewMockExpenseRepository(t)

		groupRepo.EXPECT().Get(mock.Anything, "group-1").Return(&domain.Group{ID: "group-1"}, nil).Once()
		memberRepo.EXPECT().ListByGroup(mock.Anything, "group-1").Return([]domain.Member{memberA, memberB}, nil).Once()
		expenseRepo.EXPECT().ListByGroup(mock.Anything, "group-1").Return([]domain.Expense{}, nil).Once()

		svc := settlement.NewService(groupRepo, memberRepo, expenseRepo, logger)
		balances, err := svc.Settle(t.Context(), "group-1")

		require.NoError(t, err)
		require.Len(t, balances, 2)
		for _, b := range balances {
			require.Equal(t, int64(0), b.AmountCents)
			require.True(t, b.Owed)
		}
	})

	t.Run("ShouldReturnErrGroupNotFound_WhenGroupDoesNotExist", func(t *testing.T) {
		groupRepo := mocks.NewMockGroupRepository(t)
		memberRepo := mocks.NewMockMemberRepository(t)
		expenseRepo := mocks.NewMockExpenseRepository(t)

		groupRepo.EXPECT().Get(mock.Anything, "missing").Return(nil, db.ErrNotFound).Once()

		svc := settlement.NewService(groupRepo, memberRepo, expenseRepo, logger)
		balances, err := svc.Settle(t.Context(), "missing")

		require.ErrorIs(t, err, settlement.ErrGroupNotFound)
		require.Nil(t, balances)
	})

	t.Run("ShouldReturnErrValidation_WhenGroupIDIsBlank", func(t *testing.T) {
		groupRepo := mocks.NewMockGroupRepository(t)
		memberRepo := mocks.NewMockMemberRepository(t)
		expenseRepo := mocks.NewMockExpenseRepository(t)

		svc := settlement.NewService(groupRepo, memberRepo, expenseRepo, logger)
		balances, err := svc.Settle(t.Context(), "   ")

		require.ErrorIs(t, err, settlement.ErrValidation)
		require.Nil(t, balances)
	})

	t.Run("ShouldNetMultipleExpensesAcrossMultiplePayers_WhenSettlingAggregateData", func(t *testing.T) {
		groupRepo := mocks.NewMockGroupRepository(t)
		memberRepo := mocks.NewMockMemberRepository(t)
		expenseRepo := mocks.NewMockExpenseRepository(t)

		groupRepo.EXPECT().Get(mock.Anything, "group-1").Return(&domain.Group{ID: "group-1"}, nil).Once()
		memberRepo.EXPECT().ListByGroup(mock.Anything, "group-1").Return([]domain.Member{memberA, memberB, memberC}, nil).Once()
		expenseRepo.EXPECT().ListByGroup(mock.Anything, "group-1").Return([]domain.Expense{
			{ID: "expense-1", GroupID: "group-1", PayerID: "member-a", AmountCents: 300},
			{ID: "expense-2", GroupID: "group-1", PayerID: "member-b", AmountCents: 600},
		}, nil).Once()

		svc := settlement.NewService(groupRepo, memberRepo, expenseRepo, logger)
		balances, err := svc.Settle(t.Context(), "group-1")

		require.NoError(t, err)
		require.Equal(t, int64(0), sumBalances(balances))

		byID := make(map[string]domain.Balance, len(balances))
		for _, b := range balances {
			byID[b.MemberID] = b
		}
		// Expense 1 (300) splits 100/100/100; expense 2 (600) splits 200/200/200. Each member's
		// total share is 300. Paid: A=300, B=600, C=0. Net = paid - share: A=0, B=+300, C=-300.
		require.Equal(t, domain.Balance{MemberID: "member-a", GroupID: "group-1", AmountCents: 0, Owed: true}, byID["member-a"])
		require.Equal(t, domain.Balance{MemberID: "member-b", GroupID: "group-1", AmountCents: 300, Owed: true}, byID["member-b"])
		require.Equal(t, domain.Balance{MemberID: "member-c", GroupID: "group-1", AmountCents: 300, Owed: false}, byID["member-c"])
	})

	t.Run("ShouldReturnUnderlyingError_WhenGroupLookupFailsForNonNotFoundReason", func(t *testing.T) {
		groupRepo := mocks.NewMockGroupRepository(t)
		memberRepo := mocks.NewMockMemberRepository(t)
		expenseRepo := mocks.NewMockExpenseRepository(t)

		infraErr := errors.New("firestore: deadline exceeded")
		groupRepo.EXPECT().Get(mock.Anything, "group-1").Return(nil, infraErr).Once()

		svc := settlement.NewService(groupRepo, memberRepo, expenseRepo, logger)
		balances, err := svc.Settle(t.Context(), "group-1")

		require.ErrorIs(t, err, infraErr)
		require.NotErrorIs(t, err, settlement.ErrGroupNotFound)
		require.Nil(t, balances)
	})
}
