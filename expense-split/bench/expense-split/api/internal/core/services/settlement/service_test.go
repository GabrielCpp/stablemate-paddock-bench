package settlement_test

import (
	"context"
	"errors"
	"math"
	"math/big"
	"testing"

	"github.com/stretchr/testify/mock"
	"github.com/stretchr/testify/require"

	"example.com/expense-split/api/internal/core/domain"
	"example.com/expense-split/api/internal/core/services/settlement"
	"example.com/expense-split/api/internal/core/services/settlement/mocks"
	"example.com/expense-split/api/internal/io/db"
)

const groupID = "group-1"

func paid(payerID string, amountCents int64) domain.Expense {
	return domain.Expense{GroupID: groupID, PayerID: payerID, AmountCents: amountCents}
}

func Test_Service_Settle_ShouldSplitEveryExpenseBetweenAllMembers(t *testing.T) {
	cases := map[string]struct {
		members  []string
		expenses []domain.Expense
		want     []int64
	}{
		"ShouldGiveEqualShares_WhenAmountDividesEvenly": {
			[]string{"ana", "ben", "chloe"}, []domain.Expense{paid("ana", 9000)}, []int64{6000, -3000, -3000},
		},
		"ShouldGiveTheOneLeftoverCentToThePayer_WhenPayerIsListedFirst": {
			[]string{"ana", "ben", "chloe"}, []domain.Expense{paid("ana", 100)}, []int64{66, -33, -33},
		},
		"ShouldGiveTheOneLeftoverCentToThePayer_WhenPayerIsListedLast": {
			[]string{"ana", "ben", "chloe"}, []domain.Expense{paid("chloe", 100)}, []int64{-33, -33, 66},
		},
		"ShouldGiveTheSecondLeftoverCentToTheFirstListed_WhenPayerIsInTheMiddle": {
			[]string{"ana", "ben", "chloe"}, []domain.Expense{paid("ben", 200)}, []int64{-67, 133, -66},
		},
		"ShouldGoDownTheListAfterThePayer_WhenSeveralCentsAreLeft": {
			[]string{"ana", "ben", "chloe", "dan", "eve"}, []domain.Expense{paid("dan", 13)}, []int64{-3, -3, -2, 10, -2},
		},
		"ShouldGiveOneCentEach_WhenAmountIsSmallerThanTheGroup": {
			[]string{"ana", "ben", "chloe"}, []domain.Expense{paid("chloe", 2)}, []int64{-1, 0, 1},
		},
		"ShouldHandOutLeftoverCentsPerExpense_WhenThereAreSeveral": {
			[]string{"ana", "ben", "chloe"}, []domain.Expense{paid("ana", 100), paid("ben", 100)}, []int64{33, 33, -66},
		},
		"ShouldLeaveThePayerEven_WhenTheyAreAlone": {
			[]string{"ana"}, []domain.Expense{paid("ana", 101)}, []int64{0},
		},
		"ShouldKeepEveryCent_WhenOneExpenseIsTheLargestAmount": {
			[]string{"ana", "ben"},
			[]domain.Expense{paid("ben", math.MaxInt64)},
			[]int64{-(math.MaxInt64 / 2), math.MaxInt64 / 2},
		},
		"ShouldGiveEveryMemberZero_WhenThereIsNoExpense": {
			[]string{"ana", "ben"}, nil, []int64{0, 0},
		},
		"ShouldGiveAnEmptyList_WhenThereIsNoMember": {nil, nil, []int64{}},
	}

	for name, tc := range cases {
		t.Run(name, func(t *testing.T) {
			members := make([]domain.Member, 0, len(tc.members))
			var total int64
			for i, id := range tc.members {
				members = append(members, domain.Member{ID: id, GroupID: groupID})
				total += tc.want[i]
			}
			require.Zero(t, total, "the case itself must add up to zero")

			groupRepo := mocks.NewMockGroupRepository(t)
			memberRepo := mocks.NewMockMemberRepository(t)
			expenseRepo := mocks.NewMockExpenseRepository(t)
			groupRepo.EXPECT().Get(mock.Anything, groupID).Return(&domain.Group{ID: groupID}, nil).Once()
			memberRepo.EXPECT().ListByGroup(mock.Anything, groupID).Return(members, nil).Once()
			expenseRepo.EXPECT().ListByGroup(mock.Anything, groupID).Return(tc.expenses, nil).Once()

			got, err := settlement.NewService(groupRepo, memberRepo, expenseRepo).Settle(t.Context(), groupID)

			require.NoError(t, err)
			require.Len(t, got, len(tc.members))
			for i, b := range got {
				require.Equal(t, tc.members[i], b.MemberID)
				require.Equal(t, groupID, b.GroupID)
				require.Equal(t, big.NewInt(tc.want[i]).String(), b.AmountCents.String())
			}
		})
	}
}

func Test_Service_Settle_ShouldAddUpToZero_WhenSomebodyJoinsAndPaysBetweenTheReads(t *testing.T) {
	members := []domain.Member{{ID: "ana"}}
	expenses := []domain.Expense{paid("ana", 100)}
	joinAndPay := func() {
		members = append(members, domain.Member{ID: "ben"})
		expenses = append(expenses, paid("ben", 50))
	}

	groupRepo := mocks.NewMockGroupRepository(t)
	memberRepo := mocks.NewMockMemberRepository(t)
	expenseRepo := mocks.NewMockExpenseRepository(t)
	groupRepo.EXPECT().Get(mock.Anything, groupID).Return(&domain.Group{ID: groupID}, nil).Once()
	memberRepo.EXPECT().ListByGroup(mock.Anything, groupID).
		RunAndReturn(func(context.Context, string) ([]domain.Member, error) {
			defer joinAndPay()
			return members, nil
		}).Once()
	expenseRepo.EXPECT().ListByGroup(mock.Anything, groupID).
		RunAndReturn(func(context.Context, string) ([]domain.Expense, error) {
			defer joinAndPay()
			return expenses, nil
		}).Once()

	got, err := settlement.NewService(groupRepo, memberRepo, expenseRepo).Settle(t.Context(), groupID)

	require.NoError(t, err)
	total := new(big.Int)
	for _, b := range got {
		total.Add(total, b.AmountCents)
	}
	require.Zero(t, total.Sign())
}

func Test_Service_Settle_ShouldKeepEveryCent_WhenTheTotalIsLargerThanAnyOneExpense(t *testing.T) {
	groupRepo := mocks.NewMockGroupRepository(t)
	memberRepo := mocks.NewMockMemberRepository(t)
	expenseRepo := mocks.NewMockExpenseRepository(t)
	groupRepo.EXPECT().Get(mock.Anything, groupID).Return(&domain.Group{ID: groupID}, nil).Once()
	memberRepo.EXPECT().ListByGroup(mock.Anything, groupID).
		Return([]domain.Member{{ID: "ana"}, {ID: "ben"}, {ID: "chloe"}}, nil).Once()
	expenseRepo.EXPECT().ListByGroup(mock.Anything, groupID).
		Return([]domain.Expense{paid("ana", math.MaxInt64), paid("ana", math.MaxInt64)}, nil).Once()

	got, err := settlement.NewService(groupRepo, memberRepo, expenseRepo).Settle(t.Context(), groupID)

	require.NoError(t, err)
	amounts := make([]string, 0, len(got))
	for _, b := range got {
		amounts = append(amounts, b.AmountCents.String())
	}
	require.Equal(t, []string{"12297829382473034408", "-6148914691236517204", "-6148914691236517204"}, amounts)
}

func Test_Service_Settle_ShouldReturnErrGroupNotFound_WhenGroupDoesNotExist(t *testing.T) {
	groupRepo := mocks.NewMockGroupRepository(t)
	groupRepo.EXPECT().Get(mock.Anything, "missing").Return(nil, db.ErrNotFound).Once()

	svc := settlement.NewService(groupRepo, mocks.NewMockMemberRepository(t), mocks.NewMockExpenseRepository(t))
	got, err := svc.Settle(t.Context(), "missing")

	require.ErrorIs(t, err, settlement.ErrGroupNotFound)
	require.Nil(t, got)
}

func Test_Service_Settle_ShouldReturnUnderlyingError_WhenAReadFails(t *testing.T) {
	infraErr := errors.New("firestore: deadline exceeded")

	for name, failing := range map[string]string{
		"WhenGroupLookupFails": "group",
		"WhenExpenseListFails": "expenses",
		"WhenMemberListFails":  "members",
	} {
		t.Run(name, func(t *testing.T) {
			failsAt := func(read string) error {
				if read == failing {
					return infraErr
				}
				return nil
			}
			groupRepo := mocks.NewMockGroupRepository(t)
			memberRepo := mocks.NewMockMemberRepository(t)
			expenseRepo := mocks.NewMockExpenseRepository(t)
			groupRepo.EXPECT().Get(mock.Anything, groupID).Return(&domain.Group{ID: groupID}, failsAt("group")).Once()
			expenseRepo.EXPECT().ListByGroup(mock.Anything, groupID).Return(nil, failsAt("expenses")).Maybe()
			memberRepo.EXPECT().ListByGroup(mock.Anything, groupID).Return(nil, failsAt("members")).Maybe()

			got, err := settlement.NewService(groupRepo, memberRepo, expenseRepo).Settle(t.Context(), groupID)

			require.ErrorIs(t, err, infraErr)
			require.NotErrorIs(t, err, settlement.ErrGroupNotFound)
			require.Nil(t, got)
		})
	}
}
