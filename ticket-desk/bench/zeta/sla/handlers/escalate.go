package handlers

import (
	"context"
	"log/slog"

	"github.com/aws/aws-sdk-go-v2/service/sqs"

	"example.com/zeta/internal/auth"
	"example.com/zeta/internal/bus"
	"example.com/zeta/internal/queue"
	"example.com/zeta/sla/service"
)

type Escalate struct {
	sla      *service.Service
	sqs      *sqs.Client
	queueURL string
	token    string
	logger   *slog.Logger
}

func NewEscalate(sla *service.Service, client *sqs.Client, queueURL, token string, logger *slog.Logger) *Escalate {
	return &Escalate{sla: sla, sqs: client, queueURL: queueURL, token: token, logger: logger}
}

func (h *Escalate) Handle(ctx context.Context, ev bus.Envelope) error {
	if ev.DetailType != bus.DetailSlaBreached {
		return nil
	}
	var breached bus.SlaEvent
	if err := ev.Decode(&breached); err != nil {
		return err
	}
	return h.sla.Escalate(auth.AsService(ctx, h.token, serviceName), breached)
}

func (h *Escalate) Run(ctx context.Context) error {
	return queue.NewConsumer(h.sqs, h.queueURL, h.Handle, h.logger).Run(ctx)
}
