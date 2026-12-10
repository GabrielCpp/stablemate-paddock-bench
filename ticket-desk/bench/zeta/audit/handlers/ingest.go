package handlers

import (
	"context"
	"log/slog"

	"github.com/aws/aws-sdk-go-v2/service/sqs"

	"example.com/zeta/audit/service"
	"example.com/zeta/internal/bus"
	"example.com/zeta/internal/queue"
)

type Ingest struct {
	service  *service.Service
	sqs      *sqs.Client
	queueURL string
	logger   *slog.Logger
}

func NewIngest(svc *service.Service, client *sqs.Client, queueURL string, logger *slog.Logger) *Ingest {
	return &Ingest{service: svc, sqs: client, queueURL: queueURL, logger: logger}
}

func (h *Ingest) Handle(ctx context.Context, ev bus.Envelope) error {
	return h.service.Ingest(ctx, ev)
}

func (h *Ingest) Run(ctx context.Context) error {
	return queue.NewConsumer(h.sqs, h.queueURL, h.Handle, h.logger).Run(ctx)
}
