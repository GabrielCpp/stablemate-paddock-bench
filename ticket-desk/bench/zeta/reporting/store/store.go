package store

import (
	"context"
	"strconv"
	"time"

	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb/types"

	"example.com/zeta/internal/apperr"
	dynamo "example.com/zeta/internal/store"
	"example.com/zeta/reporting/domain"
)

func Spec(name string) dynamo.Spec {
	return dynamo.Spec{Name: name}
}

type Store struct {
	table dynamo.Table
}

func New(db *dynamodb.Client, table string) *Store {
	return &Store{table: dynamo.NewTable(db, table)}
}

func (s *Store) NextID(ctx context.Context, name, prefix string) (string, error) {
	n, err := s.table.NextSequence(ctx, name)
	if err != nil {
		return "", err
	}
	return prefix + strconv.FormatInt(n, 10), nil
}

func (s *Store) CreateSchedule(ctx context.Context, sc domain.Schedule) error {
	sc.Reindex()
	return s.table.PutNew(ctx, sc)
}

func (s *Store) Schedule(ctx context.Context, id string) (domain.Schedule, error) {
	var sc domain.Schedule
	found, err := s.table.Get(ctx, domain.SchedulePK(id), domain.MetaSK, &sc)
	if err != nil {
		return sc, err
	}
	if !found {
		return sc, apperr.NotFound("scheduled report %s not found", id)
	}
	return sc, nil
}

func (s *Store) Schedules(ctx context.Context) ([]domain.Schedule, error) {
	var out []domain.Schedule
	err := s.table.Scan(ctx, "begins_with(pk, :p) AND sk = :sk", map[string]types.AttributeValue{
		":p":  dynamo.S("SCHEDULE#"),
		":sk": dynamo.S(domain.MetaSK),
	}, &out)
	return out, err
}

func (s *Store) DeleteSchedule(ctx context.Context, id string) error {
	return s.table.Delete(ctx, domain.SchedulePK(id), domain.MetaSK)
}

func (s *Store) MarkRun(ctx context.Context, id string, at time.Time) error {
	_, err := s.table.Update(ctx, domain.SchedulePK(id), domain.MetaSK, dynamo.Update{
		Expression: "SET last_run_at = :at",
		Condition:  "attribute_exists(pk)",
		Values:     map[string]types.AttributeValue{":at": dynamo.S(at.UTC().Format(time.RFC3339Nano))},
	})
	if apperr.Is(err, apperr.KindConflict) {
		return nil
	}
	return err
}

func (s *Store) PutResult(ctx context.Context, r domain.Result) error {
	r.Reindex()
	return s.table.Put(ctx, r)
}

func (s *Store) Results(ctx context.Context, scheduleID string) ([]domain.Result, error) {
	var out []domain.Result
	err := s.table.Query(ctx, dynamo.Query{PK: domain.SchedulePK(scheduleID), SKPrefix: "RESULT#", Reverse: true}, &out)
	return out, err
}
