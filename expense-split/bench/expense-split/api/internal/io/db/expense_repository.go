package db

import (
	"context"

	"cloud.google.com/go/firestore"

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

// ListByGroup returns every expense recorded against groupID.
func (r *ExpenseRepository) ListByGroup(ctx context.Context, groupID string) ([]domain.Expense, error) {
	return r.List(ctx, func(col *firestore.CollectionRef) firestore.Query {
		return col.Where("group_id", "==", groupID).OrderBy("created_at", firestore.Desc)
	})
}
