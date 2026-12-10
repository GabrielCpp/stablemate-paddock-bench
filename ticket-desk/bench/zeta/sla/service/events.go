package service

import (
	"context"
	"time"

	"example.com/zeta/internal/apperr"
	"example.com/zeta/internal/bus"
	"example.com/zeta/sla/domain"
)

const maxAttempts = 4

func raised(priority string) string {
	for i, p := range priorities {
		if p == priority && i+1 < len(priorities) {
			return priorities[i+1]
		}
	}
	return priority
}

func stateOf(timers []domain.Timer) SlaState {
	grouped := group(timers)
	var state SlaState
	if grouped.Response != nil {
		due := grouped.Response.Due
		state.ResponseDue = &due
		state.ResponseBreached = grouped.Response.Breached
	}
	if grouped.Resolve != nil {
		due := grouped.Resolve.Due
		state.ResolutionDue = &due
		state.ResolutionBreached = grouped.Resolve.Breached
	}
	state.Paused = grouped.Paused
	return state
}

func (s *Service) Sync(ctx context.Context, ticketID string) error {
	timers, err := s.repo.Timers(ctx, ticketID)
	if err != nil || len(timers) == 0 {
		return err
	}
	return s.tickets.Sync(ctx, ticketID, stateOf(timers))
}

func (s *Service) policyFor(ctx context.Context, category, priority string) (domain.Policy, error) {
	policies, err := s.repo.Policies(ctx)
	if err != nil {
		return domain.Policy{}, err
	}
	return domain.Resolve(policies, category, priority), nil
}

func snapshotTime(snapshot bus.Snapshot, key string, fallback time.Time) time.Time {
	if parsed, err := time.Parse(time.RFC3339Nano, snapshot.String(key)); err == nil {
		return parsed
	}
	return fallback
}

func (s *Service) Apply(ctx context.Context, ev bus.TicketChanged) error {
	if err := s.apply(ctx, ev); err != nil {
		return err
	}
	return s.Sync(ctx, ev.TicketID)
}

func (s *Service) apply(ctx context.Context, ev bus.TicketChanged) error {
	timers, err := s.repo.Timers(ctx, ev.TicketID)
	if err != nil {
		return err
	}
	if len(timers) == 0 {
		return s.start(ctx, ev)
	}
	if ev.Kind == "created" {
		return nil
	}
	for _, timer := range timers {
		if err := s.update(ctx, timer, ev); err != nil {
			return err
		}
	}
	return nil
}

func (s *Service) start(ctx context.Context, ev bus.TicketChanged) error {
	snap := ev.Snapshot
	started := snapshotTime(snap, "created_at", ev.OccurredAt)
	policy, err := s.policyFor(ctx, snap.String("category"), snap.String("priority"))
	if err != nil {
		return err
	}
	targets := map[domain.Kind]int{domain.KindResponse: policy.FirstResponseMinutes, domain.KindResolution: policy.ResolutionMinutes}
	for _, kind := range domain.Kinds() {
		timer := domain.NewTimer(s.calendar, ev.TicketID, kind, targets[kind], started)
		timer.TeamID = snap.String("team_id")
		timer.AssigneeID = snap.String("assignee_id")
		timer.Title = snap.String("title")
		timer.LastActor = ev.Actor
		if kind == domain.KindResponse && s.respondsNow(ev) {
			timer.Stop(s.calendar, started)
		}
		if err := s.repo.CreateTimer(ctx, timer); err != nil && !apperr.Is(err, apperr.KindConflict) {
			return err
		}
	}
	return nil
}

func (s *Service) respondsNow(ev bus.TicketChanged) bool {
	snap := ev.Snapshot
	if domain.StopsResponse(snap.String("status")) {
		return true
	}
	return s.agentAction(ev)
}

func (s *Service) agentAction(ev bus.TicketChanged) bool {
	if ev.Actor == "" || ev.Actor == "seed" || len(ev.Actor) > 4 && ev.Actor[:4] == "svc:" {
		return false
	}
	return ev.Actor != ev.Snapshot.String("customer_id")
}

func (s *Service) update(ctx context.Context, timer domain.Timer, ev bus.TicketChanged) error {
	for attempt := 0; attempt < maxAttempts; attempt++ {
		updated, changed, err := s.transition(ctx, timer, ev)
		if err != nil {
			return err
		}
		if !changed {
			return nil
		}
		updated.LastActor = ev.Actor
		_, err = s.repo.SaveTimer(ctx, timer, updated, s.clock.Now())
		if !apperr.Is(err, apperr.KindConflict) {
			return err
		}
		fresh, found, err := s.repo.Timer(ctx, timer.TicketID, timer.Kind)
		if err != nil || !found {
			return err
		}
		timer = fresh
	}
	return apperr.Conflict("timer %s %s kept changing", timer.TicketID, timer.Kind)
}

func (s *Service) transition(ctx context.Context, timer domain.Timer, ev bus.TicketChanged) (domain.Timer, bool, error) {
	now := ev.OccurredAt
	if now.IsZero() {
		now = s.clock.Now()
	}
	cal := s.calendar
	snap := ev.Snapshot
	changed := false
	var fromStatus, toStatus string
	var retarget bool
	for _, c := range ev.Changes {
		switch c.Field {
		case "status":
			fromStatus, toStatus = c.From, c.To
		case "priority", "category":
			retarget = true
		}
	}
	if toStatus != "" {
		switch toStatus {
		case "pending_customer":
			changed = timer.Pause(cal, now) || changed
		case "resolved", "closed", "cancelled":
			changed = timer.Stop(cal, now) || changed
		default:
			if timer.Kind == domain.KindResolution && fromStatus == "resolved" {
				changed = timer.Restart(cal, now) || changed
			}
			changed = timer.Resume(cal, now) || changed
		}
	}
	if timer.Kind == domain.KindResponse {
		responds := (toStatus != "" && domain.StopsResponse(toStatus)) || s.agentAction(ev)
		if responds {
			changed = timer.Stop(cal, now) || changed
		}
	}
	if retarget && !timer.Stopped {
		policy, err := s.policyFor(ctx, snap.String("category"), snap.String("priority"))
		if err != nil {
			return timer, false, err
		}
		target := policy.FirstResponseMinutes
		if timer.Kind == domain.KindResolution {
			target = policy.ResolutionMinutes
		}
		changed = timer.Retarget(cal, now, target) || changed
	}
	for field, current := range map[string]*string{"team_id": &timer.TeamID, "assignee_id": &timer.AssigneeID, "title": &timer.Title} {
		if value := snap.String(field); value != *current {
			*current = value
			changed = true
		}
	}
	return timer, changed, nil
}

func (s *Service) Tick(ctx context.Context) (int, error) {
	active, err := s.repo.ActiveTimers(ctx)
	if err != nil {
		return 0, err
	}
	now := s.clock.Now()
	emitted := 0
	touched := map[string]bool{}
	for _, timer := range active {
		warn, breach := timer.Check(now)
		if !warn && !breach {
			continue
		}
		detailType := bus.DetailSlaBreachWarning
		updated := timer
		updated.Warned = true
		if breach {
			detailType = bus.DetailSlaBreached
			updated.Breached = true
		}
		event := bus.SlaEvent{TicketID: timer.TicketID, Timer: string(timer.Kind), Due: timer.Due, Team: timer.TeamID, Assignee: timer.AssigneeID, Title: timer.Title}
		if _, err := s.bus.Publish(ctx, bus.SourceSla, detailType, event); err != nil {
			s.logger.WarnContext(ctx, "sla event not published", "ticket", timer.TicketID, "timer", timer.Kind, "error", err)
			continue
		}
		updated.LastActor = "svc:sla"
		if _, err := s.repo.SaveTimer(ctx, timer, updated, now); err != nil {
			s.logger.WarnContext(ctx, "sla timer not saved", "ticket", timer.TicketID, "timer", timer.Kind, "error", err)
			continue
		}
		emitted++
		touched[timer.TicketID] = true
	}
	for id := range touched {
		if err := s.Sync(ctx, id); err != nil {
			s.logger.WarnContext(ctx, "sla state not synced", "ticket", id, "error", err)
		}
	}
	return emitted, nil
}

func (s *Service) Escalate(ctx context.Context, ev bus.SlaEvent) error {
	view, err := s.tickets.Get(ctx, ev.TicketID)
	if err != nil {
		if apperr.Is(err, apperr.KindNotFound) {
			return nil
		}
		return err
	}
	policy, err := s.policyFor(ctx, view.Category, view.Priority)
	if err != nil {
		return err
	}
	next := raised(view.Priority)
	if !policy.RaisePriority || next == view.Priority {
		return nil
	}
	first, err := s.repo.MarkEscalated(ctx, ev.TicketID, s.clock.Now())
	if err != nil || !first {
		return err
	}
	return s.tickets.SetPriority(ctx, ev.TicketID, next)
}
