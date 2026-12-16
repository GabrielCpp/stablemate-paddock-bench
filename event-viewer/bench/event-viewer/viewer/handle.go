package main

import (
	"context"
	"fmt"
	"log"
	"time"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/config"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/sqs"
	"github.com/spf13/cobra"
)

func handleCommand() *cobra.Command {
	return &cobra.Command{
		Use:   "handle",
		Short: "Start the queue handler that stores bus events",
		Args:  cobra.NoArgs,
		RunE:  func(cmd *cobra.Command, _ []string) error { return handle(cmd.Context()) },
	}
}

func handle(ctx context.Context) error {
	table, err := requireEnv("EVENTS_TABLE")
	if err != nil {
		return err
	}
	queueURL, err := requireEnv("EVENTS_QUEUE_URL")
	if err != nil {
		return err
	}
	awsCfg, err := config.LoadDefaultConfig(ctx)
	if err != nil {
		return fmt.Errorf("aws config: %w", err)
	}
	store := NewDynamoStore(dynamodb.NewFromConfig(awsCfg), table)
	queue := sqs.NewFromConfig(awsCfg)
	log.Printf("polling %s", queueURL)
	for ctx.Err() == nil {
		out, err := queue.ReceiveMessage(ctx, &sqs.ReceiveMessageInput{
			QueueUrl:            aws.String(queueURL),
			MaxNumberOfMessages: 10,
			WaitTimeSeconds:     5,
		})
		if err != nil {
			if ctx.Err() == nil {
				log.Printf("receive: %v", err)
				time.Sleep(time.Second)
			}
			continue
		}
		for _, m := range out.Messages {
			if !Process(ctx, store, aws.ToString(m.Body), time.Now()) {
				continue
			}
			if _, err := queue.DeleteMessage(ctx, &sqs.DeleteMessageInput{QueueUrl: aws.String(queueURL), ReceiptHandle: m.ReceiptHandle}); err != nil {
				log.Printf("delete: %v", err)
			}
		}
	}
	return nil
}
