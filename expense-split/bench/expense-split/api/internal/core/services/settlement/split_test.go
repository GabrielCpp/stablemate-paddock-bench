package settlement

import (
	"math"
	"math/rand/v2"
	"strconv"
	"testing"

	"github.com/stretchr/testify/require"

	"example.com/expense-split/api/internal/core/domain"
)

func membersNamed(ids ...string) []domain.Member {
	members := make([]domain.Member, 0, len(ids))
	for _, id := range ids {
		members = append(members, domain.Member{ID: id})
	}
	return members
}

func paid(payerID string, amountCents int64) domain.Expense {
	return domain.Expense{ID: "expense-of-" + payerID, PayerID: payerID, AmountCents: amountCents}
}

func Test_split_ShouldGiveEachMemberTheirBalance(t *testing.T) {
	// The ids are out of alphabetical order, so an answer sorted by id is caught.
	trio := membersNamed("chloe", "ana", "ben")

	tests := []struct {
		name     string
		members  []domain.Member
		expenses []domain.Expense
		want     []domain.Balance
	}{
		{"ShouldReturnEmptyList_WhenNobodyIsInTheGroup", nil, nil, []domain.Balance{}},
		{"ShouldReturnZeros_WhenNothingWasPaid", trio, nil,
			[]domain.Balance{{MemberID: "chloe"}, {MemberID: "ana"}, {MemberID: "ben"}}},
		{"ShouldSplitEvenly_WhenAmountDivides", trio, []domain.Expense{paid("chloe", 9000)},
			[]domain.Balance{{MemberID: "chloe", AmountCents: 6000}, {MemberID: "ana", AmountCents: -3000}, {MemberID: "ben", AmountCents: -3000}}},
		{"ShouldChargeThePayerTheOneLeftoverCent", trio, []domain.Expense{paid("ana", 100)},
			[]domain.Balance{{MemberID: "chloe", AmountCents: -33}, {MemberID: "ana", AmountCents: 66}, {MemberID: "ben", AmountCents: -33}}},
		{"ShouldRestartFromTheTop_WhenPayerIsInTheMiddle", trio, []domain.Expense{paid("ana", 200)},
			[]domain.Balance{{MemberID: "chloe", AmountCents: -67}, {MemberID: "ana", AmountCents: 133}, {MemberID: "ben", AmountCents: -66}}},
		{"ShouldRestartFromTheTop_WhenPayerIsLast", trio, []domain.Expense{paid("ben", 200)},
			[]domain.Balance{{MemberID: "chloe", AmountCents: -67}, {MemberID: "ana", AmountCents: -66}, {MemberID: "ben", AmountCents: 133}}},
		{"ShouldSkipThePayer_WhenPayerIsFirst", trio, []domain.Expense{paid("chloe", 200)},
			[]domain.Balance{{MemberID: "chloe", AmountCents: 133}, {MemberID: "ana", AmountCents: -67}, {MemberID: "ben", AmountCents: -66}}},
		{"ShouldLeaveEverybodyEven_WhenOneCentIsPaid", trio, []domain.Expense{paid("ana", 1)},
			[]domain.Balance{{MemberID: "chloe", AmountCents: 0}, {MemberID: "ana", AmountCents: 0}, {MemberID: "ben", AmountCents: 0}}},
		{"ShouldLeaveTheOnlyMemberEven", membersNamed("ana"), []domain.Expense{paid("ana", 101)},
			[]domain.Balance{{MemberID: "ana", AmountCents: 0}}},
		{"ShouldHandOutLeftoversBillByBill", trio, []domain.Expense{paid("chloe", 100), paid("ana", 100)},
			[]domain.Balance{{MemberID: "chloe", AmountCents: 33}, {MemberID: "ana", AmountCents: 33}, {MemberID: "ben", AmountCents: -66}}},
		{"ShouldChargeALateJoinerForEarlierBills", membersNamed("ana", "ben", "chloe", "dan"),
			[]domain.Expense{paid("ana", 9000)},
			[]domain.Balance{{MemberID: "ana", AmountCents: 6750}, {MemberID: "ben", AmountCents: -2250}, {MemberID: "chloe", AmountCents: -2250}, {MemberID: "dan", AmountCents: -2250}}},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			got, err := split(tt.members, tt.expenses)

			require.NoError(t, err)
			require.Equal(t, tt.want, got)
		})
	}
}

func Test_split_ShouldFail_WhenPayerIsNotInTheList(t *testing.T) {
	for name, members := range map[string][]domain.Member{
		"SomebodyElseIsInTheGroup": membersNamed("ana"),
		"NobodyIsInTheGroup":       nil,
	} {
		t.Run(name, func(t *testing.T) {
			got, err := split(members, []domain.Expense{paid("stranger", 100)})

			require.ErrorContains(t, err, "expense-of-stranger")
			require.Nil(t, got)
		})
	}
}

func Test_split_ShouldFail_WhenTheExpensesAddUpToMoreThanABalanceHolds(t *testing.T) {
	// Without the check Ana, who is owed everything, came out owing.
	got, err := split(membersNamed("ana", "ben", "chloe"),
		[]domain.Expense{paid("ana", math.MaxInt64), paid("ana", math.MaxInt64)})

	require.ErrorContains(t, err, "expense-of-ana")
	require.Nil(t, got)
}

func Test_split_ShouldStillAnswer_WhenTheExpensesAddUpToTheMostABalanceHolds(t *testing.T) {
	const third = math.MaxInt64 / 3
	expenses := []domain.Expense{paid("ana", math.MaxInt64-1), paid("ana", 1)}

	got, err := split(membersNamed("ana", "ben", "chloe"), expenses)

	require.NoError(t, err)
	require.Equal(t, int64(0), got[0].AmountCents+got[1].AmountCents+got[2].AmountCents)
	require.InDelta(t, float64(2*third), float64(got[0].AmountCents), 4096)
	require.Negative(t, got[1].AmountCents)
	require.Negative(t, got[2].AmountCents)
}

func Test_split_ShouldKeepEveryCent_ForAnyGroup(t *testing.T) {
	rng := rand.New(rand.NewPCG(1, 2)) //nolint:gosec // a fixed seed keeps a failure repeatable

	for range 2000 {
		ids := make([]string, 1+rng.IntN(12))
		for i := range ids {
			ids[i] = strconv.Itoa(i)
		}
		members := membersNamed(ids...)

		expenses := make([]domain.Expense, 1+rng.IntN(5))
		for i := range expenses {
			expenses[i] = paid(ids[rng.IntN(len(ids))], 1+rng.Int64N(100_000))

			alone, err := split(members, expenses[i:i+1])
			require.NoError(t, err)
			requireFairShares(t, alone, expenses[i])
		}

		together, err := split(members, expenses)
		require.NoError(t, err)
		require.Len(t, together, len(members))
		var sum int64
		for _, b := range together {
			sum += b.AmountCents
		}
		require.Zero(t, sum, "members %d, expenses %v", len(members), expenses)
	}
}

// requireFairShares checks that the shares of one bill add up to it and differ by at most a cent.
func requireFairShares(t *testing.T, balances []domain.Balance, bill domain.Expense) {
	t.Helper()

	shares := make([]int64, 0, len(balances))
	var total int64
	for _, b := range balances {
		share := -b.AmountCents
		if b.MemberID == bill.PayerID {
			share += bill.AmountCents
		}
		shares = append(shares, share)
		total += share
	}
	require.Equal(t, bill.AmountCents, total)
	for _, share := range shares {
		require.InDelta(t, shares[0], share, 1, "shares %v of %v", shares, bill)
	}
}
