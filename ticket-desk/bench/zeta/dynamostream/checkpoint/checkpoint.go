package checkpoint

import (
	"context"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/feature/dynamodb/attributevalue"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb/types"

	dynamo "example.com/zeta/internal/store"
)

type Checkpoint struct {
	Sequence string
	Done     bool
}

type item struct {
	PK       string `dynamodbav:"PK"`
	Type     string `dynamodbav:"type"`
	Sequence string `dynamodbav:"sequence"`
	Done     bool   `dynamodbav:"done"`
}

type Store struct {
	client *dynamodb.Client
	table  string
	scope  string
}

func New(client *dynamodb.Client, table, scope string) *Store {
	return &Store{client: client, table: table, scope: scope}
}

func TableInput(name string) *dynamodb.CreateTableInput {
	return &dynamodb.CreateTableInput{
		TableName:            aws.String(name),
		BillingMode:          types.BillingModePayPerRequest,
		AttributeDefinitions: []types.AttributeDefinition{dynamo.StringAttr("PK")},
		KeySchema:            []types.KeySchemaElement{dynamo.KeyElement("PK", types.KeyTypeHash)},
	}
}

func (s *Store) key(shardID string) map[string]types.AttributeValue {
	return map[string]types.AttributeValue{"PK": &types.AttributeValueMemberS{Value: s.pk(shardID)}}
}

func (s *Store) Load(ctx context.Context, shardID string) (Checkpoint, error) {
	out, err := s.client.GetItem(ctx, &dynamodb.GetItemInput{
		TableName:      aws.String(s.table),
		Key:            s.key(shardID),
		ConsistentRead: aws.Bool(true),
	})
	if err != nil || len(out.Item) == 0 {
		return Checkpoint{}, err
	}
	var it item
	if err := attributevalue.UnmarshalMap(out.Item, &it); err != nil {
		return Checkpoint{}, err
	}
	return Checkpoint{Sequence: it.Sequence, Done: it.Done}, nil
}

func (s *Store) Save(ctx context.Context, shardID string, cp Checkpoint) error {
	av, err := attributevalue.MarshalMap(item{
		PK:       s.pk(shardID),
		Type:     "checkpoint",
		Sequence: cp.Sequence,
		Done:     cp.Done,
	})
	if err != nil {
		return err
	}
	_, err = s.client.PutItem(ctx, &dynamodb.PutItemInput{TableName: aws.String(s.table), Item: av})
	return err
}

func (s *Store) pk(shardID string) string {
	return "SHARD#" + s.scope + "#" + shardID
}
