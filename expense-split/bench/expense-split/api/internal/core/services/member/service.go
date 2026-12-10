// Package member holds the business logic for adding members to a group and checking
// membership. It is a minimal prerequisite for the expense-recording feature: no dedicated
// group-membership story has landed yet, so this package implements the smallest member read/
// write path the expense feature needs to validate "payer is a member of the group".
package member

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
	// ErrValidation indicates the caller supplied invalid input (e.g. an empty name).
	ErrValidation = errors.New("member: validation failed")
	// ErrGroupNotFound indicates no group exists for the given identifier.
	ErrGroupNotFound = errors.New("member: group not found")
)

// GroupRepository is the narrow port used to confirm a group exists before adding a member to
// it. Declared here (the consumer) rather than importing the group service's concrete type.
type GroupRepository interface {
	Get(ctx context.Context, id string) (*domain.Group, error)
}

// Repository is the port the member service depends on for persistence.
type Repository interface {
	Set(ctx context.Context, m domain.Member) error
	Get(ctx context.Context, id string) (*domain.Member, error)
	ListByGroup(ctx context.Context, groupID string) ([]domain.Member, error)
}

// Service contains the business logic for the member feature.
type Service struct {
	repo      Repository
	groupRepo GroupRepository
	logger    *zap.Logger
}

// NewService constructs a member Service.
func NewService(repo Repository, groupRepo GroupRepository, logger *zap.Logger) *Service {
	return &Service{repo: repo, groupRepo: groupRepo, logger: logger}
}

// Add validates and persists a new member belonging to groupID, returning the created member
// with a freshly generated, stable identifier.
func (s *Service) Add(ctx context.Context, groupID, name string) (*domain.Member, error) {
	if strings.TrimSpace(groupID) == "" {
		return nil, ErrValidation
	}
	trimmed := strings.TrimSpace(name)
	if trimmed == "" {
		return nil, ErrValidation
	}

	if _, err := s.groupRepo.Get(ctx, groupID); err != nil {
		if errors.Is(err, db.ErrNotFound) {
			return nil, ErrGroupNotFound
		}
		s.logger.Error("failed to look up group for member add", zap.Error(err))
		return nil, err
	}

	now := time.Now()
	newMember := domain.Member{
		ID:        uuid.NewString(),
		GroupID:   groupID,
		Name:      trimmed,
		CreatedAt: now,
		UpdatedAt: now,
	}

	if err := s.repo.Set(ctx, newMember); err != nil {
		s.logger.Error("failed to add member", zap.Error(err))
		return nil, err
	}

	s.logger.Info("member added", zap.String("memberID", newMember.ID), zap.String("groupID", groupID))
	return &newMember, nil
}

// List returns every member belonging to groupID, confirming the group exists first.
func (s *Service) List(ctx context.Context, groupID string) ([]domain.Member, error) {
	if strings.TrimSpace(groupID) == "" {
		return nil, ErrValidation
	}

	if _, err := s.groupRepo.Get(ctx, groupID); err != nil {
		if errors.Is(err, db.ErrNotFound) {
			return nil, ErrGroupNotFound
		}
		s.logger.Error("failed to look up group for member list", zap.Error(err))
		return nil, err
	}

	members, err := s.repo.ListByGroup(ctx, groupID)
	if err != nil {
		s.logger.Error("failed to list members", zap.Error(err))
		return nil, err
	}

	return members, nil
}

// IsMember reports whether memberID identifies a member of groupID.
func (s *Service) IsMember(ctx context.Context, groupID, memberID string) (bool, error) {
	m, err := s.repo.Get(ctx, memberID)
	if err != nil {
		if errors.Is(err, db.ErrNotFound) {
			return false, nil
		}
		s.logger.Error("failed to check membership", zap.Error(err))
		return false, err
	}

	return m.GroupID == groupID, nil
}
