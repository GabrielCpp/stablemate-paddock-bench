// Package settlement holds the business logic that says what each member of a group is owed or
// owes.
package settlement

import (
	"context"
	"errors"

	"go.uber.org/zap"

	"example.com/expense-split/api/internal/core/domain"
	"example.com/expense-split/api/internal/io/db"
)

// Domain-level sentinel errors. Controllers map these to HTTP errors.
var (
	// ErrGroupNotFound indicates no group exists for the given identifier.
	ErrGroupNotFound = errors.New("settlement: group not found")
	// ErrPayerNotMember indicates an expense was paid by nobody in the group, so its balances
	// cannot add up to zero. No call can bring this about, so it means the stored data is corrupt.
	ErrPayerNotMember = errors.New("settlement: payer is not a member of the group")
	// ErrTotalTooLarge indicates the expenses of a group add up to more cents than an int64 holds,
	// so its balances could wrap around to wrong amounts.
	ErrTotalTooLarge = errors.New("settlement: total of the expenses is too large")
)

// GroupRepository is the narrow port used to confirm the group exists.
type GroupRepository interface {
	Get(ctx context.Context, id string) (*domain.Group, error)
}

// ExpenseRepository is the narrow port used to read what the group paid.
type ExpenseRepository interface {
	ListByGroup(ctx context.Context, groupID string) ([]domain.Expense, error)
}

// MemberRepository is the narrow port used to read who shares the expenses, in the order they
// joined.
type MemberRepository interface {
	ListByGroup(ctx context.Context, groupID string) ([]domain.Member, error)
}

// Service contains the business logic for the settlement feature.
type Service struct {
	groupRepo   GroupRepository
	expenseRepo ExpenseRepository
	memberRepo  MemberRepository
	logger      *zap.Logger
}

// NewService constructs a settlement Service.
func NewService(groupRepo GroupRepository, expenseRepo ExpenseRepository, memberRepo MemberRepository, logger *zap.Logger) *Service {
	return &Service{groupRepo: groupRepo, expenseRepo: expenseRepo, memberRepo: memberRepo, logger: logger}
}

// Settle returns the balance of every member of groupID, in the order the members are listed.
func (s *Service) Settle(ctx context.Context, groupID string) ([]domain.Balance, error) {
	if _, err := s.groupRepo.Get(ctx, groupID); err != nil {
		if errors.Is(err, db.ErrNotFound) {
			return nil, ErrGroupNotFound
		}
		s.logger.Error("failed to look up group for settlement", zap.Error(err))
		return nil, err
	}

	// Expenses are read before members. No call removes a member, so everybody who paid one of
	// these expenses is still listed afterwards. The other way round would miss a member who joined
	// and paid between the two reads.
	expenses, err := s.expenseRepo.ListByGroup(ctx, groupID)
	if err != nil {
		s.logger.Error("failed to list expenses for settlement", zap.Error(err))
		return nil, err
	}

	members, err := s.memberRepo.ListByGroup(ctx, groupID)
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
