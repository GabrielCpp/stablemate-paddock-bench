package handlers

import (
	"context"
	"log/slog"
	"time"

	"github.com/aws/aws-sdk-go-v2/service/sqs"
	"golang.org/x/sync/errgroup"

	"example.com/zeta/internal/auth"
	"example.com/zeta/internal/bus"
	"example.com/zeta/internal/queue"
	"example.com/zeta/sla/service"
)

const serviceName = "sla"

type Clock struct {
	sla      *service.Service
	sqs      *sqs.Client
	queueURL string
	token    string
	interval time.Duration
	logger   *slog.Logger
}

func NewClock(sla *service.Service, client *sqs.Client, queueURL, token string, interval time.Duration, logger *slog.Logger) *Clock {
	return &Clock{sla: sla, sqs: client, queueURL: queueURL, token: token, interval: interval, logger: logger}
}

func (h *Clock) Handle(ctx context.Context, ev bus.Envelope) error {
	if ev.DetailType != bus.DetailTicketChanged {
		return nil
	}
	var changed bus.TicketChanged
	if err := ev.Decode(&changed); err != nil {
		return err
	}
	return h.sla.Apply(auth.AsService(ctx, h.token, serviceName), changed)
}

func (h *Clock) Run(ctx context.Context) error {
	group, ctx := errgroup.WithContext(ctx)
	group.Go(func() error {
		return queue.NewConsumer(h.sqs, h.queueURL, h.Handle, h.logger).Run(ctx)
	})
	group.Go(func() error {
		return h.tick(ctx)
	})
	return group.Wait()
}

func (h *Clock) tick(ctx context.Context) error {
	ticker := time.NewTicker(h.interval)
	defer ticker.Stop()
	for {
		emitted, err := h.sla.Tick(auth.AsService(ctx, h.token, serviceName))
		switch {
		case ctx.Err() != nil:
			return nil
		case err != nil:
			h.logger.ErrorContext(ctx, "sla scan failed", "error", err)
		case emitted > 0:
			h.logger.InfoContext(ctx, "sla scan", "events", emitted)
		}
		select {
		case <-ctx.Done():
			return nil
		case <-ticker.C:
		}
	}
}
