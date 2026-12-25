package settlement_test

import (
	"context"
	"errors"
	"fmt"
	"math"
	"math/big"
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

// joined builds a member of group-1 who joined on the given day.
func joined(id string, day int) domain.Member {
	return domain.Member{ID: id, GroupID: "group-1", CreatedAt: time.Date(2024, 1, day, 0, 0, 0, 0, time.UTC)}
}

func paid(payerID string, amountCents int64) domain.Expense {
	return domain.Expense{GroupID: "group-1", PayerID: payerID, AmountCents: amountCents}
}

// owes writes a balance of group-1 the way written does. Two equal big.Ints can differ inside, so
// balances are compared as text.
func owes(memberID string, amountCents any) string {
	return fmt.Sprintf("group-1 %s %v", memberID, amountCents)
}

func written(balances []domain.Balance) []string {
	lines := make([]string, 0, len(balances))
	for _, b := range balances {
		lines = append(lines, fmt.Sprintf("%s %s %s", b.GroupID, b.MemberID, b.AmountCents))
	}
	return lines
}

func Test_Service_Settle_ShouldSplitEveryExpenseBetweenAllMembers(t *testing.T) {
	ana, ben, chloe := joined("ana", 1), joined("ben", 2), joined("chloe", 3)

	// members is the order the group lists them in, which hands out the leftover cents.
	tests := map[string]struct {
		members  []domain.Member
		expenses []domain.Expense
		want     []string
	}{
		"ShouldReturnAnEmptyList_WhenTheGroupHasNoMember": {
			want: []string{},
		},
		"ShouldReturnZeroForEveryMember_WhenThereIsNoExpense": {
			members: []domain.Member{ana, ben},
			want:    []string{owes("ana", 0), owes("ben", 0)},
		},
		"ShouldSplitEvenly_WhenTheAmountDivides": {
			members:  []domain.Member{ana, ben, chloe},
			expenses: []domain.Expense{paid("ana", 9000), paid("ben", 6000)},
			want:     []string{owes("ana", 4000), owes("ben", 1000), owes("chloe", -5000)},
		},
		"ShouldOweNothing_WhenTheOnlyMemberPaid": {
			members:  []domain.Member{ana},
			expenses: []domain.Expense{paid("ana", 101)},
			want:     []string{owes("ana", 0)},
		},
		"ShouldChargeTheLeftoverCentToThePayer_WhenThePayerIsListedFirst": {
			members:  []domain.Member{ana, ben, chloe},
			expenses: []domain.Expense{paid("ana", 100)},
			want:     []string{owes("ana", 66), owes("ben", -33), owes("chloe", -33)},
		},
		"ShouldChargeTheLeftoverCentToThePayer_WhenThePayerIsListedLast": {
			members:  []domain.Member{ana, ben, chloe},
			expenses: []domain.Expense{paid("chloe", 100)},
			want:     []string{owes("ana", -33), owes("ben", -33), owes("chloe", 66)},
		},
		"ShouldChargeTheSecondLeftoverCentToTheFirstListed_WhenThePayerIsInTheMiddle": {
			members:  []domain.Member{ana, ben, chloe},
			expenses: []domain.Expense{paid("ben", 200)},
			want:     []string{owes("ana", -67), owes("ben", 133), owes("chloe", -66)},
		},
		"ShouldHandOutTheLeftoverOfEachExpenseApart_WhenThereAreSeveral": {
			members:  []domain.Member{ana, ben, chloe},
			expenses: []domain.Expense{paid("ana", 1), paid("ana", 1), paid("ben", 1)},
			want:     []string{owes("ana", 0), owes("ben", 0), owes("chloe", 0)},
		},
		"ShouldStayExact_WhenTheTotalPassesTheLargestExpense": {
			members:  []domain.Member{ana, ben},
			expenses: []domain.Expense{paid("ana", math.MaxInt64), paid("ana", math.MaxInt64), paid("ana", math.MaxInt64)},
			want:     []string{owes("ana", "13835058055282163709"), owes("ben", "-13835058055282163709")},
		},
		"ShouldAnswerInTheOrderTheyJoined_WhenTheGroupListsThemInAnother": {
			members:  []domain.Member{chloe, ana, ben},
			expenses: []domain.Expense{paid("ben", 200)},
			want:     []string{owes("ana", -66), owes("ben", 133), owes("chloe", -67)},
		},
	}

	for name, tt := range tests {
		t.Run(name, func(t *testing.T) {
			groups := mocks.NewMockGroupRepository(t)
			members := mocks.NewMockMemberRepository(t)
			expenses := mocks.NewMockExpenseRepository(t)
			groups.EXPECT().Get(mock.Anything, "group-1").Return(&domain.Group{ID: "group-1"}, nil).Once()
			members.EXPECT().ListByGroup(mock.Anything, "group-1").Return(tt.members, nil).Once()
			expenses.EXPECT().ListByGroup(mock.Anything, "group-1").Return(tt.expenses, nil).Once()

			got, err := settlement.NewService(groups, members, expenses, zaptest.NewLogger(t)).Settle(t.Context(), "group-1")

			require.NoError(t, err)
			require.Equal(t, tt.want, written(got))
		})
	}
}

// Fails when the members are read before the expenses: the newcomer's expense is then split, and
// nobody in the answer is credited with it.
func Test_Service_Settle_ShouldAddUpToZero_WhenSomebodyJoinsAndPaysBetweenTheReads(t *testing.T) {
	members := []domain.Member{joined("ana", 1), joined("ben", 2)}
	expenses := []domain.Expense{paid("ana", 100)}
	newcomerPays := func() {
		members = append(members, joined("chloe", 3))
		expenses = append(expenses, paid("chloe", 500))
	}

	groups := mocks.NewMockGroupRepository(t)
	memberRepo := mocks.NewMockMemberRepository(t)
	expenseRepo := mocks.NewMockExpenseRepository(t)
	groups.EXPECT().Get(mock.Anything, "group-1").Return(&domain.Group{ID: "group-1"}, nil).Once()
	memberRepo.EXPECT().ListByGroup(mock.Anything, "group-1").RunAndReturn(
		func(context.Context, string) ([]domain.Member, error) {
			defer newcomerPays()
			return members, nil
		}).Once()
	expenseRepo.EXPECT().ListByGroup(mock.Anything, "group-1").RunAndReturn(
		func(context.Context, string) ([]domain.Expense, error) {
			defer newcomerPays()
			return expenses, nil
		}).Once()

	got, err := settlement.NewService(groups, memberRepo, expenseRepo, zaptest.NewLogger(t)).Settle(t.Context(), "group-1")

	require.NoError(t, err)
	require.NotEmpty(t, got)
	total := new(big.Int)
	for _, b := range got {
		total.Add(total, b.AmountCents)
	}
	require.Zero(t, total.Sign())
}

func Test_Service_Settle_ShouldAnswerNoBalance_WhenAReadFails(t *testing.T) {
	storeDown := errors.New("store down")
	group := &domain.Group{ID: "group-1"}

	tests := map[string]struct {
		groupErr, expensesErr, membersErr error
		want                              error
	}{
		"ShouldReturnErrGroupNotFound_WhenTheGroupDoesNotExist": {groupErr: db.ErrNotFound, want: settlement.ErrGroupNotFound},
		"ShouldReturnTheError_WhenTheGroupReadFails":            {groupErr: storeDown, want: storeDown},
		"ShouldReturnTheError_WhenTheExpenseReadFails":          {expensesErr: storeDown, want: storeDown},
		"ShouldReturnTheError_WhenTheMemberReadFails":           {membersErr: storeDown, want: storeDown},
	}

	for name, tt := range tests {
		t.Run(name, func(t *testing.T) {
			groups := mocks.NewMockGroupRepository(t)
			members := mocks.NewMockMemberRepository(t)
			expenses := mocks.NewMockExpenseRepository(t)
			groups.EXPECT().Get(mock.Anything, "group-1").Return(group, tt.groupErr).Once()
			expenses.EXPECT().ListByGroup(mock.Anything, "group-1").Return(nil, tt.expensesErr).Maybe()
			members.EXPECT().ListByGroup(mock.Anything, "group-1").Return(nil, tt.membersErr).Maybe()

			got, err := settlement.NewService(groups, members, expenses, zaptest.NewLogger(t)).Settle(t.Context(), "group-1")

			require.ErrorIs(t, err, tt.want)
			require.Nil(t, got)
		})
	}
}
