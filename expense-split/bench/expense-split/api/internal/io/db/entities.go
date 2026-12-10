package db

import "time"

// GroupEntity is the Firestore document representation of a domain.Group.
type GroupEntity struct {
	Name      string    `firestore:"name"`
	CreatedAt time.Time `firestore:"created_at"`
	UpdatedAt time.Time `firestore:"updated_at"`
}

// MemberEntity is the Firestore document representation of a domain.Member.
type MemberEntity struct {
	GroupID   string    `firestore:"group_id"`
	Name      string    `firestore:"name"`
	CreatedAt time.Time `firestore:"created_at"`
	UpdatedAt time.Time `firestore:"updated_at"`
}

// ExpenseEntity is the Firestore document representation of a domain.Expense.
type ExpenseEntity struct {
	GroupID     string    `firestore:"group_id"`
	PayerID     string    `firestore:"payer_id"`
	AmountCents int64     `firestore:"amount_cents"`
	Description string    `firestore:"description"`
	CreatedAt   time.Time `firestore:"created_at"`
	UpdatedAt   time.Time `firestore:"updated_at"`
}
