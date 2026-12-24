package db

import (
	"context"

	"cloud.google.com/go/firestore"
	"github.com/google/uuid"

	"example.com/expense-split/api/internal/core/domain"
)

// expensesCollection is the Firestore collection expenses are stored in.
const expensesCollection = "expenses"

// ExpenseRepository is the Firestore-backed repository for domain.Expense, with expense-specific
// query helpers layered on top of the generic Repository.
type ExpenseRepository struct {
	*Repository[domain.Expense, ExpenseEntity]
}

// NewExpenseRepository builds the Firestore-backed repository for domain.Expense, bound to the
// "expenses" collection.
func NewExpenseRepository(client *firestore.Client) *ExpenseRepository {
	return &ExpenseRepository{
		Repository: NewRepository[domain.Expense, ExpenseEntity](client, expensesCollection, ExpenseToDomain, ExpenseToEntity),
	}
}

func (r *ExpenseRepository) ListByGroup(ctx context.Context, groupID string) ([]domain.Expense, error) {
	if uuid.Validate(groupID) != nil {
		return []domain.Expense{}, nil
	}
	return r.List(ctx, inGroup(groupID))
}
