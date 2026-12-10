package store

import (
	"context"
	"fmt"
	"strconv"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/feature/dynamodb/attributevalue"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb/types"

	"example.com/zeta/internal/apperr"
)

const (
	AttrPK = "pk"
	AttrSK = "sk"
	MetaSK = "META"
)

type Table struct {
	DB   *dynamodb.Client
	Name string
}

func NewTable(db *dynamodb.Client, name string) Table {
	return Table{DB: db, Name: name}
}

func Key(pk, sk string) map[string]types.AttributeValue {
	return map[string]types.AttributeValue{
		AttrPK: &types.AttributeValueMemberS{Value: pk},
		AttrSK: &types.AttributeValueMemberS{Value: sk},
	}
}

func S(value string) types.AttributeValue {
	return &types.AttributeValueMemberS{Value: value}
}

func N(value int64) types.AttributeValue {
	return &types.AttributeValueMemberN{Value: strconv.FormatInt(value, 10)}
}

func B(value bool) types.AttributeValue {
	return &types.AttributeValueMemberBOOL{Value: value}
}

func (t Table) Get(ctx context.Context, pk, sk string, out any) (bool, error) {
	res, err := t.DB.GetItem(ctx, &dynamodb.GetItemInput{
		TableName:      aws.String(t.Name),
		Key:            Key(pk, sk),
		ConsistentRead: aws.Bool(true),
	})
	if err != nil {
		return false, err
	}
	if len(res.Item) == 0 {
		return false, nil
	}
	return true, attributevalue.UnmarshalMap(res.Item, out)
}

func (t Table) Put(ctx context.Context, item any) error {
	av, err := attributevalue.MarshalMap(item)
	if err != nil {
		return err
	}
	_, err = t.DB.PutItem(ctx, &dynamodb.PutItemInput{TableName: aws.String(t.Name), Item: av})
	return err
}

func (t Table) PutNew(ctx context.Context, item any) error {
	av, err := attributevalue.MarshalMap(item)
	if err != nil {
		return err
	}
	_, err = t.DB.PutItem(ctx, &dynamodb.PutItemInput{
		TableName:           aws.String(t.Name),
		Item:                av,
		ConditionExpression: aws.String("attribute_not_exists(pk)"),
	})
	if IsConditionFailed(err) {
		return apperr.Conflict("already exists")
	}
	return err
}

func (t Table) Delete(ctx context.Context, pk, sk string) error {
	_, err := t.DB.DeleteItem(ctx, &dynamodb.DeleteItemInput{TableName: aws.String(t.Name), Key: Key(pk, sk)})
	return err
}

type Update struct {
	Expression string
	Condition  string
	Names      map[string]string
	Values     map[string]types.AttributeValue
}

func (t Table) Update(ctx context.Context, pk, sk string, u Update) (map[string]types.AttributeValue, error) {
	input := &dynamodb.UpdateItemInput{
		TableName:                 aws.String(t.Name),
		Key:                       Key(pk, sk),
		UpdateExpression:          aws.String(u.Expression),
		ExpressionAttributeNames:  u.Names,
		ExpressionAttributeValues: u.Values,
		ReturnValues:              types.ReturnValueAllNew,
	}
	if u.Condition != "" {
		input.ConditionExpression = aws.String(u.Condition)
	}
	res, err := t.DB.UpdateItem(ctx, input)
	if IsConditionFailed(err) {
		return nil, apperr.Conflict("condition failed")
	}
	if err != nil {
		return nil, err
	}
	return res.Attributes, nil
}

func (t Table) NextSequence(ctx context.Context, name string) (int64, error) {
	attrs, err := t.Update(ctx, "COUNTER#"+name, MetaSK, Update{
		Expression: "ADD n :one",
		Values:     map[string]types.AttributeValue{":one": N(1)},
	})
	if err != nil {
		return 0, err
	}
	var out struct {
		N int64 `dynamodbav:"n"`
	}
	if err := attributevalue.UnmarshalMap(attrs, &out); err != nil {
		return 0, err
	}
	return out.N, nil
}

type Query struct {
	Index    string
	PK       string
	SKPrefix string
	SKFrom   string
	SKTo     string
	Reverse  bool
	Limit    int32
}

func (q Query) attrs() (string, string) {
	if q.Index == "" {
		return AttrPK, AttrSK
	}
	return q.Index + "_pk", q.Index + "_sk"
}

func (q Query) input(table string) *dynamodb.QueryInput {
	pkAttr, skAttr := q.attrs()
	names := map[string]string{"#pk": pkAttr}
	values := map[string]types.AttributeValue{":pk": S(q.PK)}
	cond := "#pk = :pk"
	switch {
	case q.SKPrefix != "":
		names["#sk"] = skAttr
		values[":sk"] = S(q.SKPrefix)
		cond += " AND begins_with(#sk, :sk)"
	case q.SKFrom != "" && q.SKTo != "":
		names["#sk"] = skAttr
		values[":from"] = S(q.SKFrom)
		values[":to"] = S(q.SKTo)
		cond += " AND #sk BETWEEN :from AND :to"
	}
	input := &dynamodb.QueryInput{
		TableName:                 aws.String(table),
		KeyConditionExpression:    aws.String(cond),
		ExpressionAttributeNames:  names,
		ExpressionAttributeValues: values,
		ScanIndexForward:          aws.Bool(!q.Reverse),
	}
	if q.Index != "" {
		input.IndexName = aws.String(q.Index)
	}
	return input
}

func (t Table) Query(ctx context.Context, q Query, out any) error {
	input := q.input(t.Name)
	var items []map[string]types.AttributeValue
	for {
		res, err := t.DB.Query(ctx, input)
		if err != nil {
			return err
		}
		items = append(items, res.Items...)
		if res.LastEvaluatedKey == nil || (q.Limit > 0 && int32(len(items)) >= q.Limit) {
			break
		}
		input.ExclusiveStartKey = res.LastEvaluatedKey
	}
	if q.Limit > 0 && int32(len(items)) > q.Limit {
		items = items[:q.Limit]
	}
	return attributevalue.UnmarshalListOfMaps(items, out)
}

func (t Table) QueryPage(ctx context.Context, q Query, size int32, token string, out any) (string, error) {
	start, err := DecodePageToken(token)
	if err != nil {
		return "", err
	}
	input := q.input(t.Name)
	input.Limit = aws.Int32(ClampPageSize(size))
	input.ExclusiveStartKey = start
	res, err := t.DB.Query(ctx, input)
	if err != nil {
		return "", err
	}
	if err := attributevalue.UnmarshalListOfMaps(res.Items, out); err != nil {
		return "", err
	}
	return EncodePageToken(res.LastEvaluatedKey), nil
}

func (t Table) Count(ctx context.Context, q Query) (int, error) {
	input := q.input(t.Name)
	input.Select = types.SelectCount
	total := 0
	for {
		res, err := t.DB.Query(ctx, input)
		if err != nil {
			return 0, err
		}
		total += int(res.Count)
		if res.LastEvaluatedKey == nil {
			return total, nil
		}
		input.ExclusiveStartKey = res.LastEvaluatedKey
	}
}

func (t Table) ScanMeta(ctx context.Context, out any) error {
	return t.Scan(ctx, "sk = :sk", map[string]types.AttributeValue{":sk": S(MetaSK)}, out)
}

func (t Table) Scan(ctx context.Context, filter string, values map[string]types.AttributeValue, out any) error {
	input := &dynamodb.ScanInput{TableName: aws.String(t.Name), ConsistentRead: aws.Bool(true)}
	if filter != "" {
		input.FilterExpression = aws.String(filter)
		input.ExpressionAttributeValues = values
	}
	var items []map[string]types.AttributeValue
	for {
		res, err := t.DB.Scan(ctx, input)
		if err != nil {
			return err
		}
		items = append(items, res.Items...)
		if res.LastEvaluatedKey == nil {
			break
		}
		input.ExclusiveStartKey = res.LastEvaluatedKey
	}
	return attributevalue.UnmarshalListOfMaps(items, out)
}

func (t Table) PutOp(item any, condition string, values map[string]types.AttributeValue) (types.TransactWriteItem, error) {
	av, err := attributevalue.MarshalMap(item)
	if err != nil {
		return types.TransactWriteItem{}, err
	}
	put := &types.Put{TableName: aws.String(t.Name), Item: av}
	if condition != "" {
		put.ConditionExpression = aws.String(condition)
		put.ExpressionAttributeValues = values
	}
	return types.TransactWriteItem{Put: put}, nil
}

func (t Table) Transact(ctx context.Context, ops ...types.TransactWriteItem) error {
	_, err := t.DB.TransactWriteItems(ctx, &dynamodb.TransactWriteItemsInput{TransactItems: ops})
	if IsTransactionConditionFailed(err) {
		return apperr.Conflict("the record changed, retry")
	}
	if err != nil {
		return fmt.Errorf("transaction on %s: %w", t.Name, err)
	}
	return nil
}

type Index struct {
	Name  string
	Range bool
}

type Spec struct {
	Name    string
	Stream  bool
	Indexes []Index
}

func (s Spec) Input() *dynamodb.CreateTableInput {
	defs := []types.AttributeDefinition{StringAttr(AttrPK), StringAttr(AttrSK)}
	var gsis []types.GlobalSecondaryIndex
	for _, idx := range s.Indexes {
		rangeKey := ""
		defs = append(defs, StringAttr(idx.Name+"_pk"))
		if idx.Range {
			rangeKey = idx.Name + "_sk"
			defs = append(defs, StringAttr(rangeKey))
		}
		gsis = append(gsis, GlobalIndex(idx.Name, idx.Name+"_pk", rangeKey))
	}
	input := &dynamodb.CreateTableInput{
		TableName:            aws.String(s.Name),
		BillingMode:          types.BillingModePayPerRequest,
		AttributeDefinitions: defs,
		KeySchema: []types.KeySchemaElement{
			KeyElement(AttrPK, types.KeyTypeHash),
			KeyElement(AttrSK, types.KeyTypeRange),
		},
		GlobalSecondaryIndexes: gsis,
	}
	if s.Stream {
		input.StreamSpecification = &types.StreamSpecification{
			StreamEnabled:  aws.Bool(true),
			StreamViewType: types.StreamViewTypeNewAndOldImages,
		}
	}
	return input
}
