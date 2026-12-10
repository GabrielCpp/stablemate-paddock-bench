// Package group holds the business logic for creating and fetching expense groups.
package group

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
	ErrValidation = errors.New("group: validation failed")
	// ErrNotFound indicates no group exists for the given identifier.
	ErrNotFound = errors.New("group: not found")
)

// Repository is the port the group service depends on. Signatures are expressed purely in
// domain terms — no Firestore or other infrastructure type may appear here.
type Repository interface {
	Get(ctx context.Context, id string) (*domain.Group, error)
	Set(ctx context.Context, group domain.Group) error
}

// Service contains the business logic for the group feature.
type Service struct {
	repo   Repository
	logger *zap.Logger
}

// NewService constructs a group Service.
func NewService(repo Repository, logger *zap.Logger) *Service {
	return &Service{repo: repo, logger: logger}
}

// Create validates and persists a new group with the given name, returning the created group
// with a freshly generated, stable identifier.
func (s *Service) Create(ctx context.Context, name string) (*domain.Group, error) {
	trimmed := strings.TrimSpace(name)
	if trimmed == "" {
		return nil, ErrValidation
	}

	now := time.Now().UTC().Truncate(time.Microsecond)
	newGroup := domain.Group{
		ID:        uuid.NewString(),
		Name:      name,
		CreatedAt: now,
		UpdatedAt: now,
	}

	if err := s.repo.Set(ctx, newGroup); err != nil {
		s.logger.Error("failed to create group", zap.Error(err))
		return nil, err
	}

	s.logger.Info("group created", zap.String("groupID", newGroup.ID))
	return &newGroup, nil
}

// Get fetches a group by its identifier. Returns ErrNotFound if no such group exists.
func (s *Service) Get(ctx context.Context, id string) (*domain.Group, error) {
	if strings.TrimSpace(id) == "" {
		return nil, ErrValidation
	}

	g, err := s.repo.Get(ctx, id)
	if err != nil {
		if errors.Is(err, db.ErrNotFound) {
			return nil, ErrNotFound
		}
		s.logger.Error("failed to get group", zap.Error(err))
		return nil, err
	}

	return g, nil
}
