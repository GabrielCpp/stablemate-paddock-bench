package main

import (
	"context"
	"encoding/json"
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

// DynamoStore keeps events in one DynamoDB table keyed by partition and stored time plus id.
type DynamoStore struct {
	client *dynamodb.Client
	table  string
}

// NewDynamoStore returns a store over one table.
func NewDynamoStore(client *dynamodb.Client, table string) *DynamoStore {
	return &DynamoStore{client: client, table: table}
}

// Latest returns the newest events first in one Query of the constant partition.
func (s *DynamoStore) Latest(ctx context.Context, limit int) ([]Event, error) {
	out, err := s.client.Query(ctx, &dynamodb.QueryInput{
		TableName:                 aws.String(s.table),
		KeyConditionExpression:    aws.String("pk = :p"),
		ExpressionAttributeValues: map[string]types.AttributeValue{":p": text(eventsPartition)},
		ScanIndexForward:          aws.Bool(false),
		Limit:                     aws.Int32(int32(limit)),
	})
	if err != nil {
		return nil, err
	}
	events := make([]Event, 0, len(out.Items))
	for _, item := range out.Items {
		events = append(events, Event{
			ID:       str(item, "id"),
			Type:     str(item, "type"),
			Source:   str(item, "source"),
			StoredAt: str(item, "storedAt"),
			Detail:   json.RawMessage(str(item, "detail")),
		})
	}
	return events, nil
}

func str(item map[string]types.AttributeValue, name string) string {
	if v, ok := item[name].(*types.AttributeValueMemberS); ok {
		return v.Value
	}
	return ""
}

func text(v string) types.AttributeValue { return &types.AttributeValueMemberS{Value: v} }

// Put writes the event and an id marker in one transaction, and returns ErrDuplicate when the marker exists.
func (d *DynamoStore) Put(ctx context.Context, e Event, storedAt time.Time) error {
	at := storedAt.UTC().Format(storedAtLayout)
	_, err := d.client.TransactWriteItems(ctx, &dynamodb.TransactWriteItemsInput{
		TransactItems: []types.TransactWriteItem{
			{Put: &types.Put{
				TableName:           aws.String(d.table),
				Item:                map[string]types.AttributeValue{"pk": text("id#" + e.ID), "sk": text("id")},
				ConditionExpression: aws.String("attribute_not_exists(pk)"),
			}},
			{Put: &types.Put{
				TableName: aws.String(d.table),
				Item: map[string]types.AttributeValue{
					"pk":       text(eventsPartition),
					"sk":       text(at + "#" + e.ID),
					"id":       text(e.ID),
					"type":     text(e.Type),
					"source":   text(e.Source),
					"storedAt": text(at),
					"detail":   text(string(e.Detail)),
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
