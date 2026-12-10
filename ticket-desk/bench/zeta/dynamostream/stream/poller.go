package stream

import (
	"context"
	"errors"
	"fmt"
	"log/slog"
	"time"

	"github.com/aws/aws-sdk-go-v2/aws"
	streamsattr "github.com/aws/aws-sdk-go-v2/feature/dynamodbstreams/attributevalue"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/dynamodbstreams"
	"github.com/aws/aws-sdk-go-v2/service/dynamodbstreams/types"

	"example.com/zeta/dynamostream/checkpoint"
)

const (
	batchLimit   = 100
	errorBackoff = 3 * time.Second
)

type Record struct {
	EventID    string
	OccurredAt time.Time
	Old        map[string]any
	New        map[string]any
}

type Checkpoints interface {
	Load(ctx context.Context, shardID string) (checkpoint.Checkpoint, error)
	Save(ctx context.Context, shardID string, cp checkpoint.Checkpoint) error
}

type Poller struct {
	streams     *dynamodbstreams.Client
	tables      *dynamodb.Client
	table       string
	checkpoints Checkpoints
	interval    time.Duration
	logger      *slog.Logger
	handle      func(ctx context.Context, record Record) error
}

func NewPoller(
	streams *dynamodbstreams.Client,
	tables *dynamodb.Client,
	table string,
	checkpoints Checkpoints,
	interval time.Duration,
	logger *slog.Logger,
	handle func(ctx context.Context, record Record) error,
) *Poller {
	return &Poller{
		streams: streams, tables: tables, table: table, checkpoints: checkpoints,
		interval: interval, logger: logger, handle: handle,
	}
}

func (p *Poller) Run(ctx context.Context) error {
	for ctx.Err() == nil {
		if err := p.pass(ctx); err != nil && ctx.Err() == nil {
			p.logger.ErrorContext(ctx, "stream pass failed", "error", err)
			sleep(ctx, errorBackoff)
			continue
		}
		sleep(ctx, p.interval)
	}
	return nil
}

func (p *Poller) pass(ctx context.Context) error {
	arn, err := p.streamARN(ctx)
	if err != nil {
		return err
	}
	shards, err := p.shards(ctx, arn)
	if err != nil {
		return err
	}
	finished := map[string]bool{}
	live := map[string]bool{}
	for _, shard := range shards {
		live[aws.ToString(shard.ShardId)] = true
	}
	for _, shard := range shards {
		id := aws.ToString(shard.ShardId)
		parent := aws.ToString(shard.ParentShardId)
		if parent != "" && live[parent] && !finished[parent] {
			continue
		}
		done, err := p.drain(ctx, arn, id)
		if err != nil {
			return fmt.Errorf("shard %s: %w", id, err)
		}
		finished[id] = done
	}
	return nil
}

func (p *Poller) streamARN(ctx context.Context) (string, error) {
	out, err := p.tables.DescribeTable(ctx, &dynamodb.DescribeTableInput{TableName: aws.String(p.table)})
	if err != nil {
		return "", err
	}
	if out.Table.LatestStreamArn == nil {
		return "", fmt.Errorf("table %s has no stream enabled", p.table)
	}
	return aws.ToString(out.Table.LatestStreamArn), nil
}

func (p *Poller) shards(ctx context.Context, arn string) ([]types.Shard, error) {
	var shards []types.Shard
	var after *string
	for {
		out, err := p.streams.DescribeStream(ctx, &dynamodbstreams.DescribeStreamInput{
			StreamArn:             aws.String(arn),
			ExclusiveStartShardId: after,
		})
		if err != nil {
			return nil, err
		}
		shards = append(shards, out.StreamDescription.Shards...)
		if out.StreamDescription.LastEvaluatedShardId == nil {
			return shards, nil
		}
		after = out.StreamDescription.LastEvaluatedShardId
	}
}

func (p *Poller) drain(ctx context.Context, arn, shardID string) (bool, error) {
	cp, err := p.checkpoints.Load(ctx, shardID)
	if err != nil {
		return false, err
	}
	if cp.Done {
		return true, nil
	}
	iterator, err := p.iterator(ctx, arn, shardID, cp)
	if err != nil {
		return false, err
	}
	for iterator != nil {
		out, err := p.streams.GetRecords(ctx, &dynamodbstreams.GetRecordsInput{
			ShardIterator: iterator,
			Limit:         aws.Int32(batchLimit),
		})
		if err != nil {
			return false, err
		}
		for _, raw := range out.Records {
			record, err := toRecord(raw)
			if err != nil {
				return false, err
			}
			if err := p.handle(ctx, record); err != nil {
				return false, err
			}
			cp.Sequence = aws.ToString(raw.Dynamodb.SequenceNumber)
			if err := p.checkpoints.Save(ctx, shardID, cp); err != nil {
				return false, err
			}
		}
		iterator = out.NextShardIterator
		if iterator == nil {
			cp.Done = true
			return true, p.checkpoints.Save(ctx, shardID, cp)
		}
		if len(out.Records) == 0 {
			return false, nil
		}
	}
	return true, nil
}

func (p *Poller) iterator(ctx context.Context, arn, shardID string, cp checkpoint.Checkpoint) (*string, error) {
	input := &dynamodbstreams.GetShardIteratorInput{
		StreamArn:         aws.String(arn),
		ShardId:           aws.String(shardID),
		ShardIteratorType: types.ShardIteratorTypeTrimHorizon,
	}
	if cp.Sequence != "" {
		input.ShardIteratorType = types.ShardIteratorTypeAfterSequenceNumber
		input.SequenceNumber = aws.String(cp.Sequence)
	}
	out, err := p.streams.GetShardIterator(ctx, input)
	var trimmed *types.TrimmedDataAccessException
	if errors.As(err, &trimmed) {
		input.ShardIteratorType = types.ShardIteratorTypeTrimHorizon
		input.SequenceNumber = nil
		out, err = p.streams.GetShardIterator(ctx, input)
	}
	if err != nil {
		return nil, err
	}
	return out.ShardIterator, nil
}

func toRecord(raw types.Record) (Record, error) {
	record := Record{EventID: aws.ToString(raw.EventID)}
	if raw.Dynamodb == nil {
		return record, nil
	}
	if raw.Dynamodb.ApproximateCreationDateTime != nil {
		record.OccurredAt = raw.Dynamodb.ApproximateCreationDateTime.UTC()
	}
	if raw.EventName == types.OperationTypeRemove {
		return record, nil
	}
	if len(raw.Dynamodb.NewImage) > 0 {
		image := map[string]any{}
		if err := streamsattr.UnmarshalMap(raw.Dynamodb.NewImage, &image); err != nil {
			return Record{}, err
		}
		record.New = image
	}
	if len(raw.Dynamodb.OldImage) > 0 {
		image := map[string]any{}
		if err := streamsattr.UnmarshalMap(raw.Dynamodb.OldImage, &image); err != nil {
			return Record{}, err
		}
		record.Old = image
	}
	return record, nil
}

func sleep(ctx context.Context, d time.Duration) {
	select {
	case <-ctx.Done():
	case <-time.After(d):
	}
}
