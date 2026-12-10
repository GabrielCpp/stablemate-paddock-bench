package domain

import (
	"time"

	"example.com/zeta/internal/userdir"
)

var forward = map[Status][]Status{
	StatusOpen:            {StatusTriaged, StatusInProgress},
	StatusTriaged:         {StatusInProgress, StatusPendingCustomer},
	StatusInProgress:      {StatusPendingCustomer, StatusResolved},
	StatusPendingCustomer: {StatusInProgress, StatusResolved},
	StatusResolved:        {StatusClosed},
}

func CanTransition(from, to Status) bool {
	for _, next := range forward[from] {
		if next == to {
			return true
		}
	}
	return false
}

func CanCancel(from Status) bool {
	return !from.Terminal()
}

func CanReopen(from Status, resolvedAt *time.Time, now time.Time, window time.Duration) bool {
	if from != StatusResolved {
		return false
	}
	return resolvedAt == nil || now.Sub(*resolvedAt) <= window
}

func ResumesOnCustomerReply(from Status) bool {
	return from == StatusPendingCustomer
}

func AcceptsComments(from Status) bool {
	return !from.Terminal()
}

func InitialStatus(creator userdir.Caller, onBehalf bool, priority Priority) Status {
	if onBehalf && creator.IsStaff() && priority == PriorityCritical {
		return StatusInProgress
	}
	return StatusOpen
}

func CanCreateOnBehalf(c userdir.Caller) bool {
	return c.IsStaff()
}

func CanChoosePriority(c userdir.Caller, p Priority) bool {
	return c.IsStaff() || p == PriorityLow || p == PriorityNormal
}

func IsParty(c userdir.Caller, t Ticket) bool {
	return c.Sub == t.CustomerID || (t.AssigneeID != "" && c.Sub == t.AssigneeID)
}

func CanRead(c userdir.Caller, t Ticket) bool {
	return c.IsStaff() || IsParty(c, t) || t.IsWatcher(c.Sub)
}

func CanComment(c userdir.Caller, t Ticket) bool {
	return c.IsStaff() || IsParty(c, t)
}

func CanPostInternal(c userdir.Caller) bool {
	return c.IsStaff()
}

func CanSeeInternal(c userdir.Caller) bool {
	return c.IsStaff()
}

func CanReopenTicket(c userdir.Caller, t Ticket) bool {
	return c.Sub == t.CustomerID
}

func CanManageWatcher(c userdir.Caller, t Ticket, target string) bool {
	if c.IsStaff() {
		return true
	}
	return target == c.Sub && CanRead(c, t)
}
