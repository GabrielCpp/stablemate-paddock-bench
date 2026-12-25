// Package settlement holds the business logic for saying what each member of a group owes or is
// owed.
package settlement

import (
	"context"
	"errors"
	"math/big"
	"slices"

	"go.uber.org/zap"

	"example.com/expense-split/api/internal/core/domain"
	"example.com/expense-split/api/internal/io/db"
)

// ErrGroupNotFound indicates no group exists for the given identifier. Controllers map it to an
// HTTP error.
var ErrGroupNotFound = errors.New("settlement: group not found")

// GroupRepository is the narrow port used to confirm the group exists.
type GroupRepository interface {
	Get(ctx context.Context, id string) (*domain.Group, error)
}

// MemberRepository is the narrow port used to read the members of the group.
type MemberRepository interface {
	ListByGroup(ctx context.Context, groupID string) ([]domain.Member, error)
}

// ExpenseRepository is the narrow port used to read the expenses of the group.
type ExpenseRepository interface {
	ListByGroup(ctx context.Context, groupID string) ([]domain.Expense, error)
}

// Service contains the business logic for the settlement feature.
type Service struct {
	groups   GroupRepository
	members  MemberRepository
	expenses ExpenseRepository
	logger   *zap.Logger
}

// NewService constructs a settlement Service.
func NewService(groups GroupRepository, members MemberRepository, expenses ExpenseRepository, logger *zap.Logger) *Service {
	return &Service{groups: groups, members: members, expenses: expenses, logger: logger}
}

// Settle splits every expense of groupID evenly between the members it has now, and returns one
// balance per member, in the order they joined. The balances add up to zero.
func (s *Service) Settle(ctx context.Context, groupID string) ([]domain.Balance, error) {
	if _, err := s.groups.Get(ctx, groupID); err != nil {
		if errors.Is(err, db.ErrNotFound) {
			return nil, ErrGroupNotFound
		}
		s.logger.Error("failed to look up group for settlement", zap.Error(err))
		return nil, err
	}

	// A payer is a member before their expense is kept. Reading the expenses first makes sure
	// every payer is among the members read after them.
	expenses, err := s.expenses.ListByGroup(ctx, groupID)
	if err != nil {
		s.logger.Error("failed to list expenses for settlement", zap.Error(err))
		return nil, err
	}
	members, err := s.members.ListByGroup(ctx, groupID)
	if err != nil {
		s.logger.Error("failed to list members for settlement", zap.Error(err))
		return nil, err
	}

	cents := split(expenses, members)

	joined := slices.SortedStableFunc(slices.Values(members), func(a, b domain.Member) int {
		return a.CreatedAt.Compare(b.CreatedAt)
	})
	balances := make([]domain.Balance, 0, len(joined))
	for _, m := range joined {
		balances = append(balances, domain.Balance{GroupID: groupID, MemberID: m.ID, AmountCents: cents[m.ID]})
	}
	return balances, nil
}

// split returns what each member paid less their share of every expense, by member ID. The cents
// an even division leaves over are charged one each: to the payer first, then to the others in
// the order of members.
func split(expenses []domain.Expense, members []domain.Member) map[string]*big.Int {
	cents := make(map[string]*big.Int, len(members))
	for _, m := range members {
		cents[m.ID] = new(big.Int)
	}

	count := int64(len(members))
	for _, e := range expenses {
		share, leftover := e.AmountCents/count, e.AmountCents%count
		settle := func(memberID string, paid int64) {
			change := paid - share
			if leftover > 0 {
				change--
				leftover--
			}
			cents[memberID].Add(cents[memberID], big.NewInt(change))
		}

		settle(e.PayerID, e.AmountCents)
		for _, m := range members {
			if m.ID != e.PayerID {
				settle(m.ID, 0)
			}
		}
	}
	return cents
}
