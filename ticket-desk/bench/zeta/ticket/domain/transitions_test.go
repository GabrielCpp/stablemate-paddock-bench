package domain

import (
	"testing"
	"time"

	"github.com/stretchr/testify/require"

	"example.com/zeta/internal/auth"
	"example.com/zeta/internal/userdir"
)

var (
	casey = userdir.Caller{Sub: "casey", Role: auth.RoleCustomer}
	dana  = userdir.Caller{Sub: "dana", Role: auth.RoleCustomer}
	alex  = userdir.Caller{Sub: "alex", Role: auth.RoleAgent, TeamID: "workplace"}
	admin = userdir.Caller{Sub: "admin", Role: auth.RoleAdmin}
)

func sample() Ticket {
	return Ticket{ID: "TD-1", CustomerID: "casey", AssigneeID: "alex", Status: StatusOpen, Priority: PriorityNormal}
}

func TestForwardTransitions(t *testing.T) {
	allowed := map[Status][]Status{
		StatusOpen:            {StatusTriaged, StatusInProgress},
		StatusTriaged:         {StatusInProgress, StatusPendingCustomer},
		StatusInProgress:      {StatusPendingCustomer, StatusResolved},
		StatusPendingCustomer: {StatusInProgress, StatusResolved},
		StatusResolved:        {StatusClosed},
	}
	for _, from := range Statuses() {
		for _, to := range Statuses() {
			want := false
			for _, next := range allowed[from] {
				want = want || next == to
			}
			require.Equal(t, want, CanTransition(from, to), "%s to %s", from, to)
		}
	}
}

func TestOnlyLiveTicketsCancel(t *testing.T) {
	require.True(t, CanCancel(StatusOpen))
	require.True(t, CanCancel(StatusResolved))
	require.False(t, CanCancel(StatusClosed))
	require.False(t, CanCancel(StatusCancelled))
}

func TestReopenWindow(t *testing.T) {
	now := time.Date(2026, 3, 10, 12, 0, 0, 0, time.UTC)
	window := 7 * 24 * time.Hour
	recent := now.Add(-48 * time.Hour)
	old := now.Add(-8 * 24 * time.Hour)
	require.True(t, CanReopen(StatusResolved, &recent, now, window))
	require.True(t, CanReopen(StatusResolved, nil, now, window))
	require.False(t, CanReopen(StatusResolved, &old, now, window))
	require.False(t, CanReopen(StatusInProgress, &recent, now, window))
	require.False(t, CanReopen(StatusClosed, &recent, now, window))
}

func TestCustomerReplyResumesOnlyPendingCustomer(t *testing.T) {
	require.True(t, ResumesOnCustomerReply(StatusPendingCustomer))
	for _, s := range []Status{StatusOpen, StatusTriaged, StatusInProgress, StatusResolved} {
		require.False(t, ResumesOnCustomerReply(s), s)
	}
}

func TestInitialStatus(t *testing.T) {
	require.Equal(t, StatusOpen, InitialStatus(casey, false, PriorityCritical))
	require.Equal(t, StatusOpen, InitialStatus(alex, true, PriorityNormal))
	require.Equal(t, StatusInProgress, InitialStatus(alex, true, PriorityCritical))
	require.Equal(t, StatusOpen, InitialStatus(alex, false, PriorityCritical))
}

func TestPriorityChoice(t *testing.T) {
	require.True(t, CanChoosePriority(casey, PriorityNormal))
	require.True(t, CanChoosePriority(casey, PriorityLow))
	require.False(t, CanChoosePriority(casey, PriorityHigh))
	require.False(t, CanChoosePriority(casey, PriorityCritical))
	require.True(t, CanChoosePriority(alex, PriorityCritical))
}

func TestReadingAndCommenting(t *testing.T) {
	ticket := sample()
	ticket.WatcherIDs = []string{"dana"}
	require.True(t, CanRead(casey, ticket))
	require.True(t, CanRead(alex, ticket))
	require.True(t, CanRead(admin, ticket))
	require.True(t, CanRead(dana, ticket))
	require.True(t, CanComment(casey, ticket))
	require.False(t, CanComment(dana, ticket))
	stranger := userdir.Caller{Sub: "someone", Role: auth.RoleCustomer}
	require.False(t, CanRead(stranger, ticket))
	require.False(t, CanComment(stranger, ticket))
}

func TestInternalNotesAreStaffOnly(t *testing.T) {
	require.False(t, CanPostInternal(casey))
	require.False(t, CanSeeInternal(casey))
	require.True(t, CanPostInternal(alex))
	require.True(t, CanSeeInternal(admin))
}

func TestOnlyTheCustomerReopens(t *testing.T) {
	ticket := sample()
	require.True(t, CanReopenTicket(casey, ticket))
	require.False(t, CanReopenTicket(alex, ticket))
	require.False(t, CanReopenTicket(dana, ticket))
}

func TestWatcherManagement(t *testing.T) {
	ticket := sample()
	require.True(t, CanManageWatcher(alex, ticket, "dana"))
	require.True(t, CanManageWatcher(casey, ticket, "casey"))
	require.False(t, CanManageWatcher(casey, ticket, "dana"))
	require.False(t, CanManageWatcher(dana, ticket, "dana"))
}

func TestClosedTicketsTakeNoComments(t *testing.T) {
	require.True(t, AcceptsComments(StatusResolved))
	require.False(t, AcceptsComments(StatusClosed))
	require.False(t, AcceptsComments(StatusCancelled))
}

func TestOnBehalfIsStaffOnly(t *testing.T) {
	require.True(t, CanCreateOnBehalf(alex))
	require.False(t, CanCreateOnBehalf(casey))
}
