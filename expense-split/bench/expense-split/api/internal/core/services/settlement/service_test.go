package settlement_test

import (
	"context"
	"errors"
	"math"
	"math/big"
	"slices"
	"sync"
	"testing"
	"time"

	"github.com/stretchr/testify/mock"
	"github.com/stretchr/testify/require"

	"example.com/expense-split/api/internal/core/domain"
	"example.com/expense-split/api/internal/core/services/member"
	"example.com/expense-split/api/internal/core/services/settlement"
	"example.com/expense-split/api/internal/core/services/settlement/mocks"
)

func membersNamed(ids ...string) []domain.Member {
	members := make([]domain.Member, 0, len(ids))
	for _, id := range ids {
		members = append(members, domain.Member{ID: id})
	}
	return members
}

func paid(payerID string, amountCents int64) domain.Expense {
	return domain.Expense{PayerID: payerID, AmountCents: amountCents}
}

func balancesOf(members []domain.Member, amounts ...int64) []domain.Balance {
	balances := make([]domain.Balance, 0, len(members))
	for i, m := range members {
		balances = append(balances, domain.Balance{MemberID: m.ID, AmountCents: big.NewInt(amounts[i])})
	}
	return balances
}

func told(balances []domain.Balance) []string {
	lines := make([]string, 0, len(balances))
	for _, b := range balances {
		lines = append(lines, b.MemberID+" "+b.AmountCents.String())
	}
	return lines
}

func Test_Service_Settle_ShouldSplitByTheRule(t *testing.T) {
	three := []string{"a", "b", "c"}
	seven := []string{"a", "b", "c", "d", "e", "f", "g"}

	rows := []struct {
		name     string
		members  []string
		expenses []domain.Expense
		amounts  []int64
	}{
		{"DividesEvenly", three, []domain.Expense{paid("a", 9000)}, []int64{6000, -3000, -3000}},
		{"OneSpareCentPayerLast", three, []domain.Expense{paid("c", 100)}, []int64{-33, -33, 66}},
		{"TwoSpareCentsPayerInTheMiddle", three, []domain.Expense{paid("b", 200)}, []int64{-67, 133, -66}},
		{"FourSpareCentsPayerLast", seven, []domain.Expense{paid("g", 74)}, []int64{-11, -11, -11, -10, -10, -10, 63}},
		{"FourSpareCentsPayerSecond", seven, []domain.Expense{paid("b", 74)}, []int64{-11, 63, -11, -11, -10, -10, -10}},
		{"FewerCentsThanMembers", three, []domain.Expense{paid("c", 1)}, []int64{0, 0, 0}},
		{"EachExpenseRoundsAlone", three, []domain.Expense{paid("c", 100), paid("c", 100)}, []int64{-66, -66, 132}},
		{"SeveralPayers", three, []domain.Expense{paid("a", 9000), paid("b", 6000)}, []int64{4000, 1000, -5000}},
		{"ALateMemberSharesEarlierExpenses", []string{"a", "b", "c", "d"}, []domain.Expense{paid("a", 9000)}, []int64{6750, -2250, -2250, -2250}},
		{"TheLargestAmount", three, []domain.Expense{paid("c", math.MaxInt64)}, []int64{-3074457345618258602, -3074457345618258602, 6148914691236517204}},
		{"AGroupOfOne", []string{"a"}, []domain.Expense{paid("a", 4200)}, []int64{0}},
		{"MembersWithNoExpenseAreEven", three, nil, []int64{0, 0, 0}},
		{"AGroupWithNoMemberHasNoBalance", nil, nil, nil},
	}

	for _, row := range rows {
		t.Run(row.name, func(t *testing.T) {
			members := membersNamed(row.members...)

			got := settle(t, members, row.expenses...)

			require.Equal(t, told(balancesOf(members, row.amounts...)), got)
		})
	}
}

func settle(t *testing.T, members []domain.Member, expenses ...domain.Expense) []string {
	t.Helper()
	repo := mocks.NewMockExpenseRepository(t)
	repo.EXPECT().ListByGroup(mock.Anything, "g1").Return(expenses, nil).Once()
	lister := mocks.NewMockMemberLister(t)
	lister.EXPECT().List(mock.Anything, "g1").Return(members, nil).Once()

	got, err := settlement.NewService(repo, lister).Settle(t.Context(), "g1")

	require.NoError(t, err)
	return told(got)
}

func Test_Service_Settle_ShouldStayExact_WhenWhatOneMemberPaidPassesInt64(t *testing.T) {
	got := settle(t, membersNamed("a", "b", "c"), paid("a", math.MaxInt64), paid("a", math.MaxInt64))

	require.Equal(t, []string{"a 12297829382473034408", "b -6148914691236517204", "c -6148914691236517204"}, got)
}

func Test_Service_Settle_ShouldAnswerInJoinOrder_WhileSpareCentsFollowTheList(t *testing.T) {
	day := time.Date(2026, 12, 1, 0, 0, 0, 0, time.UTC)
	listed := []domain.Member{
		{ID: "third", CreatedAt: day.Add(3 * time.Hour)},
		{ID: "first", CreatedAt: day.Add(time.Hour)},
		{ID: "second", CreatedAt: day.Add(2 * time.Hour)},
	}

	got := settle(t, listed, paid("first", 200))

	require.Equal(t, []string{"first 133", "second -66", "third -67"}, got)
}

func Test_Service_Settle_ShouldAddUpToZero_WhenSomeoneJoinsAndPaysBetweenTheReads(t *testing.T) {
	members := membersNamed("a", "b")
	expenses := []domain.Expense{paid("a", 100)}
	joinAndPay := sync.OnceFunc(func() {
		members = append(members, domain.Member{ID: "c"})
		expenses = append(expenses, paid("c", 90))
	})

	repo := mocks.NewMockExpenseRepository(t)
	repo.EXPECT().ListByGroup(mock.Anything, "g1").RunAndReturn(func(context.Context, string) ([]domain.Expense, error) {
		answer := slices.Clone(expenses)
		joinAndPay()
		return answer, nil
	}).Once()
	lister := mocks.NewMockMemberLister(t)
	lister.EXPECT().List(mock.Anything, "g1").RunAndReturn(func(context.Context, string) ([]domain.Member, error) {
		answer := slices.Clone(members)
		joinAndPay()
		return answer, nil
	}).Once()

	got, err := settlement.NewService(repo, lister).Settle(t.Context(), "g1")

	require.NoError(t, err)
	require.Equal(t, told(balancesOf(membersNamed("a", "b", "c"), 66, -33, -33)), told(got))
}

func Test_Service_Settle_ShouldReportAnUnknownGroup_WhenTheMemberListRefusesIt(t *testing.T) {
	for name, refusal := range map[string]error{"NoSuchGroup": member.ErrGroupNotFound, "BlankID": member.ErrValidation} {
		t.Run(name, func(t *testing.T) {
			expenses := mocks.NewMockExpenseRepository(t)
			expenses.EXPECT().ListByGroup(mock.Anything, "g1").Return(nil, nil).Once()
			lister := mocks.NewMockMemberLister(t)
			lister.EXPECT().List(mock.Anything, "g1").Return(nil, refusal).Once()

			_, err := settlement.NewService(expenses, lister).Settle(t.Context(), "g1")

			require.ErrorIs(t, err, settlement.ErrGroupNotFound)
		})
	}
}

func Test_Service_Settle_ShouldKeepTheCause_WhenAReadFails(t *testing.T) {
	boom := errors.New("boom")

	t.Run("Expenses", func(t *testing.T) {
		expenses := mocks.NewMockExpenseRepository(t)
		expenses.EXPECT().ListByGroup(mock.Anything, "g1").Return(nil, boom).Once()

		_, err := settlement.NewService(expenses, mocks.NewMockMemberLister(t)).Settle(t.Context(), "g1")

		require.ErrorIs(t, err, boom)
		require.NotErrorIs(t, err, settlement.ErrGroupNotFound)
	})

	t.Run("Members", func(t *testing.T) {
		expenses := mocks.NewMockExpenseRepository(t)
		expenses.EXPECT().ListByGroup(mock.Anything, "g1").Return(nil, nil).Once()
		lister := mocks.NewMockMemberLister(t)
		lister.EXPECT().List(mock.Anything, "g1").Return(nil, boom).Once()

		_, err := settlement.NewService(expenses, lister).Settle(t.Context(), "g1")

		require.ErrorIs(t, err, boom)
		require.NotErrorIs(t, err, settlement.ErrGroupNotFound)
	})
}
