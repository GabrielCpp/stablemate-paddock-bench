package app

import (
	"context"
	"time"

	"example.com/zeta/internal/apperr"
	"example.com/zeta/internal/seeddata"
	"example.com/zeta/ticket/domain"
)

const seedActor = "seed"

func (c *Container) Seed(ctx context.Context) (int, error) {
	if _, err := c.Store.Get(ctx, seeddata.TicketID(0)); err == nil {
		return 0, nil
	} else if !apperr.Is(err, apperr.KindNotFound) {
		return 0, err
	}
	now := time.Now().UTC()
	created := 0
	for i, s := range seeddata.Tickets() {
		id, err := c.Store.NextID(ctx)
		if err != nil {
			return created, err
		}
		if id != seeddata.TicketID(i) {
			return created, apperr.Conflict("ticket counter is at %s, expected %s", id, seeddata.TicketID(i))
		}
		createdAt := now.Add(-s.Age)
		ticket := domain.Ticket{
			ID:            id,
			Title:         s.Title,
			Description:   s.Description,
			Category:      domain.Category(s.Category),
			Priority:      domain.Priority(s.Priority),
			Status:        domain.Status(s.Status),
			CustomerID:    s.Customer,
			AssigneeID:    s.Assignee,
			TeamID:        s.Team,
			Tags:          s.Tags,
			WatcherIDs:    s.Watchers,
			AttachmentIDs: seeddata.AttachmentIDsFor(i + 1),
			LastActor:     seedActor,
			CreatedAt:     createdAt,
			UpdatedAt:     createdAt,
			Version:       1,
		}
		for _, tag := range s.Assets {
			ticket.AssetIDs = append(ticket.AssetIDs, seeddata.AssetID(tag))
		}
		for n, comment := range s.Comments {
			at := now.Add(-comment.Age)
			record := domain.NewComment(id, id+"-c"+string(rune('1'+n)), comment.Author, comment.Body, comment.Internal, at)
			record.LastActor = seedActor
			if err := c.Store.PutComment(ctx, record); err != nil {
				return created, err
			}
			if at.After(ticket.UpdatedAt) {
				ticket.UpdatedAt = at
			}
		}
		if ticket.Status != domain.StatusOpen {
			ticket.UpdatedAt = latest(ticket.UpdatedAt, createdAt.Add(s.Age/3))
			if err := c.seedHistory(ctx, ticket); err != nil {
				return created, err
			}
		}
		if ticket.Status == domain.StatusResolved {
			resolved := ticket.UpdatedAt
			ticket.ResolvedAt = &resolved
		}
		if err := c.Store.Put(ctx, ticket); err != nil {
			return created, err
		}
		created++
	}
	return created, nil
}

func (c *Container) seedHistory(ctx context.Context, ticket domain.Ticket) error {
	entries := []domain.History{
		domain.NewHistory(ticket.ID, 0, "status", string(domain.StatusOpen), string(ticket.Status), ticket.AssigneeID, ticket.UpdatedAt),
	}
	if ticket.AssigneeID != "" {
		entries = append(entries, domain.NewHistory(ticket.ID, 1, "assignee_id", "", ticket.AssigneeID, ticket.AssigneeID, ticket.UpdatedAt))
	}
	for _, entry := range entries {
		if err := c.Store.PutHistory(ctx, entry); err != nil {
			return err
		}
	}
	return nil
}

func latest(a, b time.Time) time.Time {
	if a.After(b) {
		return a
	}
	return b
}
