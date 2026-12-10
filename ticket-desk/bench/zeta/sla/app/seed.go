package app

import (
	"context"
	"time"

	"example.com/zeta/internal/auth"
	"example.com/zeta/internal/seeddata"
	"example.com/zeta/sla/domain"
	"example.com/zeta/sla/service"
)

const seedActor = "seed"

func (c *Container) Seed(ctx context.Context) (int, error) {
	svcCtx := auth.AsService(ctx, c.Settings.ServiceToken.Reveal(), "sla")
	for _, p := range seeddata.Policies() {
		_, found, err := c.Store.Policy(ctx, p.Category, p.Priority)
		if err != nil {
			return 0, err
		}
		if found {
			continue
		}
		policy := domain.NewPolicy(p.Category, p.Priority, p.FirstResponseMins, p.ResolutionMins, true, true)
		policy.Version = 1
		policy.LastActor = seedActor
		policy.UpdatedAt = time.Now().UTC()
		if err := c.Store.PutPolicy(ctx, policy); err != nil {
			return 0, err
		}
	}
	policies, err := c.Store.Policies(ctx)
	if err != nil {
		return 0, err
	}
	now := time.Now().UTC()
	created := 0
	for i, sample := range seeddata.Tickets() {
		id := seeddata.TicketID(i)
		existing, err := c.Store.Timers(ctx, id)
		if err != nil {
			return created, err
		}
		if len(existing) > 0 {
			continue
		}
		view, err := c.Tickets.Get(svcCtx, id)
		if err != nil {
			return created, err
		}
		policy := domain.Resolve(policies, view.Category, view.Priority)
		for _, timer := range c.seedTimers(now, view, sample, policy, i == seeddata.BreachedTicketIndex()) {
			if err := c.Store.CreateTimer(ctx, timer); err != nil {
				return created, err
			}
		}
		if err := c.Service.Sync(svcCtx, id); err != nil {
			c.Logger.Warn("seeded timers not synced to the ticket", "ticket", id, "error", err)
		}
		created++
	}
	return created, nil
}

func (c *Container) seedTimers(now time.Time, view service.TicketView, sample seeddata.Ticket, policy domain.Policy, breached bool) []domain.Timer {
	cal := c.Calendar
	created := view.CreatedAt
	var firstStaff, lastStaff *time.Time
	for _, comment := range sample.Comments {
		if comment.Author == sample.Customer {
			continue
		}
		at := created.Add(sample.Age - comment.Age)
		if firstStaff == nil {
			firstStaff = &at
		}
		lastStaff = &at
	}

	response := domain.NewTimer(cal, view.ID, domain.KindResponse, policy.FirstResponseMinutes, created)
	switch {
	case firstStaff != nil:
		response.Stop(cal, *firstStaff)
	case domain.StopsResponse(view.Status):
		response.Stop(cal, created.Add(10*time.Minute))
	}

	resolution := domain.NewTimer(cal, view.ID, domain.KindResolution, policy.ResolutionMinutes, created)
	switch view.Status {
	case "resolved", "closed", "cancelled":
		end := created.Add(time.Hour)
		if lastStaff != nil {
			end = *lastStaff
		}
		resolution.Stop(cal, end)
	case "pending_customer":
		pause := created.Add(time.Hour)
		if lastStaff != nil {
			pause = *lastStaff
		}
		resolution.Pause(cal, pause)
	}

	timers := []domain.Timer{response, resolution}
	for i := range timers {
		t := &timers[i]
		t.TeamID = view.TeamID
		t.AssigneeID = view.AssigneeID
		t.Title = view.Title
		t.LastActor = seedActor
		t.CreatedAt = created
		if t.Active() {
			if _, breach := t.Check(now); breach && !breached {
				t.ConsumedMinutes = t.TargetMinutes / 2
				t.Since = now
				t.Schedule(cal)
			}
			t.Breached = breached && !now.Before(t.Due)
			t.Warned = t.Breached || !now.Before(t.WarnAt)
			continue
		}
		if t.Stopped {
			t.Breached = t.ConsumedMinutes > t.TargetMinutes
			t.Warned = t.Breached
		}
	}
	return timers
}
