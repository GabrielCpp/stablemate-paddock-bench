// Package settlement holds the business logic that says what each member of a group is owed or
// owes.
package settlement

import (
	"context"
	"errors"
	"fmt"
	"math/big"

	"example.com/expense-split/api/internal/core/domain"
	"example.com/expense-split/api/internal/io/db"
)

// ErrGroupNotFound indicates no group exists for the given identifier.
var ErrGroupNotFound = errors.New("settlement: group not found")

// GroupRepository is the narrow port used to confirm the group exists.
type GroupRepository interface {
	Get(ctx context.Context, id string) (*domain.Group, error)
}

// MemberRepository is the narrow port used to read the members who share the expenses.
type MemberRepository interface {
	ListByGroup(ctx context.Context, groupID string) ([]domain.Member, error)
}

// ExpenseRepository is the narrow port used to read the expenses to split.
type ExpenseRepository interface {
	ListByGroup(ctx context.Context, groupID string) ([]domain.Expense, error)
}

// Service contains the business logic for the settlement feature.
type Service struct {
	groups   GroupRepository
	members  MemberRepository
	expenses ExpenseRepository
}

// NewService constructs a settlement Service.
func NewService(groups GroupRepository, members MemberRepository, expenses ExpenseRepository) *Service {
	return &Service{groups: groups, members: members, expenses: expenses}
}

// Settle returns one balance for every member of groupID, in the order the group lists them.
// The balances add up to zero.
func (s *Service) Settle(ctx context.Context, groupID string) ([]domain.Balance, error) {
	if _, err := s.groups.Get(ctx, groupID); err != nil {
		if errors.Is(err, db.ErrNotFound) {
			return nil, ErrGroupNotFound
		}
		return nil, fmt.Errorf("look up group: %w", err)
	}

	// The expenses are read before the members. A payer joins before they pay, so every payer
	// read here is among the members, even when somebody joins and pays between the two reads.
	expenses, err := s.expenses.ListByGroup(ctx, groupID)
	if err != nil {
		return nil, fmt.Errorf("list expenses: %w", err)
	}
	members, err := s.members.ListByGroup(ctx, groupID)
	if err != nil {
		return nil, fmt.Errorf("list members: %w", err)
	}

	balances := make([]domain.Balance, len(members))
	for i, m := range members {
		balances[i] = domain.Balance{MemberID: m.ID, GroupID: groupID, AmountCents: new(big.Int)}
	}
	for _, e := range expenses {
		split(e, balances)
	}
	return balances, nil
}

// split credits e to its payer and charges every member an even share of it. The leftover cents
// go out one to a member: the payer first, then the others in order.
func split(e domain.Expense, balances []domain.Balance) {
	count := int64(len(balances))
	share, leftover := e.AmountCents/count, e.AmountCents%count

	nextTurn := int64(1)
	for i := range balances {
		turn, change := int64(0), -share
		if balances[i].MemberID == e.PayerID {
			change += e.AmountCents
		} else {
			turn = nextTurn
			nextTurn++
		}
		if turn < leftover {
			change--
		}
		total := balances[i].AmountCents
		total.Add(total, big.NewInt(change))
	}
}
