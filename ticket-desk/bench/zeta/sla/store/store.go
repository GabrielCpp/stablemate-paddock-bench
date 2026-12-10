package store

import (
	"context"
	"time"

	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb/types"

	"example.com/zeta/internal/apperr"
	dynamo "example.com/zeta/internal/store"
	"example.com/zeta/sla/domain"
)

func TimersSpec(name string) dynamo.Spec {
	return dynamo.Spec{Name: name}
}

func PoliciesSpec(name string) dynamo.Spec {
	return dynamo.Spec{Name: name}
}

type Escalation struct {
	PK string    `dynamodbav:"pk"`
	SK string    `dynamodbav:"sk"`
	At time.Time `dynamodbav:"at"`
}

type Store struct {
	timers   dynamo.Table
	policies dynamo.Table
}

func New(db *dynamodb.Client, timers, policies string) *Store {
	return &Store{timers: dynamo.NewTable(db, timers), policies: dynamo.NewTable(db, policies)}
}

func (s *Store) Timers(ctx context.Context, ticketID string) ([]domain.Timer, error) {
	var out []domain.Timer
	err := s.timers.Query(ctx, dynamo.Query{PK: domain.TicketPK(ticketID), SKPrefix: domain.TimerSKPrefix}, &out)
	return out, err
}

func (s *Store) Timer(ctx context.Context, ticketID string, kind domain.Kind) (domain.Timer, bool, error) {
	var timer domain.Timer
	found, err := s.timers.Get(ctx, domain.TicketPK(ticketID), domain.TimerSK(kind), &timer)
	return timer, found, err
}

func (s *Store) CreateTimer(ctx context.Context, timer domain.Timer) error {
	timer.Version = 1
	timer.UpdatedAt = timer.CreatedAt
	return s.timers.PutNew(ctx, timer)
}

func (s *Store) SaveTimer(ctx context.Context, previous, updated domain.Timer, now time.Time) (domain.Timer, error) {
	updated.Version = previous.Version + 1
	updated.UpdatedAt = now.UTC()
	cond := map[string]types.AttributeValue{":version": dynamo.N(previous.Version)}
	op, err := s.timers.PutOp(updated, "version = :version", cond)
	if err != nil {
		return domain.Timer{}, err
	}
	if err := s.timers.Transact(ctx, op); err != nil {
		return domain.Timer{}, err
	}
	return updated, nil
}

func (s *Store) AllTimers(ctx context.Context) ([]domain.Timer, error) {
	var out []domain.Timer
	err := s.timers.Scan(ctx, "begins_with(sk, :prefix)", map[string]types.AttributeValue{":prefix": dynamo.S(domain.TimerSKPrefix)}, &out)
	return out, err
}

func (s *Store) ActiveTimers(ctx context.Context) ([]domain.Timer, error) {
	var out []domain.Timer
	values := map[string]types.AttributeValue{
		":prefix":  dynamo.S(domain.TimerSKPrefix),
		":running": dynamo.B(true),
		":stopped": dynamo.B(false),
	}
	err := s.timers.Scan(ctx, "begins_with(sk, :prefix) AND running = :running AND stopped = :stopped", values, &out)
	return out, err
}

func (s *Store) MarkEscalated(ctx context.Context, ticketID string, at time.Time) (bool, error) {
	err := s.timers.PutNew(ctx, Escalation{PK: domain.TicketPK(ticketID), SK: domain.EscalationSK, At: at.UTC()})
	if apperr.Is(err, apperr.KindConflict) {
		return false, nil
	}
	return err == nil, err
}

func (s *Store) Policies(ctx context.Context) ([]domain.Policy, error) {
	var out []domain.Policy
	err := s.policies.ScanMeta(ctx, &out)
	return out, err
}

func (s *Store) Policy(ctx context.Context, category, priority string) (domain.Policy, bool, error) {
	var policy domain.Policy
	found, err := s.policies.Get(ctx, domain.PolicyPK(category, priority), domain.MetaSK, &policy)
	return policy, found, err
}

func (s *Store) PutPolicy(ctx context.Context, policy domain.Policy) error {
	return s.policies.Put(ctx, policy)
}

func (s *Store) DeletePolicy(ctx context.Context, category, priority string) error {
	return s.policies.Delete(ctx, domain.PolicyPK(category, priority), domain.MetaSK)
}
