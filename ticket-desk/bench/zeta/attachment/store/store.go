package store

import (
	"context"
	"strconv"
	"time"

	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb/types"

	"example.com/zeta/attachment/domain"
	"example.com/zeta/internal/apperr"
	dynamo "example.com/zeta/internal/store"
)

const (
	IndexOwner = "owner"
	IndexKey   = "key"
)

func Spec(name string) dynamo.Spec {
	return dynamo.Spec{
		Name: name,
		Indexes: []dynamo.Index{
			{Name: IndexOwner, Range: true},
			{Name: IndexKey},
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
	n, err := s.table.NextSequence(ctx, "attachment")
	if err != nil {
		return "", err
	}
	return "AT-" + strconv.FormatInt(n, 10), nil
}

func (s *Store) Create(ctx context.Context, a domain.Attachment) error {
	a.Reindex()
	return s.table.PutNew(ctx, a)
}

func (s *Store) Get(ctx context.Context, id string) (domain.Attachment, error) {
	var a domain.Attachment
	found, err := s.table.Get(ctx, domain.AttachmentPK(id), domain.MetaSK, &a)
	if err != nil {
		return domain.Attachment{}, err
	}
	if !found {
		return domain.Attachment{}, apperr.NotFound("attachment %s not found", id)
	}
	return a, nil
}

func (s *Store) Exists(ctx context.Context, id string) (bool, error) {
	var a domain.Attachment
	return s.table.Get(ctx, domain.AttachmentPK(id), domain.MetaSK, &a)
}

func (s *Store) ByKey(ctx context.Context, s3Key string) (domain.Attachment, bool, error) {
	var rows []domain.Attachment
	if err := s.table.Query(ctx, dynamo.Query{Index: IndexKey, PK: domain.KeyIndex(s3Key)}, &rows); err != nil {
		return domain.Attachment{}, false, err
	}
	if len(rows) == 0 {
		return domain.Attachment{}, false, nil
	}
	return rows[0], true, nil
}

func (s *Store) ByOwner(ctx context.Context, kind, id string) ([]domain.Attachment, error) {
	var rows []domain.Attachment
	err := s.table.Query(ctx, dynamo.Query{Index: IndexOwner, PK: domain.OwnerKey(kind, id)}, &rows)
	return rows, err
}

func (s *Store) All(ctx context.Context) ([]domain.Attachment, error) {
	var rows []domain.Attachment
	err := s.table.ScanMeta(ctx, &rows)
	return rows, err
}

func (s *Store) MarkUploaded(ctx context.Context, id string, size int64, actor string, at time.Time) error {
	_, err := s.table.Update(ctx, domain.AttachmentPK(id), domain.MetaSK, dynamo.Update{
		Expression: "SET uploaded = :yes, #size = :size, last_actor = :actor, updated_at = :at ADD version :one",
		Condition:  "attribute_exists(pk)",
		Names:      map[string]string{"#size": "size"},
		Values: map[string]types.AttributeValue{
			":yes":   dynamo.B(true),
			":size":  dynamo.N(size),
			":actor": dynamo.S(actor),
			":at":    dynamo.S(at.UTC().Format(time.RFC3339Nano)),
			":one":   dynamo.N(1),
		},
	})
	return err
}

func (s *Store) MarkScanned(ctx context.Context, id string, verdict domain.ScanStatus, actor string, at time.Time) (bool, error) {
	stamp := dynamo.S(at.UTC().Format(time.RFC3339Nano))
	_, err := s.table.Update(ctx, domain.AttachmentPK(id), domain.MetaSK, dynamo.Update{
		Expression: "SET scan_status = :verdict, scanned_at = :at, last_actor = :actor, updated_at = :at ADD version :one",
		Condition:  "scan_status = :pending",
		Values: map[string]types.AttributeValue{
			":verdict": dynamo.S(string(verdict)),
			":pending": dynamo.S(string(domain.ScanPending)),
			":actor":   dynamo.S(actor),
			":at":      stamp,
			":one":     dynamo.N(1),
		},
	})
	if apperr.Is(err, apperr.KindConflict) {
		return false, nil
	}
	return err == nil, err
}

func (s *Store) Delete(ctx context.Context, id string) error {
	return s.table.Delete(ctx, domain.AttachmentPK(id), domain.MetaSK)
}
