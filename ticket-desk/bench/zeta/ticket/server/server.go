package server

import (
	"context"

	"google.golang.org/grpc"

	ticketv1 "example.com/zeta/gen/go/ticket/v1"
	"example.com/zeta/internal/apperr"
	"example.com/zeta/internal/pagination"
	"example.com/zeta/ticket/domain"
	"example.com/zeta/ticket/service"
)

type Names interface {
	Name(ctx context.Context, sub string) string
}

type Server struct {
	ticketv1.UnimplementedTicketServiceServer
	tickets *service.Service
	names   Names
}

func New(tickets *service.Service, names Names) *Server {
	return &Server{tickets: tickets, names: names}
}

func (s *Server) Register(registrar grpc.ServiceRegistrar) {
	ticketv1.RegisterTicketServiceServer(registrar, s)
}

func (s *Server) CreateTicket(ctx context.Context, req *ticketv1.CreateTicketRequest) (*ticketv1.Ticket, error) {
	category, err := categoryFromProto(req.GetCategory())
	if err != nil {
		return nil, err
	}
	priority, err := priorityFromProto(req.GetPriority())
	if err != nil {
		return nil, err
	}
	ticket, err := s.tickets.Create(ctx, service.CreateInput{
		Title:         req.GetTitle(),
		Description:   req.GetDescription(),
		Category:      category,
		Priority:      priority,
		OnBehalfOf:    req.GetOnBehalfOf(),
		AssetIDs:      req.GetAssetIds(),
		AttachmentIDs: req.GetAttachmentIds(),
		Tags:          req.GetTags(),
	})
	if err != nil {
		return nil, err
	}
	return ticketToProto(ticket), nil
}

func (s *Server) GetTicket(ctx context.Context, req *ticketv1.GetTicketRequest) (*ticketv1.GetTicketResponse, error) {
	ticket, err := s.tickets.Get(ctx, req.GetTicketId())
	if err != nil {
		return nil, err
	}
	resp := &ticketv1.GetTicketResponse{
		Ticket:   ticketToProto(ticket),
		Customer: s.party(ctx, ticket.CustomerID),
	}
	if ticket.AssigneeID != "" {
		resp.Assignee = s.party(ctx, ticket.AssigneeID)
	}
	for _, watcher := range ticket.WatcherIDs {
		resp.Watchers = append(resp.Watchers, s.party(ctx, watcher))
	}
	return resp, nil
}

func (s *Server) party(ctx context.Context, sub string) *ticketv1.Party {
	return &ticketv1.Party{Sub: sub, Name: s.names.Name(ctx, sub)}
}

func (s *Server) ListTickets(ctx context.Context, req *ticketv1.ListTicketsRequest) (*ticketv1.ListTicketsResponse, error) {
	filter := domain.Filter{
		AssigneeID:    req.GetAssigneeId(),
		TeamID:        req.GetTeamId(),
		Tag:           req.GetTag(),
		CustomerID:    req.GetCustomerId(),
		CreatedAfter:  unstamp(req.GetCreatedAfter()),
		CreatedBefore: unstamp(req.GetCreatedBefore()),
	}
	for _, status := range req.GetStatuses() {
		parsed, err := statusFromProto(status)
		if err != nil {
			return nil, err
		}
		filter.Statuses = append(filter.Statuses, parsed)
	}
	var err error
	if filter.Category, err = categoryFromProto(req.GetCategory()); err != nil {
		return nil, err
	}
	if filter.Priority, err = priorityFromProto(req.GetPriority()); err != nil {
		return nil, err
	}
	page, err := s.tickets.List(ctx, service.ListInput{
		Filter:     filter,
		Sort:       sortFromProto(req.GetSort()),
		Descending: req.GetDescending(),
		PageSize:   req.GetPageSize(),
		PageToken:  req.GetPageToken(),
	})
	return listResponse(page, err)
}

func listResponse(page service.TicketPage, err error) (*ticketv1.ListTicketsResponse, error) {
	if err != nil {
		return nil, err
	}
	return &ticketv1.ListTicketsResponse{
		Tickets:       ticketsToProto(page.Tickets),
		NextPageToken: page.NextToken,
		Total:         int32(page.Total),
	}, nil
}

func (s *Server) ListMyTickets(ctx context.Context, req *ticketv1.ListMyTicketsRequest) (*ticketv1.ListTicketsResponse, error) {
	return listResponse(s.tickets.ListMine(ctx, req.GetPageSize(), req.GetPageToken()))
}

func (s *Server) SearchTickets(ctx context.Context, req *ticketv1.SearchTicketsRequest) (*ticketv1.ListTicketsResponse, error) {
	return listResponse(s.tickets.Search(ctx, req.GetQuery(), req.GetPageSize(), req.GetPageToken()))
}

func (s *Server) UpdateTicket(ctx context.Context, req *ticketv1.UpdateTicketRequest) (*ticketv1.Ticket, error) {
	category, err := categoryFromProto(req.GetCategory())
	if err != nil {
		return nil, err
	}
	priority, err := priorityFromProto(req.GetPriority())
	if err != nil {
		return nil, err
	}
	var fields []string
	if mask := req.GetUpdateMask(); mask != nil {
		fields = mask.GetPaths()
		if len(fields) == 0 {
			return nil, apperr.Invalid("update_mask lists no fields")
		}
	}
	ticket, err := s.tickets.Update(ctx, service.UpdateInput{
		TicketID:    req.GetTicketId(),
		Title:       req.GetTitle(),
		Description: req.GetDescription(),
		Category:    category,
		Priority:    priority,
		Tags:        req.GetTags(),
		Fields:      fields,
	})
	return ticketResult(ticket, err)
}

func ticketResult(ticket domain.Ticket, err error) (*ticketv1.Ticket, error) {
	if err != nil {
		return nil, err
	}
	return ticketToProto(ticket), nil
}

func (s *Server) AssignTicket(ctx context.Context, req *ticketv1.AssignTicketRequest) (*ticketv1.Ticket, error) {
	return ticketResult(s.tickets.Assign(ctx, service.AssignInput{
		TicketID:   req.GetTicketId(),
		AssigneeID: req.GetAssigneeId(),
		TeamID:     req.GetTeamId(),
	}))
}

func (s *Server) TransitionTicket(ctx context.Context, req *ticketv1.TransitionTicketRequest) (*ticketv1.Ticket, error) {
	to, err := statusFromProto(req.GetToStatus())
	if err != nil {
		return nil, err
	}
	return ticketResult(s.tickets.Transition(ctx, service.TransitionInput{
		TicketID: req.GetTicketId(),
		To:       to,
		Comment:  req.GetComment(),
	}))
}

func (s *Server) ReopenTicket(ctx context.Context, req *ticketv1.ReopenTicketRequest) (*ticketv1.Ticket, error) {
	return ticketResult(s.tickets.Reopen(ctx, req.GetTicketId()))
}

func (s *Server) CancelTicket(ctx context.Context, req *ticketv1.CancelTicketRequest) (*ticketv1.Ticket, error) {
	return ticketResult(s.tickets.Cancel(ctx, req.GetTicketId(), req.GetReason()))
}

func (s *Server) AddComment(ctx context.Context, req *ticketv1.AddCommentRequest) (*ticketv1.Comment, error) {
	comment, err := s.tickets.AddComment(ctx, service.CommentInput{
		TicketID:      req.GetTicketId(),
		Body:          req.GetBody(),
		Internal:      req.GetInternal(),
		AttachmentIDs: req.GetAttachmentIds(),
	})
	if err != nil {
		return nil, err
	}
	return commentToProto(comment), nil
}

func (s *Server) ListComments(ctx context.Context, req *ticketv1.ListCommentsRequest) (*ticketv1.ListCommentsResponse, error) {
	comments, err := s.tickets.Comments(ctx, req.GetTicketId())
	if err != nil {
		return nil, err
	}
	page, next, err := pagination.Page(comments, req.GetPageSize(), req.GetPageToken())
	if err != nil {
		return nil, err
	}
	resp := &ticketv1.ListCommentsResponse{NextPageToken: next}
	for _, c := range page {
		resp.Comments = append(resp.Comments, commentToProto(c))
	}
	return resp, nil
}

func (s *Server) ListHistory(ctx context.Context, req *ticketv1.ListHistoryRequest) (*ticketv1.ListHistoryResponse, error) {
	entries, err := s.tickets.History(ctx, req.GetTicketId())
	if err != nil {
		return nil, err
	}
	page, next, err := pagination.Page(entries, req.GetPageSize(), req.GetPageToken())
	if err != nil {
		return nil, err
	}
	resp := &ticketv1.ListHistoryResponse{NextPageToken: next}
	for _, h := range page {
		resp.Entries = append(resp.Entries, historyToProto(h))
	}
	return resp, nil
}

func (s *Server) AddWatcher(ctx context.Context, req *ticketv1.WatcherRequest) (*ticketv1.Ticket, error) {
	return ticketResult(s.tickets.AddWatcher(ctx, req.GetTicketId(), req.GetUserId()))
}

func (s *Server) RemoveWatcher(ctx context.Context, req *ticketv1.WatcherRequest) (*ticketv1.Ticket, error) {
	return ticketResult(s.tickets.RemoveWatcher(ctx, req.GetTicketId(), req.GetUserId()))
}

func (s *Server) LinkAsset(ctx context.Context, req *ticketv1.LinkAssetRequest) (*ticketv1.Ticket, error) {
	return ticketResult(s.tickets.LinkAsset(ctx, req.GetTicketId(), req.GetAssetId()))
}

func (s *Server) UnlinkAsset(ctx context.Context, req *ticketv1.LinkAssetRequest) (*ticketv1.Ticket, error) {
	return ticketResult(s.tickets.UnlinkAsset(ctx, req.GetTicketId(), req.GetAssetId()))
}

func (s *Server) LinkArticle(ctx context.Context, req *ticketv1.LinkArticleRequest) (*ticketv1.Ticket, error) {
	return ticketResult(s.tickets.LinkArticle(ctx, req.GetTicketId(), req.GetArticleId()))
}

func (s *Server) GetQueueSummary(ctx context.Context, _ *ticketv1.GetQueueSummaryRequest) (*ticketv1.QueueSummary, error) {
	summary, err := s.tickets.QueueSummary(ctx)
	if err != nil {
		return nil, err
	}
	return &ticketv1.QueueSummary{
		Total:                int32(summary.Total),
		ByStatus:             counts(summary.ByStatus),
		ByCategory:           counts(summary.ByCategory),
		ByPriority:           counts(summary.ByPriority),
		ByTeam:               counts(summary.ByTeam),
		OldestOpenAgeSeconds: int64(summary.OldestOpenAge.Seconds()),
	}, nil
}

func counts(in map[string]int) map[string]int32 {
	out := make(map[string]int32, len(in))
	for k, v := range in {
		out[k] = int32(v)
	}
	return out
}

func (s *Server) SyncSla(ctx context.Context, req *ticketv1.SyncSlaRequest) (*ticketv1.Ticket, error) {
	return ticketResult(s.tickets.SyncSla(ctx, req.GetTicketId(), slaFromProto(req.GetSla())))
}
