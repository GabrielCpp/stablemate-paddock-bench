// Package settlement holds the business logic that says what each member of a group owes or is
// owed.
package settlement

import (
	"context"
	"errors"
	"strings"

	"go.uber.org/zap"

	"example.com/expense-split/api/internal/core/domain"
	"example.com/expense-split/api/internal/io/db"
)

// ErrGroupNotFound indicates no group exists for the given identifier.
var ErrGroupNotFound = errors.New("settlement: group not found")

// GroupRepository is the narrow port used to confirm the group exists.
type GroupRepository interface {
	Get(ctx context.Context, id string) (*domain.Group, error)
}

// ExpenseRepository is the narrow port used to read the expenses of a group, in any order.
type ExpenseRepository interface {
	ListByGroup(ctx context.Context, groupID string) ([]domain.Expense, error)
}

// MemberRepository is the narrow port used to read the members of a group, in the order the
// group lists them.
type MemberRepository interface {
	ListByGroup(ctx context.Context, groupID string) ([]domain.Member, error)
}

// Service contains the business logic for the settlement feature.
type Service struct {
	groups   GroupRepository
	expenses ExpenseRepository
	members  MemberRepository
	logger   *zap.Logger
}

// NewService constructs a settlement Service.
func NewService(groups GroupRepository, expenses ExpenseRepository, members MemberRepository, logger *zap.Logger) *Service {
	return &Service{groups: groups, expenses: expenses, members: members, logger: logger}
}

// Settle returns the balance of every member of groupID, in the order the group lists them. The
// balances add up to zero.
func (s *Service) Settle(ctx context.Context, groupID string) ([]domain.Balance, error) {
	if strings.TrimSpace(groupID) == "" {
		return nil, ErrGroupNotFound
	}

	if _, err := s.groups.Get(ctx, groupID); err != nil {
		if errors.Is(err, db.ErrNotFound) {
			return nil, ErrGroupNotFound
		}
		s.logger.Error("failed to look up group for settlement", zap.Error(err))
		return nil, err
	}

	// Expenses are read before members. Members are never removed, so whoever paid an expense
	// read here is in the list read next, even when they join while this runs.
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

	balances, err := split(members, expenses)
	if err != nil {
		s.logger.Error("failed to split expenses", zap.String("groupID", groupID), zap.Error(err))
		return nil, err
	}

	return balances, nil
}
