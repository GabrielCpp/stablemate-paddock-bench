package builders

import (
	"time"

	"dario.cat/mergo"

	"example.com/expense-split/api/internal/core/domain"
)

// BuildMember returns a domain.Member with deterministic happy-path defaults, merged with any
// fields set in in.
func BuildMember(in domain.Member) (domain.Member, error) {
	def := domain.Member{
		ID:        "member-test-1",
		GroupID:   "group-test-1",
		Name:      "Test Member",
		CreatedAt: time.Date(2024, 1, 1, 0, 0, 0, 0, time.UTC),
		UpdatedAt: time.Date(2024, 1, 1, 0, 0, 0, 0, time.UTC),
	}

	if err := mergo.Merge(&def, in, mergo.WithOverride); err != nil {
		return domain.Member{}, err
	}
	return def, nil
}
