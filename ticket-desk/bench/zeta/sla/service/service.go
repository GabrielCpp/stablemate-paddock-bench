package service

import (
	"context"
	"log/slog"
	"sort"
	"time"

	"example.com/zeta/internal/apperr"
	"example.com/zeta/internal/auth"
	"example.com/zeta/internal/bus"
	"example.com/zeta/internal/clock"
	"example.com/zeta/internal/userdir"
	"example.com/zeta/sla/domain"
	"example.com/zeta/sla/store"
)

var (
	categories = []string{"hardware", "software", "access", "network", "other"}
	priorities = []string{"low", "normal", "high", "critical"}
)

type Directory interface {
	Caller(ctx context.Context) (userdir.Caller, error)
}

type TicketView struct {
	ID         string
	Title      string
	CustomerID string
	AssigneeID string
	TeamID     string
	Category   string
	Priority   string
	Status     string
	CreatedAt  time.Time
}

type SlaState struct {
	ResponseDue        *time.Time
	ResolutionDue      *time.Time
	ResponseBreached   bool
	ResolutionBreached bool
	Paused             bool
}

type Tickets interface {
	Get(ctx context.Context, id string) (TicketView, error)
	Sync(ctx context.Context, id string, state SlaState) error
	SetPriority(ctx context.Context, id, priority string) error
}

type Service struct {
	repo      *store.Store
	calendar  domain.Calendar
	directory Directory
	tickets   Tickets
	bus       bus.Publisher
	clock     clock.Clock
	logger    *slog.Logger
}

func New(repo *store.Store, calendar domain.Calendar, directory Directory, tickets Tickets, publisher bus.Publisher, clk clock.Clock, logger *slog.Logger) *Service {
	return &Service{repo: repo, calendar: calendar, directory: directory, tickets: tickets, bus: publisher, clock: clk, logger: logger}
}

func (s *Service) Calendar() domain.Calendar {
	return s.calendar
}

func (s *Service) staff(ctx context.Context) (userdir.Caller, error) {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return userdir.Caller{}, err
	}
	if !caller.IsStaff() {
		return userdir.Caller{}, apperr.Forbidden("only agents can use this")
	}
	return caller, nil
}

func (s *Service) ListPolicies(ctx context.Context) ([]domain.Policy, error) {
	if _, err := s.staff(ctx); err != nil {
		return nil, err
	}
	policies, err := s.repo.Policies(ctx)
	if err != nil {
		return nil, err
	}
	sort.Slice(policies, func(i, j int) bool { return policies[i].PK < policies[j].PK })
	return policies, nil
}

func (s *Service) GetPolicy(ctx context.Context, category, priority string) (domain.Policy, error) {
	if _, err := s.staff(ctx); err != nil {
		return domain.Policy{}, err
	}
	policy, found, err := s.repo.Policy(ctx, category, priority)
	if err != nil {
		return domain.Policy{}, err
	}
	if !found {
		return domain.Policy{}, apperr.NotFound("no policy for %s %s", category, priority)
	}
	return policy, nil
}

func contains(values []string, v string) bool {
	for _, item := range values {
		if item == v {
			return true
		}
	}
	return false
}

func (s *Service) UpsertPolicy(ctx context.Context, policy domain.Policy) (domain.Policy, error) {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return domain.Policy{}, err
	}
	if !caller.IsAdmin() {
		return domain.Policy{}, apperr.Forbidden("only admins edit SLA policies")
	}
	if !contains(categories, policy.Category) || !contains(priorities, policy.Priority) {
		return domain.Policy{}, apperr.Invalid("unknown category or priority")
	}
	if policy.FirstResponseMinutes <= 0 || policy.ResolutionMinutes < policy.FirstResponseMinutes {
		return domain.Policy{}, apperr.Invalid("resolution must be at least the first response and both positive")
	}
	stored := domain.NewPolicy(policy.Category, policy.Priority, policy.FirstResponseMinutes, policy.ResolutionMinutes, policy.NotifyTeamLead, policy.RaisePriority)
	existing, found, err := s.repo.Policy(ctx, policy.Category, policy.Priority)
	if err != nil {
		return domain.Policy{}, err
	}
	stored.Version = 1
	if found {
		stored.Version = existing.Version + 1
	}
	stored.LastActor = caller.Sub
	stored.UpdatedAt = s.clock.Now()
	if err := s.repo.PutPolicy(ctx, stored); err != nil {
		return domain.Policy{}, err
	}
	return stored, nil
}

func (s *Service) DeletePolicy(ctx context.Context, category, priority string) error {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return err
	}
	if !caller.IsAdmin() {
		return apperr.Forbidden("only admins edit SLA policies")
	}
	_, found, err := s.repo.Policy(ctx, category, priority)
	if err != nil {
		return err
	}
	if !found {
		return apperr.NotFound("no policy for %s %s", category, priority)
	}
	return s.repo.DeletePolicy(ctx, category, priority)
}

type TicketTimers struct {
	TicketID string
	TeamID   string
	Paused   bool
	Response *domain.Timer
	Resolve  *domain.Timer
}

func group(timers []domain.Timer) TicketTimers {
	var out TicketTimers
	for i := range timers {
		t := timers[i]
		out.TicketID = t.TicketID
		if t.TeamID != "" {
			out.TeamID = t.TeamID
		}
		switch t.Kind {
		case domain.KindResponse:
			out.Response = &t
		case domain.KindResolution:
			out.Resolve = &t
			out.Paused = !t.Running && !t.Stopped
		}
	}
	return out
}

func (s *Service) GetTicketSla(ctx context.Context, ticketID string) (TicketTimers, error) {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return TicketTimers{}, err
	}
	if !caller.IsStaff() {
		if _, err := s.tickets.Get(ctx, ticketID); err != nil {
			return TicketTimers{}, err
		}
	}
	timers, err := s.repo.Timers(ctx, ticketID)
	if err != nil {
		return TicketTimers{}, err
	}
	if len(timers) == 0 {
		return TicketTimers{}, apperr.NotFound("no SLA timers for %s", ticketID)
	}
	return group(timers), nil
}

type AtRisk struct {
	Timers    TicketTimers
	Kind      domain.Kind
	Due       time.Time
	Remaining int
}

func (s *Service) ListAtRisk(ctx context.Context, within int, team string) ([]AtRisk, error) {
	if _, err := s.staff(ctx); err != nil {
		return nil, err
	}
	active, err := s.repo.ActiveTimers(ctx)
	if err != nil {
		return nil, err
	}
	now := s.clock.Now()
	var out []AtRisk
	for _, t := range active {
		if team != "" && t.TeamID != team {
			continue
		}
		remaining := t.Remaining(s.calendar, now)
		if remaining > within {
			continue
		}
		all, err := s.repo.Timers(ctx, t.TicketID)
		if err != nil {
			return nil, err
		}
		out = append(out, AtRisk{Timers: group(all), Kind: t.Kind, Due: t.Due, Remaining: remaining})
	}
	sort.Slice(out, func(i, j int) bool { return out[i].Due.Before(out[j].Due) })
	return out, nil
}

type Attainment struct {
	TeamID            string
	Period            string
	ResponseMet       int
	ResponseBreached  int
	ResolutionMet     int
	ResolutionMissed  int
	AvgResponseMins   float64
	AvgResolutionMins float64
}

func periodWindow(period string, now time.Time) (string, time.Time) {
	switch period {
	case "day":
		return "day", now.AddDate(0, 0, -1)
	case "month":
		return "month", now.AddDate(0, 0, -30)
	default:
		return "week", now.AddDate(0, 0, -7)
	}
}

func (s *Service) GetAttainment(ctx context.Context, team, period string, from, to *time.Time) ([]Attainment, error) {
	if _, err := s.staff(ctx); err != nil {
		return nil, err
	}
	now := s.clock.Now()
	label, start := periodWindow(period, now)
	end := now
	if from != nil {
		start = *from
		label = "custom"
	}
	if to != nil {
		end = *to
		label = "custom"
	}
	timers, err := s.repo.AllTimers(ctx)
	if err != nil {
		return nil, err
	}
	type sums struct {
		a          Attainment
		respTotal  int
		solveTotal int
		respCount  int
		solveCount int
	}
	byTeam := map[string]*sums{}
	for _, t := range timers {
		if !t.Stopped || t.StoppedAt == nil || t.StoppedAt.Before(start) || t.StoppedAt.After(end) {
			continue
		}
		name := t.TeamID
		if name == "" {
			name = "unassigned"
		}
		if team != "" && name != team {
			continue
		}
		acc, ok := byTeam[name]
		if !ok {
			acc = &sums{a: Attainment{TeamID: name, Period: label}}
			byTeam[name] = acc
		}
		switch t.Kind {
		case domain.KindResponse:
			acc.respCount++
			acc.respTotal += t.ConsumedMinutes
			if t.Missed() {
				acc.a.ResponseBreached++
			} else {
				acc.a.ResponseMet++
			}
		case domain.KindResolution:
			acc.solveCount++
			acc.solveTotal += t.ConsumedMinutes
			if t.Missed() {
				acc.a.ResolutionMissed++
			} else {
				acc.a.ResolutionMet++
			}
		}
	}
	out := make([]Attainment, 0, len(byTeam))
	for _, acc := range byTeam {
		if acc.respCount > 0 {
			acc.a.AvgResponseMins = float64(acc.respTotal) / float64(acc.respCount)
		}
		if acc.solveCount > 0 {
			acc.a.AvgResolutionMins = float64(acc.solveTotal) / float64(acc.solveCount)
		}
		out = append(out, acc.a)
	}
	sort.Slice(out, func(i, j int) bool { return out[i].TeamID < out[j].TeamID })
	return out, nil
}

func (s *Service) systemOnly(ctx context.Context) error {
	claims, err := auth.Require(ctx)
	if err != nil {
		return err
	}
	if claims.Role != auth.RoleSystem {
		return apperr.Forbidden("only services can do this")
	}
	return nil
}

func (s *Service) Now() time.Time {
	return s.clock.Now()
}
