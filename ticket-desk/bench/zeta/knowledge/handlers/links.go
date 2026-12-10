package handlers

import (
	"context"
	"log/slog"
	"strings"

	"github.com/aws/aws-sdk-go-v2/service/sqs"

	"example.com/zeta/internal/bus"
	"example.com/zeta/internal/changes"
	"example.com/zeta/internal/clock"
	"example.com/zeta/internal/queue"
	"example.com/zeta/knowledge/store"
)

type Links struct {
	repo     *store.Store
	sqs      *sqs.Client
	queueURL string
	clock    clock.Clock
	logger   *slog.Logger
}

func NewLinks(repo *store.Store, client *sqs.Client, queueURL string, clk clock.Clock, logger *slog.Logger) *Links {
	return &Links{repo: repo, sqs: client, queueURL: queueURL, clock: clk, logger: logger}
}

func split(text string) []string {
	if text == "" {
		return nil
	}
	return strings.Split(text, ",")
}

func (h *Links) Handle(ctx context.Context, ev bus.Envelope) error {
	if ev.DetailType != bus.DetailTicketChanged {
		return nil
	}
	var changed bus.TicketChanged
	if err := ev.Decode(&changed); err != nil {
		return err
	}
	change, ok := changes.Lookup(changed.Changes, "article_ids")
	if !ok && changed.Kind != "created" {
		return nil
	}
	now := h.clock.Now()
	for _, articleID := range changed.Snapshot.Strings("article_ids") {
		if _, err := h.repo.Link(ctx, articleID, changed.TicketID, now); err != nil {
			return err
		}
	}
	if !ok {
		return nil
	}
	current := map[string]bool{}
	for _, id := range changed.Snapshot.Strings("article_ids") {
		current[id] = true
	}
	for _, id := range split(change.From) {
		if current[id] {
			continue
		}
		if _, err := h.repo.Unlink(ctx, id, changed.TicketID); err != nil {
			return err
		}
	}
	return nil
}

func (h *Links) Run(ctx context.Context) error {
	return queue.NewConsumer(h.sqs, h.queueURL, h.Handle, h.logger).Run(ctx)
}
