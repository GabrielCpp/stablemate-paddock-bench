package settlement_test

import (
	"context"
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
	logger := zaptest.NewLogger(t)
	infraErr := errors.New("firestore: deadline exceeded")

	type ports struct {
		groups   *mocks.MockGroupRepository
		expenses *mocks.MockExpenseRepository
		members  *mocks.MockMemberRepository
	}
	groupExists := func(p ports) {
		p.groups.EXPECT().Get(mock.Anything, "group-1").Return(&domain.Group{ID: "group-1"}, nil).Once()
	}

	tests := []struct {
		name    string
		groupID string
		arrange func(p ports)
		want    []domain.Balance
		wantErr error
	}{
		{
			name: "ShouldReturnBalancesInListOrder_WhenGroupHasExpenses", groupID: "group-1",
			arrange: func(p ports) {
				groupExists(p)
				p.expenses.EXPECT().ListByGroup(mock.Anything, "group-1").
					Return([]domain.Expense{{ID: "expense-1", PayerID: "ben", AmountCents: 200}}, nil).Once()
				p.members.EXPECT().ListByGroup(mock.Anything, "group-1").
					Return([]domain.Member{{ID: "chloe"}, {ID: "ben"}, {ID: "ana"}}, nil).Once()
			},
			want: []domain.Balance{
				{MemberID: "chloe", AmountCents: -67},
				{MemberID: "ben", AmountCents: 133},
				{MemberID: "ana", AmountCents: -66},
			},
		},
		{
			name: "ShouldReturnEmptyList_WhenGroupHasNoMember", groupID: "group-1",
			arrange: func(p ports) {
				groupExists(p)
				p.expenses.EXPECT().ListByGroup(mock.Anything, "group-1").Return([]domain.Expense{}, nil).Once()
				p.members.EXPECT().ListByGroup(mock.Anything, "group-1").Return([]domain.Member{}, nil).Once()
			},
			want: []domain.Balance{},
		},
		{
			name: "ShouldReturnErrGroupNotFound_WhenGroupDoesNotExist", groupID: "missing",
			arrange: func(p ports) {
				p.groups.EXPECT().Get(mock.Anything, "missing").Return(nil, db.ErrNotFound).Once()
			},
			wantErr: settlement.ErrGroupNotFound,
		},
		{
			name: "ShouldReturnErrGroupNotFoundWithoutReading_WhenGroupIDIsBlank", groupID: " ",
			arrange: func(ports) {},
			wantErr: settlement.ErrGroupNotFound,
		},
		{
			name: "ShouldReturnUnderlyingError_WhenGroupLookupFails", groupID: "group-1",
			arrange: func(p ports) {
				p.groups.EXPECT().Get(mock.Anything, "group-1").Return(nil, infraErr).Once()
			},
			wantErr: infraErr,
		},
		{
			name: "ShouldReturnUnderlyingError_WhenExpensesCannotBeRead", groupID: "group-1",
			arrange: func(p ports) {
				groupExists(p)
				p.expenses.EXPECT().ListByGroup(mock.Anything, "group-1").Return(nil, infraErr).Once()
			},
			wantErr: infraErr,
		},
		{
			name: "ShouldReturnUnderlyingError_WhenMembersCannotBeRead", groupID: "group-1",
			arrange: func(p ports) {
				groupExists(p)
				p.expenses.EXPECT().ListByGroup(mock.Anything, "group-1").Return([]domain.Expense{}, nil).Once()
				p.members.EXPECT().ListByGroup(mock.Anything, "group-1").Return(nil, infraErr).Once()
			},
			wantErr: infraErr,
		},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			p := ports{mocks.NewMockGroupRepository(t), mocks.NewMockExpenseRepository(t), mocks.NewMockMemberRepository(t)}
			tt.arrange(p)

			got, err := settlement.NewService(p.groups, p.expenses, p.members, logger).Settle(t.Context(), tt.groupID)

			require.ErrorIs(t, err, tt.wantErr)
			require.Equal(t, tt.want, got)
		})
	}

	t.Run("ShouldFail_WhenAnExpenseNamesAPayerOutsideTheGroup", func(t *testing.T) {
		p := ports{mocks.NewMockGroupRepository(t), mocks.NewMockExpenseRepository(t), mocks.NewMockMemberRepository(t)}
		groupExists(p)
		p.expenses.EXPECT().ListByGroup(mock.Anything, "group-1").
			Return([]domain.Expense{{ID: "expense-1", PayerID: "stranger", AmountCents: 200}}, nil).Once()
		p.members.EXPECT().ListByGroup(mock.Anything, "group-1").Return([]domain.Member{{ID: "ana"}}, nil).Once()

		got, err := settlement.NewService(p.groups, p.expenses, p.members, logger).Settle(t.Context(), "group-1")

		require.ErrorContains(t, err, "expense-1")
		require.NotErrorIs(t, err, settlement.ErrGroupNotFound)
		require.Nil(t, got)
	})
}

// busyGroup is a store in which Dan joins and pays right after the first of the two list reads.
type busyGroup struct {
	members  []domain.Member
	expenses []domain.Expense
	danPaid  bool
}

func (g *busyGroup) danJoinsAndPays() {
	if g.danPaid {
		return
	}
	g.danPaid = true
	g.members = append(g.members, domain.Member{ID: "dan"})
	g.expenses = append(g.expenses, domain.Expense{ID: "expense-dan", PayerID: "dan", AmountCents: 500})
}

type (
	busyGroups   struct{}
	busyMembers  struct{ *busyGroup }
	busyExpenses struct{ *busyGroup }
)

func (busyGroups) Get(_ context.Context, id string) (*domain.Group, error) {
	return &domain.Group{ID: id}, nil
}

func (g busyMembers) ListByGroup(context.Context, string) ([]domain.Member, error) {
	defer g.danJoinsAndPays()
	return g.members, nil
}

func (g busyExpenses) ListByGroup(context.Context, string) ([]domain.Expense, error) {
	defer g.danJoinsAndPays()
	return g.expenses, nil
}

func Test_Service_Settle_ShouldAddUpToZero_WhenSomebodyJoinsAndPaysBetweenTheReads(t *testing.T) {
	store := &busyGroup{
		members:  []domain.Member{{ID: "ana"}, {ID: "ben"}},
		expenses: []domain.Expense{{ID: "expense-ana", PayerID: "ana", AmountCents: 300}},
	}
	svc := settlement.NewService(busyGroups{}, busyExpenses{store}, busyMembers{store}, zaptest.NewLogger(t))

	got, err := svc.Settle(t.Context(), "group-1")

	require.NoError(t, err)
	require.Equal(t, []domain.Balance{
		{MemberID: "ana", AmountCents: 200},
		{MemberID: "ben", AmountCents: -100},
		{MemberID: "dan", AmountCents: -100},
	}, got)
}
