package server

import (
	"time"

	"google.golang.org/protobuf/types/known/timestamppb"

	ticketv1 "example.com/zeta/gen/go/ticket/v1"
	"example.com/zeta/internal/apperr"
	"example.com/zeta/ticket/domain"
)

var statusToProto = map[domain.Status]ticketv1.TicketStatus{
	domain.StatusOpen:            ticketv1.TicketStatus_TICKET_STATUS_OPEN,
	domain.StatusTriaged:         ticketv1.TicketStatus_TICKET_STATUS_TRIAGED,
	domain.StatusInProgress:      ticketv1.TicketStatus_TICKET_STATUS_IN_PROGRESS,
	domain.StatusPendingCustomer: ticketv1.TicketStatus_TICKET_STATUS_PENDING_CUSTOMER,
	domain.StatusResolved:        ticketv1.TicketStatus_TICKET_STATUS_RESOLVED,
	domain.StatusClosed:          ticketv1.TicketStatus_TICKET_STATUS_CLOSED,
	domain.StatusCancelled:       ticketv1.TicketStatus_TICKET_STATUS_CANCELLED,
}

var categoryToProto = map[domain.Category]ticketv1.TicketCategory{
	domain.CategoryHardware: ticketv1.TicketCategory_TICKET_CATEGORY_HARDWARE,
	domain.CategorySoftware: ticketv1.TicketCategory_TICKET_CATEGORY_SOFTWARE,
	domain.CategoryAccess:   ticketv1.TicketCategory_TICKET_CATEGORY_ACCESS,
	domain.CategoryNetwork:  ticketv1.TicketCategory_TICKET_CATEGORY_NETWORK,
	domain.CategoryOther:    ticketv1.TicketCategory_TICKET_CATEGORY_OTHER,
}

var priorityToProto = map[domain.Priority]ticketv1.TicketPriority{
	domain.PriorityLow:    ticketv1.TicketPriority_TICKET_PRIORITY_LOW,
	domain.PriorityNormal: ticketv1.TicketPriority_TICKET_PRIORITY_NORMAL,
	domain.PriorityHigh:   ticketv1.TicketPriority_TICKET_PRIORITY_HIGH,
	domain.PriorityCritical: ticketv1.TicketPriority_TICKET_PRIORITY_CRITICAL,
}

func statusFromProto(v ticketv1.TicketStatus) (domain.Status, error) {
	for k, p := range statusToProto {
		if p == v {
			return k, nil
		}
	}
	return "", apperr.Invalid("status is required")
}

func optionalStatus(v ticketv1.TicketStatus) (domain.Status, error) {
	if v == ticketv1.TicketStatus_TICKET_STATUS_UNSPECIFIED {
		return "", nil
	}
	return statusFromProto(v)
}

func categoryFromProto(v ticketv1.TicketCategory) (domain.Category, error) {
	if v == ticketv1.TicketCategory_TICKET_CATEGORY_UNSPECIFIED {
		return "", nil
	}
	for k, p := range categoryToProto {
		if p == v {
			return k, nil
		}
	}
	return "", apperr.Invalid("unknown category")
}

func priorityFromProto(v ticketv1.TicketPriority) (domain.Priority, error) {
	if v == ticketv1.TicketPriority_TICKET_PRIORITY_UNSPECIFIED {
		return "", nil
	}
	for k, p := range priorityToProto {
		if p == v {
			return k, nil
		}
	}
	return "", apperr.Invalid("unknown priority")
}

func sortFromProto(v ticketv1.TicketSort) domain.SortKey {
	switch v {
	case ticketv1.TicketSort_TICKET_SORT_CREATED:
		return domain.SortCreated
	case ticketv1.TicketSort_TICKET_SORT_UPDATED:
		return domain.SortUpdated
	case ticketv1.TicketSort_TICKET_SORT_PRIORITY:
		return domain.SortPriority
	case ticketv1.TicketSort_TICKET_SORT_SLA_DUE:
		return domain.SortSlaDue
	}
	return ""
}

func stamp(t *time.Time) *timestamppb.Timestamp {
	if t == nil {
		return nil
	}
	return timestamppb.New(*t)
}

func unstamp(ts *timestamppb.Timestamp) *time.Time {
	if ts == nil {
		return nil
	}
	t := ts.AsTime()
	return &t
}

func slaToProto(s domain.Sla) *ticketv1.SlaState {
	return &ticketv1.SlaState{
		ResponseDue:        stamp(s.ResponseDue),
		ResolutionDue:      stamp(s.ResolutionDue),
		ResponseBreached:   s.ResponseBreached,
		ResolutionBreached: s.ResolutionBreached,
		Paused:             s.Paused,
	}
}

func slaFromProto(s *ticketv1.SlaState) domain.Sla {
	return domain.Sla{
		ResponseDue:        unstamp(s.GetResponseDue()),
		ResolutionDue:      unstamp(s.GetResolutionDue()),
		ResponseBreached:   s.GetResponseBreached(),
		ResolutionBreached: s.GetResolutionBreached(),
		Paused:             s.GetPaused(),
	}
}

func ticketToProto(t domain.Ticket) *ticketv1.Ticket {
	return &ticketv1.Ticket{
		Id:            t.ID,
		Title:         t.Title,
		Description:   t.Description,
		Category:      categoryToProto[t.Category],
		Priority:      priorityToProto[t.Priority],
		Status:        statusToProto[t.Status],
		CustomerId:    t.CustomerID,
		AssigneeId:    t.AssigneeID,
		TeamId:        t.TeamID,
		Tags:          t.Tags,
		WatcherIds:    t.WatcherIDs,
		AssetIds:      t.AssetIDs,
		ArticleIds:    t.ArticleIDs,
		AttachmentIds: t.AttachmentIDs,
		Sla:           slaToProto(t.Sla),
		CreatedAt:     timestamppb.New(t.CreatedAt),
		UpdatedAt:     timestamppb.New(t.UpdatedAt),
	}
}

func ticketsToProto(tickets []domain.Ticket) []*ticketv1.Ticket {
	out := make([]*ticketv1.Ticket, 0, len(tickets))
	for _, t := range tickets {
		out = append(out, ticketToProto(t))
	}
	return out
}

func commentToProto(c domain.Comment) *ticketv1.Comment {
	return &ticketv1.Comment{
		Id:            c.ID,
		TicketId:      c.TicketID,
		AuthorId:      c.AuthorID,
		Body:          c.Body,
		Internal:      c.Internal,
		AttachmentIds: c.AttachmentIDs,
		Mentions:      c.Mentions,
		CreatedAt:     timestamppb.New(c.CreatedAt),
	}
}

func historyToProto(h domain.History) *ticketv1.HistoryEntry {
	return &ticketv1.HistoryEntry{
		Id:       h.ID,
		TicketId: h.TicketID,
		Field:    h.Field,
		From:     h.From,
		To:       h.To,
		ActorId:  h.ActorID,
		At:       timestamppb.New(h.At),
	}
}
