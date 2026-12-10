package builders

import (
	"time"

	"dario.cat/mergo"

	"example.com/expense-split/api/internal/core/domain"
)

// BuildExpense returns a domain.Expense with deterministic happy-path defaults, merged with any
// fields set in in.
func BuildExpense(in domain.Expense) (domain.Expense, error) {
	def := domain.Expense{
		ID:          "expense-test-1",
		GroupID:     "group-test-1",
		PayerID:     "member-test-1",
		AmountCents: 1000,
		Description: "Test Expense",
		CreatedAt:   time.Date(2024, 1, 1, 0, 0, 0, 0, time.UTC),
		UpdatedAt:   time.Date(2024, 1, 1, 0, 0, 0, 0, time.UTC),
	}

	if err := mergo.Merge(&def, in, mergo.WithOverride); err != nil {
		return domain.Expense{}, err
	}
	return def, nil
}
