package service

import (
	"context"
	"sort"
	"strings"
	"time"

	"example.com/zeta/asset/domain"
	"example.com/zeta/internal/apperr"
	"example.com/zeta/internal/changes"
	"example.com/zeta/internal/clock"
	"example.com/zeta/internal/pagination"
	dynamo "example.com/zeta/internal/store"
	"example.com/zeta/internal/userdir"
)

const maxTextLength = 500

type Repository interface {
	NextID(ctx context.Context) (string, error)
	Create(ctx context.Context, asset domain.Asset) error
	TagTaken(ctx context.Context, tag string) (bool, error)
	Get(ctx context.Context, id string) (domain.Asset, error)
	Save(ctx context.Context, previous, updated domain.Asset, history []domain.History) error
	All(ctx context.Context) ([]domain.Asset, error)
	ByHolder(ctx context.Context, sub string) ([]domain.Asset, error)
	History(ctx context.Context, id string) ([]domain.History, error)
}

type Directory interface {
	Caller(ctx context.Context) (userdir.Caller, error)
	User(ctx context.Context, sub string) (userdir.Person, error)
}

type Service struct {
	repo      Repository
	directory Directory
	clock     clock.Clock
}

func New(repo Repository, directory Directory, clk clock.Clock) *Service {
	return &Service{repo: repo, directory: directory, clock: clk}
}

func (s *Service) staff(ctx context.Context) (userdir.Caller, error) {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return userdir.Caller{}, err
	}
	if !caller.IsStaff() {
		return userdir.Caller{}, apperr.Forbidden("this action is for agents")
	}
	return caller, nil
}

type CreateInput struct {
	Tag          string
	Kind         domain.Kind
	Model        string
	Serial       string
	Location     string
	PurchaseDate *time.Time
	WarrantyEnd  *time.Time
	Notes        string
}

func (s *Service) Create(ctx context.Context, in CreateInput) (domain.Asset, error) {
	caller, err := s.staff(ctx)
	if err != nil {
		return domain.Asset{}, err
	}
	tag := strings.TrimSpace(in.Tag)
	switch {
	case tag == "":
		return domain.Asset{}, apperr.Invalid("tag is required")
	case !domain.ValidKind(in.Kind):
		return domain.Asset{}, apperr.Invalid("kind is required")
	case len(in.Model) > maxTextLength || len(in.Notes) > maxTextLength || len(in.Location) > maxTextLength:
		return domain.Asset{}, apperr.Invalid("text is longer than %d characters", maxTextLength)
	}
	taken, err := s.repo.TagTaken(ctx, tag)
	if err != nil {
		return domain.Asset{}, err
	}
	if taken {
		return domain.Asset{}, apperr.Conflict("an asset with tag %s already exists", tag)
	}
	id, err := s.repo.NextID(ctx)
	if err != nil {
		return domain.Asset{}, err
	}
	now := s.clock.Now()
	asset := domain.Asset{
		ID:           id,
		Tag:          tag,
		Kind:         in.Kind,
		Model:        in.Model,
		Serial:       in.Serial,
		Status:       domain.StatusInStock,
		Location:     in.Location,
		PurchaseDate: in.PurchaseDate,
		WarrantyEnd:  in.WarrantyEnd,
		Notes:        in.Notes,
		LastActor:    caller.Sub,
		CreatedAt:    now,
		UpdatedAt:    now,
	}
	if err := s.repo.Create(ctx, asset); err != nil {
		return domain.Asset{}, err
	}
	return s.repo.Get(ctx, id)
}

func (s *Service) Get(ctx context.Context, id string) (domain.Asset, error) {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return domain.Asset{}, err
	}
	asset, err := s.repo.Get(ctx, id)
	if err != nil {
		return domain.Asset{}, err
	}
	if !caller.IsStaff() && !asset.HeldBy(caller.Sub) {
		return domain.Asset{}, apperr.Forbidden("you cannot read asset %s", id)
	}
	return asset, nil
}

type UpdateInput struct {
	AssetID     string
	Model       string
	Serial      string
	Location    string
	WarrantyEnd *time.Time
	Notes       string
}

func (s *Service) Update(ctx context.Context, in UpdateInput) (domain.Asset, error) {
	return s.change(ctx, in.AssetID, "", func(a *domain.Asset) error {
		if a.Status == domain.StatusRetired {
			return apperr.Conflict("asset %s is retired", a.ID)
		}
		if in.Model != "" {
			a.Model = in.Model
		}
		if in.Serial != "" {
			a.Serial = in.Serial
		}
		if in.Location != "" {
			a.Location = in.Location
		}
		if in.WarrantyEnd != nil {
			a.WarrantyEnd = in.WarrantyEnd
		}
		if in.Notes != "" {
			a.Notes = in.Notes
		}
		return nil
	})
}

func (s *Service) Retire(ctx context.Context, id, reason string) (domain.Asset, error) {
	return s.change(ctx, id, "", func(a *domain.Asset) error {
		if a.Status == domain.StatusRetired {
			return apperr.Conflict("asset %s is already retired", a.ID)
		}
		a.Status = domain.StatusRetired
		a.HolderID = ""
		if reason != "" {
			a.Notes = reason
		}
		return nil
	})
}

func (s *Service) Assign(ctx context.Context, id, holder string) (domain.Asset, error) {
	if holder == "" {
		return domain.Asset{}, apperr.Invalid("holder_id is required")
	}
	if _, err := s.directory.User(ctx, holder); err != nil {
		return domain.Asset{}, err
	}
	return s.change(ctx, id, "", func(a *domain.Asset) error {
		if !domain.CanAssign(a.Status) {
			return apperr.Conflict("asset %s is %s", a.ID, a.Status)
		}
		a.Status = domain.StatusAssigned
		a.HolderID = holder
		return nil
	})
}

func (s *Service) Unassign(ctx context.Context, id string) (domain.Asset, error) {
	return s.change(ctx, id, "", func(a *domain.Asset) error {
		if a.Status != domain.StatusAssigned {
			return apperr.Conflict("asset %s is %s", a.ID, a.Status)
		}
		a.Status = domain.StatusInStock
		a.HolderID = ""
		return nil
	})
}

func (s *Service) MarkInRepair(ctx context.Context, id, ticketID string) (domain.Asset, error) {
	return s.change(ctx, id, ticketID, func(a *domain.Asset) error {
		if a.Status != domain.StatusInStock && a.Status != domain.StatusAssigned {
			return apperr.Conflict("asset %s is %s", a.ID, a.Status)
		}
		a.Status = domain.StatusInRepair
		return nil
	})
}

func (s *Service) MarkRepaired(ctx context.Context, id, ticketID string) (domain.Asset, error) {
	return s.change(ctx, id, ticketID, func(a *domain.Asset) error {
		if a.Status != domain.StatusInRepair {
			return apperr.Conflict("asset %s is %s", a.ID, a.Status)
		}
		a.Status = domain.StatusInStock
		if a.HolderID != "" {
			a.Status = domain.StatusAssigned
		}
		return nil
	})
}

func (s *Service) change(ctx context.Context, id, ticketID string, apply func(*domain.Asset) error) (domain.Asset, error) {
	caller, err := s.staff(ctx)
	if err != nil {
		return domain.Asset{}, err
	}
	previous, err := s.repo.Get(ctx, id)
	if err != nil {
		return domain.Asset{}, err
	}
	updated := previous
	if err := apply(&updated); err != nil {
		return domain.Asset{}, err
	}
	now := s.clock.Now()
	updated.UpdatedAt = now
	updated.LastActor = caller.Sub
	before, err := dynamo.Fields(previous)
	if err != nil {
		return domain.Asset{}, err
	}
	after, err := dynamo.Fields(updated)
	if err != nil {
		return domain.Asset{}, err
	}
	var history []domain.History
	for i, c := range changes.Diff(before, after, dynamo.IsKeyField) {
		history = append(history, domain.NewHistory(id, i, c.Field, c.From, c.To, caller.Sub, ticketID, now))
	}
	if len(history) == 0 {
		return previous, nil
	}
	if err := s.repo.Save(ctx, previous, updated, history); err != nil {
		return domain.Asset{}, err
	}
	return s.repo.Get(ctx, id)
}

type Filter struct {
	Kind     domain.Kind
	Status   domain.Status
	HolderID string
	Location string
}

func (f Filter) match(a domain.Asset) bool {
	return (f.Kind == "" || a.Kind == f.Kind) &&
		(f.Status == "" || a.Status == f.Status) &&
		(f.HolderID == "" || a.HolderID == f.HolderID) &&
		(f.Location == "" || strings.Contains(strings.ToLower(a.Location), strings.ToLower(f.Location)))
}

type Page struct {
	Assets    []domain.Asset
	NextToken string
}

func (s *Service) List(ctx context.Context, f Filter, size int32, token string) (Page, error) {
	if _, err := s.staff(ctx); err != nil {
		return Page{}, err
	}
	all, err := s.repo.All(ctx)
	if err != nil {
		return Page{}, err
	}
	var rows []domain.Asset
	for _, a := range all {
		if f.match(a) {
			rows = append(rows, a)
		}
	}
	return paged(rows, size, token)
}

func (s *Service) Mine(ctx context.Context) ([]domain.Asset, error) {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return nil, err
	}
	rows, err := s.repo.ByHolder(ctx, caller.Sub)
	if err != nil {
		return nil, err
	}
	sortByTag(rows)
	return rows, nil
}

func (s *Service) Search(ctx context.Context, query string, size int32, token string) (Page, error) {
	if _, err := s.staff(ctx); err != nil {
		return Page{}, err
	}
	all, err := s.repo.All(ctx)
	if err != nil {
		return Page{}, err
	}
	var rows []domain.Asset
	for _, a := range all {
		if a.Matches(query) {
			rows = append(rows, a)
		}
	}
	return paged(rows, size, token)
}

func paged(rows []domain.Asset, size int32, token string) (Page, error) {
	sortByTag(rows)
	items, next, err := pagination.Page(rows, size, token)
	if err != nil {
		return Page{}, err
	}
	return Page{Assets: items, NextToken: next}, nil
}

func sortByTag(rows []domain.Asset) {
	sort.Slice(rows, func(i, j int) bool { return rows[i].Tag < rows[j].Tag })
}

type HistoryPage struct {
	Entries   []domain.History
	NextToken string
}

func (s *Service) History(ctx context.Context, id string, size int32, token string) (HistoryPage, error) {
	if _, err := s.staff(ctx); err != nil {
		return HistoryPage{}, err
	}
	if _, err := s.repo.Get(ctx, id); err != nil {
		return HistoryPage{}, err
	}
	rows, err := s.repo.History(ctx, id)
	if err != nil {
		return HistoryPage{}, err
	}
	items, next, err := pagination.Page(rows, size, token)
	if err != nil {
		return HistoryPage{}, err
	}
	return HistoryPage{Entries: items, NextToken: next}, nil
}
