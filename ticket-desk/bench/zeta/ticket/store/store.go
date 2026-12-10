package store

import (
	"context"
	"fmt"

	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb/types"

	"example.com/zeta/internal/apperr"
	dynamo "example.com/zeta/internal/store"
	"example.com/zeta/ticket/domain"
)

const (
	IndexCustomer = "customer"
	IndexStatus   = "status"
	IndexAssignee = "assignee"
	IndexTeam     = "team"
)

func Spec(name string) dynamo.Spec {
	return dynamo.Spec{
		Name:   name,
		Stream: true,
		Indexes: []dynamo.Index{
			{Name: IndexCustomer, Range: true},
			{Name: IndexStatus, Range: true},
			{Name: IndexAssignee, Range: true},
			{Name: IndexTeam, Range: true},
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
	n, err := s.table.NextSequence(ctx, "ticket")
	if err != nil {
		return "", err
	}
	return fmt.Sprintf("TD-%d", n), nil
}

func (s *Store) Create(ctx context.Context, ticket domain.Ticket, comments []domain.Comment, history []domain.History) error {
	ticket.Reindex()
	ops := make([]types.TransactWriteItem, 0, 1+len(comments)+len(history))
	op, err := s.table.PutOp(ticket, "attribute_not_exists(pk)", nil)
	if err != nil {
		return err
	}
	ops = append(ops, op)
	for _, comment := range comments {
		op, err := s.table.PutOp(comment, "", nil)
		if err != nil {
			return err
		}
		ops = append(ops, op)
	}
	for _, entry := range history {
		op, err := s.table.PutOp(entry, "", nil)
		if err != nil {
			return err
		}
		ops = append(ops, op)
	}
	return s.table.Transact(ctx, ops...)
}

func (s *Store) Get(ctx context.Context, id string) (domain.Ticket, error) {
	var ticket domain.Ticket
	found, err := s.table.Get(ctx, domain.TicketPK(id), domain.MetaSK, &ticket)
	if err != nil {
		return domain.Ticket{}, err
	}
	if !found {
		return domain.Ticket{}, apperr.NotFound("ticket %s not found", id)
	}
	return ticket, nil
}

func (s *Store) Save(ctx context.Context, previous, updated domain.Ticket, comments []domain.Comment, history []domain.History) error {
	updated.Version = previous.Version + 1
	updated.Reindex()
	cond := map[string]types.AttributeValue{":version": dynamo.N(previous.Version)}
	ops := make([]types.TransactWriteItem, 0, 1+len(comments)+len(history))
	op, err := s.table.PutOp(updated, "version = :version", cond)
	if err != nil {
		return err
	}
	ops = append(ops, op)
	for _, comment := range comments {
		op, err := s.table.PutOp(comment, "", nil)
		if err != nil {
			return err
		}
		ops = append(ops, op)
	}
	for _, entry := range history {
		op, err := s.table.PutOp(entry, "", nil)
		if err != nil {
			return err
		}
		ops = append(ops, op)
	}
	return s.table.Transact(ctx, ops...)
}

func (s *Store) Put(ctx context.Context, ticket domain.Ticket) error {
	ticket.Reindex()
	return s.table.Put(ctx, ticket)
}

func (s *Store) PutComment(ctx context.Context, comment domain.Comment) error {
	return s.table.Put(ctx, comment)
}

func (s *Store) PutHistory(ctx context.Context, entry domain.History) error {
	return s.table.Put(ctx, entry)
}

func (s *Store) Comments(ctx context.Context, id string) ([]domain.Comment, error) {
	var out []domain.Comment
	err := s.table.Query(ctx, dynamo.Query{PK: domain.TicketPK(id), SKPrefix: domain.CommentPrefix}, &out)
	return out, err
}

func (s *Store) History(ctx context.Context, id string) ([]domain.History, error) {
	var out []domain.History
	err := s.table.Query(ctx, dynamo.Query{PK: domain.TicketPK(id), SKPrefix: domain.HistoryPrefix}, &out)
	return out, err
}

func (s *Store) All(ctx context.Context) ([]domain.Ticket, error) {
	var out []domain.Ticket
	err := s.table.ScanMeta(ctx, &out)
	return out, err
}

func (s *Store) ByIndex(ctx context.Context, index, key string) ([]domain.Ticket, error) {
	var out []domain.Ticket
	err := s.table.Query(ctx, dynamo.Query{Index: index, PK: key, Reverse: true}, &out)
	return out, err
}

func (s *Store) ByCustomer(ctx context.Context, sub string) ([]domain.Ticket, error) {
	return s.ByIndex(ctx, IndexCustomer, "CUSTOMER#"+sub)
}

func (s *Store) ByAssignee(ctx context.Context, sub string) ([]domain.Ticket, error) {
	return s.ByIndex(ctx, IndexAssignee, "ASSIGNEE#"+sub)
}

func (s *Store) ByTeam(ctx context.Context, team string) ([]domain.Ticket, error) {
	return s.ByIndex(ctx, IndexTeam, "TEAM#"+team)
}

func (s *Store) ByStatus(ctx context.Context, status domain.Status) ([]domain.Ticket, error) {
	return s.ByIndex(ctx, IndexStatus, "STATUS#"+string(status))
}
