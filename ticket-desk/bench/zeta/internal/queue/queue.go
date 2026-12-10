package queue

import (
	"context"
	"encoding/json"
	"fmt"
	"io"
	"log/slog"
	"time"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/sqs"

	"example.com/zeta/internal/bus"
)

const retryDelay = 2 * time.Second

type Handler func(ctx context.Context, event bus.Envelope) error

type Consumer struct {
	client *sqs.Client
	url    string
	handle Handler
	logger *slog.Logger
}

func NewConsumer(client *sqs.Client, url string, handle Handler, logger *slog.Logger) *Consumer {
	return &Consumer{client: client, url: url, handle: handle, logger: logger}
}

func (c *Consumer) Run(ctx context.Context) error {
	for ctx.Err() == nil {
		out, err := c.client.ReceiveMessage(ctx, &sqs.ReceiveMessageInput{
			QueueUrl:            aws.String(c.url),
			MaxNumberOfMessages: 10,
			WaitTimeSeconds:     10,
		})
		if err != nil {
			if ctx.Err() != nil {
				return nil
			}
			c.logger.ErrorContext(ctx, "receive failed", "error", err)
			sleep(ctx, retryDelay)
			continue
		}
		for _, message := range out.Messages {
			var envelope bus.Envelope
			if err := json.Unmarshal([]byte(aws.ToString(message.Body)), &envelope); err != nil {
				c.logger.ErrorContext(ctx, "undecodable message left for the dead-letter queue", "message_id", aws.ToString(message.MessageId), "error", err)
				continue
			}
			if err := c.handle(ctx, envelope); err != nil {
				c.logger.ErrorContext(ctx, "event failed, will be redelivered", "event_id", envelope.ID, "detail_type", envelope.DetailType, "error", err)
				continue
			}
			if _, err := c.client.DeleteMessage(ctx, &sqs.DeleteMessageInput{QueueUrl: aws.String(c.url), ReceiptHandle: message.ReceiptHandle}); err != nil {
				c.logger.ErrorContext(ctx, "delete failed", "event_id", envelope.ID, "error", err)
				continue
			}
			c.logger.InfoContext(ctx, "event handled", "event_id", envelope.ID, "detail_type", envelope.DetailType)
		}
	}
	return nil
}

func Tail(ctx context.Context, client *sqs.Client, url string, out io.Writer, follow bool) error {
	for ctx.Err() == nil {
		res, err := client.ReceiveMessage(ctx, &sqs.ReceiveMessageInput{
			QueueUrl:            aws.String(url),
			MaxNumberOfMessages: 10,
			WaitTimeSeconds:     2,
		})
		if err != nil {
			if ctx.Err() != nil {
				return nil
			}
			return err
		}
		if len(res.Messages) == 0 && !follow {
			return nil
		}
		for _, message := range res.Messages {
			if _, err := fmt.Fprintln(out, aws.ToString(message.Body)); err != nil {
				return err
			}
			if _, err := client.DeleteMessage(ctx, &sqs.DeleteMessageInput{QueueUrl: aws.String(url), ReceiptHandle: message.ReceiptHandle}); err != nil {
				return err
			}
		}
	}
	return nil
}

func Drain(ctx context.Context, client *sqs.Client, url string, wait time.Duration) ([]bus.Envelope, error) {
	var events []bus.Envelope
	deadline := time.Now().Add(wait)
	for time.Now().Before(deadline) {
		res, err := client.ReceiveMessage(ctx, &sqs.ReceiveMessageInput{
			QueueUrl:            aws.String(url),
			MaxNumberOfMessages: 10,
			WaitTimeSeconds:     1,
		})
		if err != nil {
			return events, err
		}
		if len(res.Messages) == 0 {
			return events, nil
		}
		for _, message := range res.Messages {
			var envelope bus.Envelope
			if err := json.Unmarshal([]byte(aws.ToString(message.Body)), &envelope); err == nil {
				events = append(events, envelope)
			}
			if _, err := client.DeleteMessage(ctx, &sqs.DeleteMessageInput{QueueUrl: aws.String(url), ReceiptHandle: message.ReceiptHandle}); err != nil {
				return events, err
			}
		}
	}
	return events, nil
}

func sleep(ctx context.Context, d time.Duration) {
	select {
	case <-ctx.Done():
	case <-time.After(d):
	}
}
