package handlers

import (
	"context"
	"log/slog"
	"time"

	"example.com/zeta/internal/auth"
	"example.com/zeta/reporting/service"
)

const serviceName = "reporting"

type Scheduler struct {
	service  *service.Service
	token    string
	interval time.Duration
	logger   *slog.Logger
}

func NewScheduler(svc *service.Service, token string, interval time.Duration, logger *slog.Logger) *Scheduler {
	return &Scheduler{service: svc, token: token, interval: interval, logger: logger}
}

func (h *Scheduler) Run(ctx context.Context) error {
	ticker := time.NewTicker(h.interval)
	defer ticker.Stop()
	for {
		ran, err := h.service.RunDue(auth.AsService(ctx, h.token, serviceName), "svc:"+serviceName)
		switch {
		case ctx.Err() != nil:
			return nil
		case err != nil:
			h.logger.ErrorContext(ctx, "report schedule failed", "error", err)
		case ran > 0:
			h.logger.InfoContext(ctx, "scheduled reports run", "count", ran)
		}
		select {
		case <-ctx.Done():
			return nil
		case <-ticker.C:
		}
	}
}
