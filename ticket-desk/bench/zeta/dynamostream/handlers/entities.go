package handlers

import (
	"context"
	"fmt"
	"log/slog"
	"strings"

	"example.com/zeta/dynamostream/diff"
	"example.com/zeta/dynamostream/stream"
	"example.com/zeta/internal/bus"
	dynamo "example.com/zeta/internal/store"
)

const seedActor = "seed"

type publisher struct {
	bus    bus.Publisher
	logger *slog.Logger
}

func (p publisher) publish(ctx context.Context, detailType, subject string, detail any) error {
	if _, err := p.bus.Publish(ctx, bus.SourceDynamoStream, detailType, detail); err != nil {
		return fmt.Errorf("publish %s for %s: %w", detailType, subject, err)
	}
	p.logger.InfoContext(ctx, "event published", "detail_type", detailType, "subject", subject)
	return nil
}

func skippable(record stream.Record) bool {
	return record.New == nil || diff.Text(record.New, dynamo.AttrLastActor) == seedActor
}

type MetaLoader interface {
	Meta(ctx context.Context, ticketID string) (map[string]any, error)
}

type TableLoader struct {
	Table dynamo.Table
}

func (l TableLoader) Meta(ctx context.Context, ticketID string) (map[string]any, error) {
	image := map[string]any{}
	found, err := l.Table.Get(ctx, "TICKET#"+ticketID, dynamo.MetaSK, &image)
	if err != nil {
		return nil, err
	}
	if !found {
		return nil, fmt.Errorf("ticket %s has no row", ticketID)
	}
	return image, nil
}

type Tickets struct {
	publisher
	loader MetaLoader
}

func NewTickets(p bus.Publisher, loader MetaLoader, logger *slog.Logger) *Tickets {
	return &Tickets{publisher: publisher{bus: p, logger: logger}, loader: loader}
}

func (h *Tickets) Handle(ctx context.Context, record stream.Record) error {
	if skippable(record) {
		return nil
	}
	sk := diff.Text(record.New, dynamo.AttrSK)
	switch {
	case sk == dynamo.MetaSK:
		return h.meta(ctx, record)
	case strings.HasPrefix(sk, "COMMENT#") && record.Old == nil:
		return h.comment(ctx, record)
	}
	return nil
}

func (h *Tickets) meta(ctx context.Context, record stream.Record) error {
	ticketID := diff.Text(record.New, "id")
	event := bus.TicketChanged{
		TicketID:   ticketID,
		Actor:      diff.Actor(record.Old, record.New),
		Snapshot:   diff.Snapshot(record.New),
		OccurredAt: record.OccurredAt,
	}
	if record.Old == nil {
		event.Kind = "created"
	} else {
		event.Kind = "updated"
		event.Changes = diff.Changes(record.Old, record.New)
		if len(event.Changes) == 0 {
			return nil
		}
	}
	return h.publish(ctx, bus.DetailTicketChanged, ticketID, event)
}

func (h *Tickets) comment(ctx context.Context, record stream.Record) error {
	ticketID := diff.Text(record.New, "ticket_id")
	meta, err := h.loader.Meta(ctx, ticketID)
	if err != nil {
		return err
	}
	internal, _ := record.New["internal"].(bool)
	commentID := diff.Text(record.New, "id")
	event := bus.TicketChanged{
		TicketID:  ticketID,
		Actor:     diff.Actor(nil, record.New),
		Kind:      "comment",
		CommentID: commentID,
		Comment: &bus.Comment{
			ID:       commentID,
			Author:   diff.Text(record.New, "author_id"),
			Internal: internal,
			Body:     diff.Text(record.New, "body"),
			Mentions: bus.Snapshot(record.New).Strings("mentions"),
		},
		Snapshot:   diff.Snapshot(meta),
		OccurredAt: record.OccurredAt,
	}
	return h.publish(ctx, bus.DetailTicketChanged, ticketID, event)
}

type Users struct {
	publisher
}

func NewUsers(p bus.Publisher, logger *slog.Logger) *Users {
	return &Users{publisher: publisher{bus: p, logger: logger}}
}

func (h *Users) Handle(ctx context.Context, record stream.Record) error {
	if skippable(record) || diff.Text(record.New, dynamo.AttrSK) != dynamo.MetaSK {
		return nil
	}
	list := diff.Changes(record.Old, record.New)
	if len(list) == 0 {
		return nil
	}
	sub := diff.Text(record.New, "sub")
	return h.publish(ctx, bus.DetailUserChanged, sub, bus.UserChanged{
		Sub:        sub,
		Actor:      diff.Actor(record.Old, record.New),
		Changes:    list,
		Snapshot:   diff.Snapshot(record.New),
		OccurredAt: record.OccurredAt,
	})
}

type Assets struct {
	publisher
}

func NewAssets(p bus.Publisher, logger *slog.Logger) *Assets {
	return &Assets{publisher: publisher{bus: p, logger: logger}}
}

func (h *Assets) Handle(ctx context.Context, record stream.Record) error {
	if skippable(record) || diff.Text(record.New, dynamo.AttrSK) != dynamo.MetaSK {
		return nil
	}
	list := diff.Changes(record.Old, record.New)
	if len(list) == 0 && record.Old != nil {
		return nil
	}
	id := diff.Text(record.New, "id")
	return h.publish(ctx, bus.DetailAssetChanged, id, bus.AssetChanged{
		AssetID:    id,
		Actor:      diff.Actor(record.Old, record.New),
		Changes:    list,
		Snapshot:   diff.Snapshot(record.New),
		OccurredAt: record.OccurredAt,
	})
}
