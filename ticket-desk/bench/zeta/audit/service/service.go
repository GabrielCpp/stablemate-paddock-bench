package service

import (
	"context"
	"sort"
	"time"

	"example.com/zeta/audit/domain"
	"example.com/zeta/audit/store"
	"example.com/zeta/internal/apperr"
	"example.com/zeta/internal/bus"
	"example.com/zeta/internal/pagination"
	"example.com/zeta/internal/userdir"
)

const defaultWindow = 7 * 24 * time.Hour

type Directory interface {
	Caller(ctx context.Context) (userdir.Caller, error)
}

type Service struct {
	repo      *store.Store
	directory Directory
}

func New(repo *store.Store, directory Directory) *Service {
	return &Service{repo: repo, directory: directory}
}

func (s *Service) admin(ctx context.Context) error {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return err
	}
	if !caller.IsAdmin() {
		return apperr.Forbidden("only an admin reads the audit log")
	}
	return nil
}

func (s *Service) Ingest(ctx context.Context, env bus.Envelope) error {
	event, ok, err := domain.Translate(env)
	if err != nil || !ok {
		return err
	}
	return s.repo.Put(ctx, event)
}

type Filter struct {
	ObjectKind string
	ObjectID   string
	Actor      string
	Action     string
	From       time.Time
	To         time.Time
}

type Page struct {
	Events    []domain.Event
	NextToken string
}

func sortEvents(rows []domain.Event) {
	sort.SliceStable(rows, func(i, j int) bool { return rows[i].SK < rows[j].SK })
}

func (s *Service) Find(ctx context.Context, f Filter) ([]domain.Event, error) {
	var rows []domain.Event
	var err error
	switch {
	case f.ObjectKind != "" && f.ObjectID != "":
		rows, err = s.repo.ByObject(ctx, f.ObjectKind, f.ObjectID, f.From, f.To)
	case f.Actor != "":
		rows, err = s.repo.ByActor(ctx, f.Actor, f.From, f.To)
	default:
		from, to := f.From, f.To
		if to.IsZero() {
			to = time.Now().UTC()
		}
		if from.IsZero() {
			from = to.Add(-defaultWindow)
		}
		rows, err = s.repo.Between(ctx, from, to)
	}
	if err != nil {
		return nil, err
	}
	kept := rows[:0]
	for _, e := range rows {
		if f.Action != "" && e.Action != f.Action {
			continue
		}
		if f.Actor != "" && e.Actor != f.Actor {
			continue
		}
		if f.ObjectKind != "" && e.ObjectKind != f.ObjectKind {
			continue
		}
		if f.ObjectID != "" && e.ObjectID != f.ObjectID {
			continue
		}
		kept = append(kept, e)
	}
	sortEvents(kept)
	return kept, nil
}

func (s *Service) List(ctx context.Context, f Filter, size int32, token string) (Page, error) {
	if err := s.admin(ctx); err != nil {
		return Page{}, err
	}
	rows, err := s.Find(ctx, f)
	if err != nil {
		return Page{}, err
	}
	page, next, err := pagination.Page(rows, size, token)
	return Page{Events: page, NextToken: next}, err
}

func (s *Service) Get(ctx context.Context, kind, id, eventID string) (domain.Event, error) {
	if err := s.admin(ctx); err != nil {
		return domain.Event{}, err
	}
	rows, err := s.repo.ByObject(ctx, kind, id, time.Time{}, time.Time{})
	if err != nil {
		return domain.Event{}, err
	}
	for _, e := range rows {
		if e.ID == eventID {
			return e, nil
		}
	}
	return domain.Event{}, apperr.NotFound("audit event %s not found", eventID)
}

func (s *Service) Export(ctx context.Context, from, to time.Time) ([]domain.Event, error) {
	if err := s.admin(ctx); err != nil {
		return nil, err
	}
	return s.Find(ctx, Filter{From: from, To: to})
}
