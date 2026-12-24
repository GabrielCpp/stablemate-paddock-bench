package settlement

import (
	"context"
	"errors"
	"fmt"
	"math/big"
	"slices"

	"example.com/expense-split/api/internal/core/domain"
	"example.com/expense-split/api/internal/core/services/member"
)

var ErrGroupNotFound = errors.New("settlement: group not found")

type ExpenseRepository interface {
	ListByGroup(ctx context.Context, groupID string) ([]domain.Expense, error)
}

type MemberLister interface {
	List(ctx context.Context, groupID string) ([]domain.Member, error)
}

type Service struct {
	expenses ExpenseRepository
	members  MemberLister
}

func NewService(expenses ExpenseRepository, members MemberLister) *Service {
	return &Service{expenses: expenses, members: members}
}

func (s *Service) Settle(ctx context.Context, groupID string) ([]domain.Balance, error) {
	expenses, err := s.expenses.ListByGroup(ctx, groupID)
	if err != nil {
		return nil, fmt.Errorf("list expenses for settlement: %w", err)
	}

	members, err := s.members.List(ctx, groupID)
	if errors.Is(err, member.ErrGroupNotFound) || errors.Is(err, member.ErrValidation) {
		return nil, ErrGroupNotFound
	}
	if err != nil {
		return nil, fmt.Errorf("list members for settlement: %w", err)
	}

	return split(members, expenses), nil
}

func split(members []domain.Member, expenses []domain.Expense) []domain.Balance {
	count := int64(len(members))
	amounts := make(map[string]*big.Int, len(members))
	for _, m := range members {
		amounts[m.ID] = new(big.Int)
	}
	for _, e := range expenses {
		share, spare := e.AmountCents/count, e.AmountCents%count
		for _, m := range members {
			if m.ID == e.PayerID {
				continue
			}
			due := share
			if spare > 1 {
				due++
				spare--
			}
			owed := big.NewInt(due)
			amounts[m.ID].Sub(amounts[m.ID], owed)
			amounts[e.PayerID].Add(amounts[e.PayerID], owed)
		}
	}

	balances := make([]domain.Balance, 0, len(members))
	joined := slices.SortedStableFunc(slices.Values(members), func(a, b domain.Member) int { return a.CreatedAt.Compare(b.CreatedAt) })
	for _, m := range joined {
		balances = append(balances, domain.Balance{MemberID: m.ID, AmountCents: amounts[m.ID]})
	}
	return balances
}
