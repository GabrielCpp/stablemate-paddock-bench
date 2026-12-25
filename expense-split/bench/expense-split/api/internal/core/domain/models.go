package domain

import (
	"math/big"
	"time"
)

// Group represents a shared expense group.
type Group struct {
	ID        string
	Name      string
	CreatedAt time.Time
	UpdatedAt time.Time
}

// Member represents a person belonging to a group.
type Member struct {
	ID        string
	GroupID   string
	Name      string
	CreatedAt time.Time
	UpdatedAt time.Time
}

// Expense represents an amount paid by a group member on behalf of the group.
type Expense struct {
	ID          string
	GroupID     string
	PayerID     string
	AmountCents int64
	Description string
	CreatedAt   time.Time
	UpdatedAt   time.Time
}

// Balance represents what one member is owed by the group (positive) or owes it (negative).
// AmountCents is a sum over any number of expenses, so it has no largest value.
type Balance struct {
	GroupID     string
	MemberID    string
	AmountCents *big.Int
}
