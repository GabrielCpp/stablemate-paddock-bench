package domain

import "time"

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

// Balance represents a group member's net settlement position: positive AmountCents with Owed
// true means the member is owed money; positive AmountCents with Owed false means the member
// owes money. AmountCents is always non-negative; the sign is carried by Owed.
type Balance struct {
	MemberID    string
	GroupID     string
	AmountCents int64
	Owed        bool
}
