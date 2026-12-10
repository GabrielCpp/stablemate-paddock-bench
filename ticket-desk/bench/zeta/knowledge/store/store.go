package store

import (
	"context"
	"strconv"
	"time"

	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb/types"

	"example.com/zeta/internal/apperr"
	dynamo "example.com/zeta/internal/store"
	"example.com/zeta/knowledge/domain"
)

const (
	IndexStatus   = "status"
	IndexCategory = "category"
)

func Spec(name string) dynamo.Spec {
	return dynamo.Spec{
		Name: name,
		Indexes: []dynamo.Index{
			{Name: IndexStatus, Range: true},
			{Name: IndexCategory, Range: true},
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
	n, err := s.table.NextSequence(ctx, "article")
	if err != nil {
		return "", err
	}
	return "KB-" + strconv.FormatInt(n, 10), nil
}

func (s *Store) Exists(ctx context.Context, id string) (bool, error) {
	var article domain.Article
	return s.table.Get(ctx, domain.ArticlePK(id), domain.MetaSK, &article)
}

func (s *Store) Create(ctx context.Context, article domain.Article) error {
	article.Reindex()
	return s.table.PutNew(ctx, article)
}

func (s *Store) Get(ctx context.Context, id string) (domain.Article, error) {
	var article domain.Article
	found, err := s.table.Get(ctx, domain.ArticlePK(id), domain.MetaSK, &article)
	if err != nil {
		return domain.Article{}, err
	}
	if !found {
		return domain.Article{}, apperr.NotFound("article %s not found", id)
	}
	return article, nil
}

func (s *Store) Save(ctx context.Context, previous, updated domain.Article) error {
	updated.Version = previous.Version + 1
	updated.Reindex()
	op, err := s.table.PutOp(updated, "version = :version", map[string]types.AttributeValue{":version": dynamo.N(previous.Version)})
	if err != nil {
		return err
	}
	return s.table.Transact(ctx, op)
}

func (s *Store) All(ctx context.Context) ([]domain.Article, error) {
	var out []domain.Article
	err := s.table.ScanMeta(ctx, &out)
	return out, err
}

func (s *Store) Rate(ctx context.Context, articleID, sub string, helpful bool, at time.Time) error {
	err := s.table.PutNew(ctx, domain.NewRating(articleID, sub, helpful, at))
	if apperr.Is(err, apperr.KindConflict) {
		return apperr.Conflict("you already rated this article")
	}
	if err != nil {
		return err
	}
	field := "unhelpful"
	if helpful {
		field = "helpful"
	}
	return s.add(ctx, articleID, field, 1)
}

func (s *Store) add(ctx context.Context, articleID, field string, delta int64) error {
	_, err := s.table.Update(ctx, domain.ArticlePK(articleID), domain.MetaSK, dynamo.Update{
		Expression: "ADD #f :d",
		Condition:  "attribute_exists(pk)",
		Names:      map[string]string{"#f": field},
		Values:     map[string]types.AttributeValue{":d": dynamo.N(delta)},
	})
	return err
}

func (s *Store) Link(ctx context.Context, articleID, ticketID string, at time.Time) (bool, error) {
	exists, err := s.Exists(ctx, articleID)
	if err != nil || !exists {
		return false, err
	}
	err = s.table.PutNew(ctx, domain.NewTicketLink(articleID, ticketID, at))
	if apperr.Is(err, apperr.KindConflict) {
		return false, nil
	}
	if err != nil {
		return false, err
	}
	return true, s.add(ctx, articleID, "linked_tickets", 1)
}

func (s *Store) Unlink(ctx context.Context, articleID, ticketID string) (bool, error) {
	var link domain.TicketLink
	found, err := s.table.Get(ctx, domain.ArticlePK(articleID), domain.TicketPrefix+ticketID, &link)
	if err != nil || !found {
		return false, err
	}
	if err := s.table.Delete(ctx, link.PK, link.SK); err != nil {
		return false, err
	}
	return true, s.add(ctx, articleID, "linked_tickets", -1)
}

func (s *Store) Tickets(ctx context.Context, articleID string) ([]domain.TicketLink, error) {
	var out []domain.TicketLink
	err := s.table.Query(ctx, dynamo.Query{PK: domain.ArticlePK(articleID), SKPrefix: domain.TicketPrefix}, &out)
	return out, err
}

func (s *Store) Ratings(ctx context.Context, articleID string) ([]domain.Rating, error) {
	var out []domain.Rating
	err := s.table.Query(ctx, dynamo.Query{PK: domain.ArticlePK(articleID), SKPrefix: domain.RatingPrefix}, &out)
	return out, err
}
