package domain

import (
	"sort"
	"strings"
	"time"
)

type SortKey string

const (
	SortCreated  SortKey = "created"
	SortUpdated  SortKey = "updated"
	SortPriority SortKey = "priority"
	SortSlaDue   SortKey = "sla_due"
)

type Filter struct {
	Statuses      []Status
	Category      Category
	Priority      Priority
	AssigneeID    string
	TeamID        string
	Tag           string
	CustomerID    string
	CreatedAfter  *time.Time
	CreatedBefore *time.Time
}

func (f Filter) Matches(t Ticket) bool {
	if len(f.Statuses) > 0 && !hasStatus(f.Statuses, t.Status) {
		return false
	}
	switch {
	case f.Category != "" && t.Category != f.Category:
		return false
	case f.Priority != "" && t.Priority != f.Priority:
		return false
	case f.AssigneeID != "" && t.AssigneeID != f.AssigneeID:
		return false
	case f.TeamID != "" && t.TeamID != f.TeamID:
		return false
	case f.CustomerID != "" && t.CustomerID != f.CustomerID:
		return false
	case f.Tag != "" && !t.HasTag(f.Tag):
		return false
	case f.CreatedAfter != nil && t.CreatedAt.Before(*f.CreatedAfter):
		return false
	case f.CreatedBefore != nil && !t.CreatedAt.Before(*f.CreatedBefore):
		return false
	}
	return true
}

func hasStatus(list []Status, status Status) bool {
	for _, s := range list {
		if s == status {
			return true
		}
	}
	return false
}

func Sort(tickets []Ticket, key SortKey, descending bool) {
	less := func(a, b Ticket) bool { return a.UpdatedAt.Before(b.UpdatedAt) }
	switch key {
	case SortCreated:
		less = func(a, b Ticket) bool { return a.CreatedAt.Before(b.CreatedAt) }
	case SortPriority:
		less = func(a, b Ticket) bool { return a.Priority.Rank() < b.Priority.Rank() }
	case SortSlaDue:
		sort.SliceStable(tickets, func(i, j int) bool {
			a, aok := nextDue(tickets[i])
			b, bok := nextDue(tickets[j])
			switch {
			case aok && bok:
				if descending {
					return a.After(b)
				}
				return a.Before(b)
			default:
				return aok && !bok
			}
		})
		return
	}
	sort.SliceStable(tickets, func(i, j int) bool {
		if descending {
			return less(tickets[j], tickets[i])
		}
		return less(tickets[i], tickets[j])
	})
}

func nextDue(t Ticket) (time.Time, bool) {
	var best *time.Time
	for _, due := range []*time.Time{t.Sla.ResponseDue, t.Sla.ResolutionDue} {
		if due != nil && (best == nil || due.Before(*best)) {
			best = due
		}
	}
	if best == nil || t.Status.Terminal() {
		return time.Time{}, false
	}
	return *best, true
}

func MineFirst(tickets []Ticket) {
	sort.SliceStable(tickets, func(i, j int) bool {
		a, b := tickets[i], tickets[j]
		if a.Status.Terminal() != b.Status.Terminal() {
			return !a.Status.Terminal()
		}
		return a.UpdatedAt.After(b.UpdatedAt)
	})
}

func RankSearch(tickets []Ticket, query string) []Ticket {
	q := strings.ToLower(strings.TrimSpace(query))
	var matched []Ticket
	for _, t := range tickets {
		if t.Matches(q) {
			matched = append(matched, t)
		}
	}
	score := func(t Ticket) int {
		switch {
		case strings.HasPrefix(strings.ToLower(t.ID), q):
			return 0
		case strings.Contains(strings.ToLower(t.Title), q):
			return 1
		}
		return 2
	}
	sort.SliceStable(matched, func(i, j int) bool {
		si, sj := score(matched[i]), score(matched[j])
		if si != sj {
			return si < sj
		}
		return matched[i].UpdatedAt.After(matched[j].UpdatedAt)
	})
	return matched
}

type Summary struct {
	Total         int
	ByStatus      map[string]int
	ByCategory    map[string]int
	ByPriority    map[string]int
	ByTeam        map[string]int
	OldestOpenAge time.Duration
}

func Summarize(tickets []Ticket, now time.Time) Summary {
	s := Summary{
		ByStatus:   map[string]int{},
		ByCategory: map[string]int{},
		ByPriority: map[string]int{},
		ByTeam:     map[string]int{},
	}
	for _, t := range tickets {
		s.Total++
		s.ByStatus[string(t.Status)]++
		s.ByCategory[string(t.Category)]++
		s.ByPriority[string(t.Priority)]++
		team := t.TeamID
		if team == "" {
			team = "unassigned"
		}
		s.ByTeam[team]++
		if t.Status == StatusOpen {
			if age := now.Sub(t.CreatedAt); age > s.OldestOpenAge {
				s.OldestOpenAge = age
			}
		}
	}
	return s
}
