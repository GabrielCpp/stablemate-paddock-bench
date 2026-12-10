package store

import (
	"context"
	"time"

	"github.com/aws/aws-sdk-go-v2/service/dynamodb"

	"example.com/zeta/audit/domain"
	dynamo "example.com/zeta/internal/store"
)

const (
	IndexActor = "actor"
	IndexDay   = "day"
)

func Spec(name string) dynamo.Spec {
	return dynamo.Spec{
		Name: name,
		Indexes: []dynamo.Index{
			{Name: IndexActor, Range: true},
			{Name: IndexDay, Range: true},
		},
	}
}

type Store struct {
	table dynamo.Table
}

func New(db *dynamodb.Client, table string) *Store {
	return &Store{table: dynamo.NewTable(db, table)}
}

func (s *Store) Put(ctx context.Context, e domain.Event) error {
	return s.table.Put(ctx, e)
}

func rangeOf(from, to time.Time) (string, string) {
	lo, hi := "TS#", "TS#~"
	if !from.IsZero() {
		lo = "TS#" + dynamo.TimeKey(from)
	}
	if !to.IsZero() {
		hi = "TS#" + dynamo.TimeKey(to) + "~"
	}
	return lo, hi
}

func (s *Store) ByObject(ctx context.Context, kind, id string, from, to time.Time) ([]domain.Event, error) {
	lo, hi := rangeOf(from, to)
	var out []domain.Event
	err := s.table.Query(ctx, dynamo.Query{PK: domain.ObjectPK(kind, id), SKFrom: lo, SKTo: hi}, &out)
	return out, err
}

func (s *Store) ByActor(ctx context.Context, actor string, from, to time.Time) ([]domain.Event, error) {
	lo, hi := rangeOf(from, to)
	var out []domain.Event
	err := s.table.Query(ctx, dynamo.Query{Index: IndexActor, PK: actor, SKFrom: lo, SKTo: hi}, &out)
	return out, err
}

func (s *Store) ByDay(ctx context.Context, day time.Time, from, to time.Time) ([]domain.Event, error) {
	lo, hi := rangeOf(from, to)
	var out []domain.Event
	err := s.table.Query(ctx, dynamo.Query{Index: IndexDay, PK: domain.Day(day), SKFrom: lo, SKTo: hi}, &out)
	return out, err
}

func (s *Store) Between(ctx context.Context, from, to time.Time) ([]domain.Event, error) {
	var out []domain.Event
	for day := from.UTC().Truncate(24 * time.Hour); !day.After(to); day = day.AddDate(0, 0, 1) {
		rows, err := s.ByDay(ctx, day, from, to)
		if err != nil {
			return nil, err
		}
		out = append(out, rows...)
	}
	return out, nil
}

func (s *Store) All(ctx context.Context) ([]domain.Event, error) {
	var out []domain.Event
	err := s.table.Scan(ctx, "", nil, &out)
	return out, err
}
