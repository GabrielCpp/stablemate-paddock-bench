package handlers

import (
	"context"
	"log/slog"

	"github.com/aws/aws-sdk-go-v2/service/sqs"

	"example.com/zeta/attachment/service"
	"example.com/zeta/internal/bus"
	"example.com/zeta/internal/queue"
)

const actor = "svc:attachment"

type Scan struct {
	service  *service.Service
	sqs      *sqs.Client
	queueURL string
	logger   *slog.Logger
}

func NewScan(svc *service.Service, client *sqs.Client, queueURL string, logger *slog.Logger) *Scan {
	return &Scan{service: svc, sqs: client, queueURL: queueURL, logger: logger}
}

func (h *Scan) Handle(ctx context.Context, ev bus.Envelope) error {
	if ev.DetailType != bus.DetailObjectCreated {
		return nil
	}
	var created bus.S3ObjectCreated
	if err := ev.Decode(&created); err != nil {
		return err
	}
	return h.service.Scan(ctx, actor, created)
}

func (h *Scan) Run(ctx context.Context) error {
	return queue.NewConsumer(h.sqs, h.queueURL, h.Handle, h.logger).Run(ctx)
}
