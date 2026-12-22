package db

import (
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
