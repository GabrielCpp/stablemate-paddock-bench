// Package settlement holds the business logic for computing each group member's net balance
// from the group's membership and recorded expenses.
package settlement

import (
	"context"
	"errors"
	"sort"
	"strings"

	"go.uber.org/zap"

	"example.com/expense-split/api/internal/core/domain"
	"example.com/expense-split/api/internal/io/db"
)

// Domain-level sentinel errors. Controllers map these to HTTP errors.
var (
	// ErrValidation indicates the caller supplied invalid input (e.g. an empty group ID).
	ErrValidation = errors.New("settlement: validation failed")
	// ErrGroupNotFound indicates no group exists for the given identifier.
	ErrGroupNotFound = errors.New("settlement: group not found")
)

// GroupRepository is the narrow port used to confirm the target group exists.
type GroupRepository interface {
	Get(ctx context.Context, id string) (*domain.Group, error)
}

// MemberRepository is the narrow port used to list a group's current members.
type MemberRepository interface {
	ListByGroup(ctx context.Context, groupID string) ([]domain.Member, error)
}

// ExpenseRepository is the narrow port used to list a group's recorded expenses.
type ExpenseRepository interface {
	ListByGroup(ctx context.Context, groupID string) ([]domain.Expense, error)
}

// Service contains the business logic for the settlement feature.
type Service struct {
	groupRepo   GroupRepository
	memberRepo  MemberRepository
	expenseRepo ExpenseRepository
	logger      *zap.Logger
}

// NewService constructs a settlement Service.
func NewService(groupRepo GroupRepository, memberRepo MemberRepository, expenseRepo ExpenseRepository, logger *zap.Logger) *Service {
	return &Service{groupRepo: groupRepo, memberRepo: memberRepo, expenseRepo: expenseRepo, logger: logger}
}

// Settle computes the net balance (owed or owes, in integer cents) for every member of groupID.
//
// Each expense's amount is split evenly across all current members of the group at settlement
// time; a member's balance is the sum of what they paid across all recorded expenses minus the
// sum of their even share of every expense. All computation is done in integer cents: each
// expense's amount is divided by the member count using integer division, and any leftover cents
// (amount modulo member count) are each assigned one cent apiece, in the group's member order,
// starting from the payer.
//
// Member order is inferred as CreatedAt ascending, ties broken by ID, since there is no explicit
// sequence field on domain.Member (the closest available proxy for "the order members were added
// to the group").
func (s *Service) Settle(ctx context.Context, groupID string) ([]domain.Balance, error) {
	if strings.TrimSpace(groupID) == "" {
		return nil, ErrValidation
	}

	if _, err := s.groupRepo.Get(ctx, groupID); err != nil {
		if errors.Is(err, db.ErrNotFound) {
			return nil, ErrGroupNotFound
		}
		s.logger.Error("failed to look up group for settlement", zap.Error(err))
		return nil, err
	}

	members, err := s.memberRepo.ListByGroup(ctx, groupID)
	if err != nil {
		s.logger.Error("failed to list members for settlement", zap.Error(err))
		return nil, err
	}

	sort.Slice(members, func(i, j int) bool {
		if !members[i].CreatedAt.Equal(members[j].CreatedAt) {
			return members[i].CreatedAt.Before(members[j].CreatedAt)
		}
		return members[i].ID < members[j].ID
	})

	net := make(map[string]int64, len(members))
	for _, m := range members {
		net[m.ID] = 0
	}

	if len(members) > 0 {
		expenses, err := s.expenseRepo.ListByGroup(ctx, groupID)
		if err != nil {
			s.logger.Error("failed to list expenses for settlement", zap.Error(err))
			return nil, err
		}

		memberCount := int64(len(members))
		for _, e := range expenses {
			base := e.AmountCents / memberCount
			remainder := e.AmountCents % memberCount

			payerIndex := 0
			for i, m := range members {
				if m.ID == e.PayerID {
					payerIndex = i
					break
				}
			}

			for _, m := range members {
				net[m.ID] -= base
			}
			for r := int64(0); r < remainder; r++ {
				idx := (payerIndex + int(r)) % len(members)
				net[members[idx].ID]--
			}

			net[e.PayerID] += e.AmountCents
		}
	}

	balances := make([]domain.Balance, 0, len(members))
	for _, m := range members {
		amount := net[m.ID]
		owed := amount >= 0
		if !owed {
			amount = -amount
		}
		balances = append(balances, domain.Balance{
			MemberID:    m.ID,
			GroupID:     groupID,
			AmountCents: amount,
			Owed:        owed,
		})
	}

	return balances, nil
}
