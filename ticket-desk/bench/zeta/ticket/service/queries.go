package service

import (
	"context"

	"example.com/zeta/internal/apperr"
	"example.com/zeta/internal/pagination"
	"example.com/zeta/ticket/domain"
)

type ListInput struct {
	Filter     domain.Filter
	Sort       domain.SortKey
	Descending bool
	PageSize   int32
	PageToken  string
}

type TicketPage struct {
	Tickets   []domain.Ticket
	NextToken string
	Total     int
}

func (s *Service) List(ctx context.Context, in ListInput) (TicketPage, error) {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return TicketPage{}, err
	}
	if !caller.IsStaff() {
		return TicketPage{}, apperr.Forbidden("this action is for agents")
	}
	candidates, err := s.candidates(ctx, in.Filter)
	if err != nil {
		return TicketPage{}, err
	}
	var matched []domain.Ticket
	for _, t := range candidates {
		if in.Filter.Matches(t) {
			matched = append(matched, t)
		}
	}
	key, descending := in.Sort, in.Descending
	if key == "" {
		key, descending = domain.SortUpdated, true
	}
	domain.Sort(matched, key, descending)
	return s.page(matched, in.PageSize, in.PageToken)
}

func (s *Service) candidates(ctx context.Context, f domain.Filter) ([]domain.Ticket, error) {
	switch {
	case f.CustomerID != "":
		return s.repo.ByCustomer(ctx, f.CustomerID)
	case f.AssigneeID != "":
		return s.repo.ByAssignee(ctx, f.AssigneeID)
	case f.TeamID != "":
		return s.repo.ByTeam(ctx, f.TeamID)
	case len(f.Statuses) == 1:
		return s.repo.ByStatus(ctx, f.Statuses[0])
	}
	return s.repo.All(ctx)
}

func (s *Service) ListMine(ctx context.Context, size int32, token string) (TicketPage, error) {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return TicketPage{}, err
	}
	tickets, err := s.repo.ByCustomer(ctx, caller.Sub)
	if err != nil {
		return TicketPage{}, err
	}
	domain.MineFirst(tickets)
	return s.page(tickets, size, token)
}

func (s *Service) Search(ctx context.Context, query string, size int32, token string) (TicketPage, error) {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return TicketPage{}, err
	}
	if !caller.IsStaff() {
		return TicketPage{}, apperr.Forbidden("this action is for agents")
	}
	if query == "" {
		return TicketPage{}, apperr.Invalid("query is required")
	}
	all, err := s.repo.All(ctx)
	if err != nil {
		return TicketPage{}, err
	}
	return s.page(domain.RankSearch(all, query), size, token)
}

func (s *Service) page(tickets []domain.Ticket, size int32, token string) (TicketPage, error) {
	page, next, err := pagination.Page(tickets, size, token)
	if err != nil {
		return TicketPage{}, err
	}
	return TicketPage{Tickets: page, NextToken: next, Total: len(tickets)}, nil
}

func (s *Service) QueueSummary(ctx context.Context) (domain.Summary, error) {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return domain.Summary{}, err
	}
	if !caller.IsStaff() {
		return domain.Summary{}, apperr.Forbidden("this action is for agents")
	}
	all, err := s.repo.All(ctx)
	if err != nil {
		return domain.Summary{}, err
	}
	return domain.Summarize(all, s.clock.Now()), nil
}
