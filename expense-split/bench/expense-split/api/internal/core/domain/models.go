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

type Balance struct {
	MemberID    string
	AmountCents *big.Int
}
