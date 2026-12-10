// Package builders holds shared, deterministic test-data builders importable from any
// package's tests.
package builders

import (
	"time"

	"dario.cat/mergo"

	"example.com/expense-split/api/internal/core/domain"
)

// BuildGroup returns a domain.Group with deterministic happy-path defaults, merged with any
// fields set in in.
func BuildGroup(in domain.Group) (domain.Group, error) {
	def := domain.Group{
		ID:        "group-test-1",
		Name:      "Test Group",
		CreatedAt: time.Date(2024, 1, 1, 0, 0, 0, 0, time.UTC),
		UpdatedAt: time.Date(2024, 1, 1, 0, 0, 0, 0, time.UTC),
	}

	if err := mergo.Merge(&def, in, mergo.WithOverride); err != nil {
		return domain.Group{}, err
	}
	return def, nil
}
