package service

import (
	"context"
	"sort"
	"strings"

	"example.com/zeta/internal/apperr"
	"example.com/zeta/internal/clock"
	"example.com/zeta/internal/pagination"
	"example.com/zeta/internal/userdir"
	"example.com/zeta/knowledge/domain"
	"example.com/zeta/knowledge/store"
)

const (
	maxTitleLength = 200
	maxBodyLength  = 20000
	maxTags        = 10
)

type Directory interface {
	Caller(ctx context.Context) (userdir.Caller, error)
}

type Service struct {
	repo      *store.Store
	directory Directory
	clock     clock.Clock
}

func New(repo *store.Store, directory Directory, clk clock.Clock) *Service {
	return &Service{repo: repo, directory: directory, clock: clk}
}

func (s *Service) staff(ctx context.Context) (userdir.Caller, error) {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return userdir.Caller{}, err
	}
	if !caller.IsStaff() {
		return userdir.Caller{}, apperr.Forbidden("only agents can manage articles")
	}
	return caller, nil
}

func normalizeTags(tags []string) ([]string, error) {
	seen := map[string]bool{}
	var out []string
	for _, t := range tags {
		t = strings.ToLower(strings.TrimSpace(t))
		if t == "" || seen[t] {
			continue
		}
		seen[t] = true
		out = append(out, t)
	}
	if len(out) > maxTags {
		return nil, apperr.Invalid("an article takes at most %d tags", maxTags)
	}
	return out, nil
}

func validate(title, body, category string) error {
	title = strings.TrimSpace(title)
	if title == "" || len(title) > maxTitleLength {
		return apperr.Invalid("title is required and at most %d characters", maxTitleLength)
	}
	if strings.TrimSpace(body) == "" || len(body) > maxBodyLength {
		return apperr.Invalid("body is required and at most %d characters", maxBodyLength)
	}
	if !domain.ValidCategory(category) {
		return apperr.Invalid("unknown category %q", category)
	}
	return nil
}

type CreateInput struct {
	Title    string
	Body     string
	Category string
	Tags     []string
}

func (s *Service) Create(ctx context.Context, in CreateInput) (domain.Article, error) {
	caller, err := s.staff(ctx)
	if err != nil {
		return domain.Article{}, err
	}
	if err := validate(in.Title, in.Body, in.Category); err != nil {
		return domain.Article{}, err
	}
	tags, err := normalizeTags(in.Tags)
	if err != nil {
		return domain.Article{}, err
	}
	id, err := s.repo.NextID(ctx)
	if err != nil {
		return domain.Article{}, err
	}
	now := s.clock.Now()
	article := domain.Article{
		ID:        id,
		Title:     strings.TrimSpace(in.Title),
		Body:      in.Body,
		Category:  in.Category,
		Tags:      tags,
		Status:    domain.StatusDraft,
		AuthorID:  caller.Sub,
		Version:   1,
		LastActor: caller.Sub,
		CreatedAt: now,
		UpdatedAt: now,
	}
	if err := s.repo.Create(ctx, article); err != nil {
		return domain.Article{}, err
	}
	return s.repo.Get(ctx, id)
}

type UpdateInput struct {
	ArticleID string
	Title     string
	Body      string
	Category  string
	Tags      []string
}

func (s *Service) Update(ctx context.Context, in UpdateInput) (domain.Article, error) {
	caller, err := s.staff(ctx)
	if err != nil {
		return domain.Article{}, err
	}
	article, err := s.repo.Get(ctx, in.ArticleID)
	if err != nil {
		return domain.Article{}, err
	}
	if article.Status == domain.StatusArchived {
		return domain.Article{}, apperr.Conflict("archived articles cannot be edited")
	}
	updated := article
	if in.Title != "" {
		updated.Title = strings.TrimSpace(in.Title)
	}
	if in.Body != "" {
		updated.Body = in.Body
	}
	if in.Category != "" {
		updated.Category = in.Category
	}
	if in.Tags != nil {
		if updated.Tags, err = normalizeTags(in.Tags); err != nil {
			return domain.Article{}, err
		}
	}
	if err := validate(updated.Title, updated.Body, updated.Category); err != nil {
		return domain.Article{}, err
	}
	return s.save(ctx, caller.Sub, article, updated)
}

func (s *Service) save(ctx context.Context, actor string, previous, updated domain.Article) (domain.Article, error) {
	updated.LastActor = actor
	updated.UpdatedAt = s.clock.Now()
	if err := s.repo.Save(ctx, previous, updated); err != nil {
		return domain.Article{}, err
	}
	return s.repo.Get(ctx, previous.ID)
}

func (s *Service) Publish(ctx context.Context, id string) (domain.Article, error) {
	caller, err := s.staff(ctx)
	if err != nil {
		return domain.Article{}, err
	}
	article, err := s.repo.Get(ctx, id)
	if err != nil {
		return domain.Article{}, err
	}
	if article.Status == domain.StatusPublished {
		return domain.Article{}, apperr.Conflict("article %s is already published", id)
	}
	updated := article
	updated.Status = domain.StatusPublished
	return s.save(ctx, caller.Sub, article, updated)
}

func (s *Service) Archive(ctx context.Context, id string) (domain.Article, error) {
	caller, err := s.staff(ctx)
	if err != nil {
		return domain.Article{}, err
	}
	article, err := s.repo.Get(ctx, id)
	if err != nil {
		return domain.Article{}, err
	}
	if article.Status == domain.StatusArchived {
		return domain.Article{}, apperr.Conflict("article %s is already archived", id)
	}
	updated := article
	updated.Status = domain.StatusArchived
	return s.save(ctx, caller.Sub, article, updated)
}

func (s *Service) visible(caller userdir.Caller, a domain.Article) bool {
	return caller.IsStaff() || a.Status == domain.StatusPublished
}

func (s *Service) Get(ctx context.Context, id string) (domain.Article, error) {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return domain.Article{}, err
	}
	article, err := s.repo.Get(ctx, id)
	if err != nil {
		return domain.Article{}, err
	}
	if !s.visible(caller, article) {
		return domain.Article{}, apperr.NotFound("article %s not found", id)
	}
	return article, nil
}

type Filter struct {
	Category string
	Status   domain.Status
	Tag      string
}

type Page struct {
	Articles  []domain.Article
	NextToken string
}

func (s *Service) List(ctx context.Context, f Filter, size int32, token string) (Page, error) {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return Page{}, err
	}
	all, err := s.repo.All(ctx)
	if err != nil {
		return Page{}, err
	}
	var rows []domain.Article
	for _, a := range all {
		switch {
		case !s.visible(caller, a):
		case f.Category != "" && a.Category != f.Category:
		case f.Status != "" && a.Status != f.Status:
		case f.Tag != "" && !a.HasTag(f.Tag):
		default:
			rows = append(rows, a)
		}
	}
	sort.Slice(rows, func(i, j int) bool {
		if !rows[i].UpdatedAt.Equal(rows[j].UpdatedAt) {
			return rows[i].UpdatedAt.After(rows[j].UpdatedAt)
		}
		return rows[i].ID < rows[j].ID
	})
	return paged(rows, size, token)
}

func paged(rows []domain.Article, size int32, token string) (Page, error) {
	items, next, err := pagination.Page(rows, size, token)
	if err != nil {
		return Page{}, err
	}
	return Page{Articles: items, NextToken: next}, nil
}

func (s *Service) Search(ctx context.Context, query string, size int32, token string) (Page, error) {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return Page{}, err
	}
	all, err := s.repo.All(ctx)
	if err != nil {
		return Page{}, err
	}
	var visible []domain.Article
	for _, a := range all {
		if s.visible(caller, a) {
			visible = append(visible, a)
		}
	}
	return paged(domain.Search(visible, query), size, token)
}

func (s *Service) Suggest(ctx context.Context, title, category string) ([]domain.Article, error) {
	if _, err := s.directory.Caller(ctx); err != nil {
		return nil, err
	}
	all, err := s.repo.All(ctx)
	if err != nil {
		return nil, err
	}
	return domain.Suggest(all, title, category), nil
}

func (s *Service) Rate(ctx context.Context, id string, helpful bool) (domain.Article, error) {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return domain.Article{}, err
	}
	article, err := s.repo.Get(ctx, id)
	if err != nil {
		return domain.Article{}, err
	}
	if article.Status != domain.StatusPublished {
		return domain.Article{}, apperr.NotFound("article %s not found", id)
	}
	if err := s.repo.Rate(ctx, id, caller.Sub, helpful, s.clock.Now()); err != nil {
		return domain.Article{}, err
	}
	return s.repo.Get(ctx, id)
}

func (s *Service) Tickets(ctx context.Context, id string) ([]string, error) {
	if _, err := s.staff(ctx); err != nil {
		return nil, err
	}
	if _, err := s.repo.Get(ctx, id); err != nil {
		return nil, err
	}
	links, err := s.repo.Tickets(ctx, id)
	if err != nil {
		return nil, err
	}
	ids := make([]string, 0, len(links))
	for _, l := range links {
		ids = append(ids, l.TicketID)
	}
	sort.Strings(ids)
	return ids, nil
}
