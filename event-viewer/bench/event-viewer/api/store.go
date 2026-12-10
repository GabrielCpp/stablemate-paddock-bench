package main

import (
	"context"
	"encoding/json"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb/types"
)

const eventsPartition = "events"

// DynamoStore reads events from the DynamoDB table the handler fills.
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
		ExpressionAttributeValues: map[string]types.AttributeValue{":p": &types.AttributeValueMemberS{Value: eventsPartition}},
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
