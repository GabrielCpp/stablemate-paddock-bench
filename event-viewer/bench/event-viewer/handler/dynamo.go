package main

import (
	"context"
	"errors"
	"time"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb/types"
)

const (
	eventsPartition = "events"
	storedAtLayout  = "2006-01-02T15:04:05.000000000Z"
)

// DynamoStore stores events in one table keyed by partition and stored time plus id.
type DynamoStore struct {
	client *dynamodb.Client
	table  string
}

// NewDynamoStore returns a store over one table.
func NewDynamoStore(client *dynamodb.Client, table string) *DynamoStore {
	return &DynamoStore{client: client, table: table}
}

func s(v string) types.AttributeValue { return &types.AttributeValueMemberS{Value: v} }

// Put writes the event and an id marker in one transaction, and returns ErrDuplicate when the marker exists.
func (d *DynamoStore) Put(ctx context.Context, e Event, storedAt time.Time) error {
	at := storedAt.UTC().Format(storedAtLayout)
	_, err := d.client.TransactWriteItems(ctx, &dynamodb.TransactWriteItemsInput{
		TransactItems: []types.TransactWriteItem{
			{Put: &types.Put{
				TableName:           aws.String(d.table),
				Item:                map[string]types.AttributeValue{"pk": s("id#" + e.ID), "sk": s("id")},
				ConditionExpression: aws.String("attribute_not_exists(pk)"),
			}},
			{Put: &types.Put{
				TableName: aws.String(d.table),
				Item: map[string]types.AttributeValue{
					"pk":       s(eventsPartition),
					"sk":       s(at + "#" + e.ID),
					"id":       s(e.ID),
					"type":     s(e.Type),
					"source":   s(e.Source),
					"storedAt": s(at),
					"detail":   s(e.Detail),
				},
			}},
		},
	})
	var canceled *types.TransactionCanceledException
	if errors.As(err, &canceled) {
		for _, r := range canceled.CancellationReasons {
			if aws.ToString(r.Code) == "ConditionalCheckFailed" {
				return ErrDuplicate
			}
		}
	}
	return err
}
