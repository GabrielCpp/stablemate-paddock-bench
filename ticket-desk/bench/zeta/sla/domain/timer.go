package domain

import (
	"sort"
	"time"
)

type Kind string

const (
	KindResponse   Kind = "response"
	KindResolution Kind = "resolution"
)

func Kinds() []Kind {
	return []Kind{KindResponse, KindResolution}
}

const (
	MetaSK        = "META"
	timerPrefix   = "TIMER#"
	EscalationSK  = "ESCALATION"
	warnPercent   = 80
	DefaultFirst  = 480
	DefaultSolve  = 2400
	policyPrefix  = "POLICY#"
	ticketPrefix  = "TICKET#"
	TimerSKPrefix = timerPrefix
)

func TicketPK(id string) string {
	return ticketPrefix + id
}

func TimerSK(kind Kind) string {
	return timerPrefix + string(kind)
}

type Timer struct {
	PK string `dynamodbav:"pk"`
	SK string `dynamodbav:"sk"`

	TicketID        string     `dynamodbav:"ticket_id"`
	Kind            Kind       `dynamodbav:"kind"`
	TargetMinutes   int        `dynamodbav:"target_minutes"`
	ConsumedMinutes int        `dynamodbav:"consumed_minutes"`
	Since           time.Time  `dynamodbav:"since"`
	Running         bool       `dynamodbav:"running"`
	Stopped         bool       `dynamodbav:"stopped"`
	StoppedAt       *time.Time `dynamodbav:"stopped_at,omitempty"`
	Due             time.Time  `dynamodbav:"due"`
	WarnAt          time.Time  `dynamodbav:"warn_at"`
	Warned          bool       `dynamodbav:"warned"`
	Breached        bool       `dynamodbav:"breached"`
	TeamID          string     `dynamodbav:"team_id,omitempty"`
	AssigneeID      string     `dynamodbav:"assignee_id,omitempty"`
	Title           string     `dynamodbav:"title,omitempty"`
	Version         int64      `dynamodbav:"version"`
	LastActor       string     `dynamodbav:"last_actor"`
	CreatedAt       time.Time  `dynamodbav:"created_at"`
	UpdatedAt       time.Time  `dynamodbav:"updated_at"`
}

func NewTimer(cal Calendar, ticketID string, kind Kind, target int, start time.Time) Timer {
	t := Timer{
		PK:            TicketPK(ticketID),
		SK:            TimerSK(kind),
		TicketID:      ticketID,
		Kind:          kind,
		TargetMinutes: target,
		Since:         start.UTC(),
		Running:       true,
		CreatedAt:     start.UTC(),
	}
	t.Schedule(cal)
	return t
}

func (t *Timer) Schedule(cal Calendar) {
	warn := t.TargetMinutes * warnPercent / 100
	t.Due = cal.AddBusinessMinutes(t.Since, max(t.TargetMinutes-t.ConsumedMinutes, 0))
	t.WarnAt = cal.AddBusinessMinutes(t.Since, max(warn-t.ConsumedMinutes, 0))
}

func (t Timer) Active() bool {
	return t.Running && !t.Stopped
}

func (t Timer) Consumed(cal Calendar, now time.Time) int {
	if t.Active() {
		return t.ConsumedMinutes + cal.BusinessMinutesBetween(t.Since, now)
	}
	return t.ConsumedMinutes
}

func (t Timer) Remaining(cal Calendar, now time.Time) int {
	return t.TargetMinutes - t.Consumed(cal, now)
}

func (t *Timer) Pause(cal Calendar, now time.Time) bool {
	if !t.Active() {
		return false
	}
	t.ConsumedMinutes += cal.BusinessMinutesBetween(t.Since, now)
	t.Running = false
	return true
}

func (t *Timer) Resume(cal Calendar, now time.Time) bool {
	if t.Running || t.Stopped {
		return false
	}
	t.Running = true
	t.Since = now.UTC()
	t.Schedule(cal)
	return true
}

func (t *Timer) Stop(cal Calendar, now time.Time) bool {
	if t.Stopped {
		return false
	}
	if t.Running {
		t.ConsumedMinutes += cal.BusinessMinutesBetween(t.Since, now)
	}
	at := now.UTC()
	t.Running = false
	t.Stopped = true
	t.StoppedAt = &at
	return true
}

func (t *Timer) Restart(cal Calendar, now time.Time) bool {
	if !t.Stopped {
		return false
	}
	t.Stopped = false
	t.StoppedAt = nil
	t.Running = true
	t.Since = now.UTC()
	t.Schedule(cal)
	return true
}

func (t *Timer) Retarget(cal Calendar, now time.Time, target int) bool {
	if target == t.TargetMinutes {
		return false
	}
	if t.Active() {
		t.ConsumedMinutes += cal.BusinessMinutesBetween(t.Since, now)
		t.Since = now.UTC()
	}
	t.TargetMinutes = target
	if !t.Stopped {
		t.Schedule(cal)
	}
	return true
}

func (t Timer) Check(now time.Time) (warn, breach bool) {
	if !t.Active() {
		return false, false
	}
	if !t.Breached && !now.Before(t.Due) {
		return false, true
	}
	if !t.Warned && !now.Before(t.WarnAt) {
		return true, false
	}
	return false, false
}

func (t Timer) Missed() bool {
	return t.Breached || t.ConsumedMinutes > t.TargetMinutes
}

type Policy struct {
	PK string `dynamodbav:"pk"`
	SK string `dynamodbav:"sk"`

	Category             string    `dynamodbav:"category"`
	Priority             string    `dynamodbav:"priority"`
	FirstResponseMinutes int       `dynamodbav:"first_response_minutes"`
	ResolutionMinutes    int       `dynamodbav:"resolution_minutes"`
	NotifyTeamLead       bool      `dynamodbav:"notify_team_lead"`
	RaisePriority        bool      `dynamodbav:"raise_priority"`
	Version              int64     `dynamodbav:"version"`
	LastActor            string    `dynamodbav:"last_actor"`
	UpdatedAt            time.Time `dynamodbav:"updated_at"`
}

func PolicyPK(category, priority string) string {
	return policyPrefix + category + "#" + priority
}

func NewPolicy(category, priority string, first, resolution int, notifyLead, raise bool) Policy {
	return Policy{
		PK:                   PolicyPK(category, priority),
		SK:                   MetaSK,
		Category:             category,
		Priority:             priority,
		FirstResponseMinutes: first,
		ResolutionMinutes:    resolution,
		NotifyTeamLead:       notifyLead,
		RaisePriority:        raise,
	}
}

func Resolve(policies []Policy, category, priority string) Policy {
	sorted := append([]Policy(nil), policies...)
	sort.Slice(sorted, func(i, j int) bool { return sorted[i].PK < sorted[j].PK })
	for _, p := range sorted {
		if p.Category == category && p.Priority == priority {
			return p
		}
	}
	for _, p := range sorted {
		if p.Priority == priority {
			return p
		}
	}
	return NewPolicy("", priority, DefaultFirst, DefaultSolve, true, false)
}

func StopsResponse(status string) bool {
	return status != "open" && status != "triaged"
}
