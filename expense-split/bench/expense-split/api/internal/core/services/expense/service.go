// Package expense holds the business logic for recording expenses against a group.
package expense

import (
	"context"
	"errors"
	"strings"
	"time"

	"github.com/google/uuid"
	"go.uber.org/zap"

	"example.com/expense-split/api/internal/core/domain"
	"example.com/expense-split/api/internal/io/db"
)

// Domain-level sentinel errors. Controllers map these to HTTP errors.
var (
	// ErrValidation indicates the caller supplied invalid input (e.g. a non-positive amount or
	// an empty description). Create returns a *ValidationError wrapping this sentinel so callers
	// can both errors.Is against it and errors.As to recover which field(s) failed.
	ErrValidation = errors.New("expense: validation failed")
	// ErrGroupNotFound indicates no group exists for the given identifier.
	ErrGroupNotFound = errors.New("expense: group not found")
	// ErrPayerNotMember indicates the payer id does not belong to the target group.
	ErrPayerNotMember = errors.New("expense: payer is not a member of the group")
)

// ValidationError reports which field(s) failed validation in Create, keyed by API field name.
// Callers use errors.As to recover it instead of re-deriving the failed fields from the raw
// request.
type ValidationError struct {
	Fields map[string]string
}

func (e *ValidationError) Error() string { return ErrValidation.Error() }

// Unwrap allows errors.Is(err, ErrValidation) to keep working for callers that only care that
// validation failed, not which field.
func (e *ValidationError) Unwrap() error { return ErrValidation }

// Repository is the port the expense service depends on for persistence.
type Repository interface {
	Set(ctx context.Context, e domain.Expense) error
	ListByGroup(ctx context.Context, groupID string) ([]domain.Expense, error)
}

// GroupRepository is the narrow port used to confirm the target group exists.
type GroupRepository interface {
	Get(ctx context.Context, id string) (*domain.Group, error)
}

// MembershipChecker is the narrow port used to confirm the payer belongs to the group.
type MembershipChecker interface {
	IsMember(ctx context.Context, groupID, memberID string) (bool, error)
}

// Service contains the business logic for the expense feature.
type Service struct {
	repo       Repository
	groupRepo  GroupRepository
	membership MembershipChecker
	logger     *zap.Logger
}

// NewService constructs an expense Service.
func NewService(repo Repository, groupRepo GroupRepository, membership MembershipChecker, logger *zap.Logger) *Service {
	return &Service{repo: repo, groupRepo: groupRepo, membership: membership, logger: logger}
}

// Create validates and persists a new expense against groupID, returning the created expense
// with a freshly generated, stable identifier.
func (s *Service) Create(ctx context.Context, groupID, payerID string, amountCents int64, description string) (*domain.Expense, error) {
	trimmedDescription := strings.TrimSpace(description)
	if fields := invalidExpenseFields(amountCents, payerID, trimmedDescription); len(fields) > 0 {
		return nil, &ValidationError{Fields: fields}
	}

	if _, err := s.groupRepo.Get(ctx, groupID); err != nil {
		if errors.Is(err, db.ErrNotFound) {
			return nil, ErrGroupNotFound
		}
		s.logger.Error("failed to look up group for expense create", zap.Error(err))
		return nil, err
	}

	isMember, err := s.membership.IsMember(ctx, groupID, payerID)
	if err != nil {
		s.logger.Error("failed to check payer membership", zap.Error(err))
		return nil, err
	}
	if !isMember {
		return nil, ErrPayerNotMember
	}

	now := time.Now()
	newExpense := domain.Expense{
		ID:          uuid.NewString(),
		GroupID:     groupID,
		PayerID:     payerID,
		AmountCents: amountCents,
		Description: description,
		CreatedAt:   now,
		UpdatedAt:   now,
	}

	if err := s.repo.Set(ctx, newExpense); err != nil {
		s.logger.Error("failed to create expense", zap.Error(err))
		return nil, err
	}

	s.logger.Info("expense created", zap.String("expenseID", newExpense.ID), zap.String("groupID", groupID))
	return &newExpense, nil
}

// List returns every expense recorded against groupID, newest first, confirming the group exists
// first.
func (s *Service) List(ctx context.Context, groupID string) ([]domain.Expense, error) {
	if strings.TrimSpace(groupID) == "" {
		return nil, ErrValidation
	}

	if _, err := s.groupRepo.Get(ctx, groupID); err != nil {
		if errors.Is(err, db.ErrNotFound) {
			return nil, ErrGroupNotFound
		}
		s.logger.Error("failed to look up group for expense list", zap.Error(err))
		return nil, err
	}

	expenses, err := s.repo.ListByGroup(ctx, groupID)
	if err != nil {
		s.logger.Error("failed to list expenses", zap.Error(err))
		return nil, err
	}

	return expenses, nil
}

// invalidExpenseFields reports, by API field name, which of the Create inputs are invalid.
// trimmedDescription must already be strings.TrimSpace'd. The empty map means all inputs are
// valid.
func invalidExpenseFields(amountCents int64, payerID, trimmedDescription string) map[string]string {
	fields := map[string]string{}
	if amountCents <= 0 {
		fields["amountCents"] = "must be a positive integer"
	}
	if strings.TrimSpace(payerID) == "" {
		fields["payerId"] = "must not be empty"
	}
	if trimmedDescription == "" {
		fields["description"] = "must not be empty or whitespace-only"
	}
	return fields
}
