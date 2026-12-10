package handlers

import (
	"context"
	"log/slog"
	"time"

	"example.com/zeta/ticket/service"
)

type AutoClose struct {
	tickets  *service.Service
	window   time.Duration
	interval time.Duration
	logger   *slog.Logger
}

func NewAutoClose(tickets *service.Service, window, interval time.Duration, logger *slog.Logger) *AutoClose {
	return &AutoClose{tickets: tickets, window: window, interval: interval, logger: logger}
}

func (h *AutoClose) Run(ctx context.Context) error {
	ticker := time.NewTicker(h.interval)
	defer ticker.Stop()
	for {
		closed, err := h.tickets.AutoClose(ctx, h.window)
		switch {
		case ctx.Err() != nil:
			return nil
		case err != nil:
			h.logger.ErrorContext(ctx, "autoclose pass failed", "error", err)
		case closed > 0:
			h.logger.InfoContext(ctx, "autoclose pass", "closed", closed)
		}
		select {
		case <-ctx.Done():
			return nil
		case <-ticker.C:
		}
	}
}
