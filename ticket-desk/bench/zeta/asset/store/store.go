package store

import (
	"context"
	"strconv"

	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb/types"

	"example.com/zeta/asset/domain"
	"example.com/zeta/internal/apperr"
	dynamo "example.com/zeta/internal/store"
)

const (
	IndexHolder = "holder"
	IndexTag    = "tag"
	IndexStatus = "status"
)

func Spec(name string) dynamo.Spec {
	return dynamo.Spec{
		Name:   name,
		Stream: true,
		Indexes: []dynamo.Index{
			{Name: IndexHolder, Range: true},
			{Name: IndexTag},
			{Name: IndexStatus, Range: true},
		},
	}
}

type Store struct {
	table dynamo.Table
}

func New(db *dynamodb.Client, table string) *Store {
	return &Store{table: dynamo.NewTable(db, table)}
}

func (s *Store) NextID(ctx context.Context) (string, error) {
	n, err := s.table.NextSequence(ctx, "asset")
	if err != nil {
		return "", err
	}
	return "AS-" + strconv.FormatInt(n, 10), nil
}

func (s *Store) Create(ctx context.Context, asset domain.Asset) error {
	asset.Reindex()
	assetOp, err := s.table.PutOp(asset, "attribute_not_exists(pk)", nil)
	if err != nil {
		return err
	}
	lockOp, err := s.table.PutOp(domain.NewTagLock(asset.Tag, asset.ID), "attribute_not_exists(pk)", nil)
	if err != nil {
		return err
	}
	err = s.table.Transact(ctx, assetOp, lockOp)
	if apperr.Is(err, apperr.KindConflict) {
		return apperr.Conflict("an asset with tag %s already exists", asset.Tag)
	}
	return err
}

func (s *Store) TagTaken(ctx context.Context, tag string) (bool, error) {
	var lock domain.TagLock
	return s.table.Get(ctx, domain.TagLockPK(tag), domain.TagLockSK(), &lock)
}

func (s *Store) Get(ctx context.Context, id string) (domain.Asset, error) {
	var asset domain.Asset
	found, err := s.table.Get(ctx, domain.AssetPK(id), domain.MetaSK, &asset)
	if err != nil {
		return domain.Asset{}, err
	}
	if !found {
		return domain.Asset{}, apperr.NotFound("asset %s not found", id)
	}
	return asset, nil
}

func (s *Store) Save(ctx context.Context, previous, updated domain.Asset, history []domain.History) error {
	updated.Version = previous.Version + 1
	updated.Reindex()
	cond := map[string]types.AttributeValue{":version": dynamo.N(previous.Version)}
	op, err := s.table.PutOp(updated, "version = :version", cond)
	if err != nil {
		return err
	}
	ops := []types.TransactWriteItem{op}
	for _, entry := range history {
		hop, err := s.table.PutOp(entry, "", nil)
		if err != nil {
			return err
		}
		ops = append(ops, hop)
	}
	return s.table.Transact(ctx, ops...)
}

func (s *Store) All(ctx context.Context) ([]domain.Asset, error) {
	var out []domain.Asset
	err := s.table.ScanMeta(ctx, &out)
	return out, err
}

func (s *Store) ByHolder(ctx context.Context, sub string) ([]domain.Asset, error) {
	var out []domain.Asset
	err := s.table.Query(ctx, dynamo.Query{Index: IndexHolder, PK: "HOLDER#" + sub, Reverse: true}, &out)
	return out, err
}

func (s *Store) History(ctx context.Context, id string) ([]domain.History, error) {
	var out []domain.History
	err := s.table.Query(ctx, dynamo.Query{PK: domain.AssetPK(id), SKPrefix: domain.HistoryPrefix, Reverse: true}, &out)
	return out, err
}
