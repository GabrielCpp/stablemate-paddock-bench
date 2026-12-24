package settlement

import (
	"math"
	"testing"

	"github.com/stretchr/testify/require"

	"example.com/expense-split/api/internal/core/domain"
)

func Test_split_ShouldGiveEveryMemberTheirBalance(t *testing.T) {
	paid := func(payerID string, amountCents int64) domain.Expense {
		return domain.Expense{ID: "expense-" + payerID, PayerID: payerID, AmountCents: amountCents}
	}

	tests := []struct {
		name     string
		members  []string
		expenses []domain.Expense
		want     []int64
	}{
		{"ShouldReturnZeroes_WhenNothingWasPaid", []string{"a", "b"}, nil, []int64{0, 0}},
		{"ShouldReturnEmpty_WhenGroupHasNoMember", nil, nil, []int64{}},
		{"ShouldSplitEvenly_WhenAmountDivides", []string{"a", "b", "c"}, []domain.Expense{paid("a", 9000)}, []int64{6000, -3000, -3000}},
		{"ShouldChargePayerTheLeftoverCent_WhenOneIsLeft", []string{"a", "b", "c"}, []domain.Expense{paid("a", 100)}, []int64{66, -33, -33}},
		{"ShouldChargeFromTheTopOfTheList_WhenPayerIsNotFirst", []string{"a", "b", "c"}, []domain.Expense{paid("b", 200)}, []int64{-67, 133, -66}},
		{"ShouldChargeOneCentEach_WhenThereAreFewerCentsThanMembers", []string{"a", "b", "c", "d"}, []domain.Expense{paid("c", 2)}, []int64{-1, 0, 1, 0}},
		{"ShouldBeEven_WhenTheOnlyMemberPaid", []string{"a"}, []domain.Expense{paid("a", 500)}, []int64{0}},
		{"ShouldSplitEachExpenseOnItsOwn_WhenThereAreSeveral", []string{"a", "b", "c"}, []domain.Expense{paid("a", 100), paid("a", 100)}, []int64{132, -66, -66}},
		{"ShouldSettle_WhenTheTotalIsTheLargestThatFits", []string{"a", "b"}, []domain.Expense{paid("a", math.MaxInt64-1), paid("b", 1)}, []int64{math.MaxInt64 / 2, -(math.MaxInt64 / 2)}},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			members := make([]domain.Member, 0, len(tt.members))
			want := make([]domain.Balance, 0, len(tt.members))
			for i, id := range tt.members {
				members = append(members, domain.Member{ID: id})
				want = append(want, domain.Balance{MemberID: id, AmountCents: tt.want[i]})
			}

			got, err := split(members, tt.expenses)

			require.NoError(t, err)
			require.Equal(t, want, got)
			var sum int64
			for _, b := range got {
				sum += b.AmountCents
			}
			require.Zero(t, sum)
		})
	}
}

func Test_split_ShouldReturnErrPayerNotMember_WhenPayerIsNotListed(t *testing.T) {
	expenses := []domain.Expense{{ID: "expense-1", PayerID: "stranger", AmountCents: 100}}

	for name, members := range map[string][]domain.Member{
		"GroupHasMembers":  {{ID: "a"}},
		"GroupHasNoMember": nil,
	} {
		t.Run(name, func(t *testing.T) {
			got, err := split(members, expenses)

			require.ErrorIs(t, err, ErrPayerNotMember)
			require.ErrorContains(t, err, "expense-1")
			require.Nil(t, got)
		})
	}
}

func Test_split_ShouldReturnErrTotalTooLarge_WhenTheTotalDoesNotFit(t *testing.T) {
	members := []domain.Member{{ID: "a"}, {ID: "b"}}

	for name, amounts := range map[string][]int64{
		"OneCentOver":           {math.MaxInt64, 1},
		"BalancesWouldFlipSign": {math.MaxInt64, math.MaxInt64, math.MaxInt64},
	} {
		t.Run(name, func(t *testing.T) {
			expenses := make([]domain.Expense, 0, len(amounts))
			for _, amount := range amounts {
				expenses = append(expenses, domain.Expense{PayerID: "a", AmountCents: amount})
			}

			got, err := split(members, expenses)

			require.ErrorIs(t, err, ErrTotalTooLarge)
			require.Nil(t, got)
		})
	}
}
