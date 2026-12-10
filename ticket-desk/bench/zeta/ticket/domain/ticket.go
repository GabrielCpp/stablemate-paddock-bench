package domain

import (
	"strconv"
	"strings"
	"time"

	"example.com/zeta/internal/store"
)

type Status string

const (
	StatusOpen            Status = "open"
	StatusTriaged         Status = "triaged"
	StatusInProgress      Status = "in_progress"
	StatusPendingCustomer Status = "pending_customer"
	StatusResolved        Status = "resolved"
	StatusClosed          Status = "closed"
	StatusCancelled       Status = "cancelled"
)

func Statuses() []Status {
	return []Status{StatusOpen, StatusTriaged, StatusInProgress, StatusPendingCustomer, StatusResolved, StatusClosed, StatusCancelled}
}

func (s Status) Terminal() bool {
	return s == StatusClosed || s == StatusCancelled
}

type Category string

const (
	CategoryHardware Category = "hardware"
	CategorySoftware Category = "software"
	CategoryAccess   Category = "access"
	CategoryNetwork  Category = "network"
	CategoryOther    Category = "other"
)

func Categories() []Category {
	return []Category{CategoryHardware, CategorySoftware, CategoryAccess, CategoryNetwork, CategoryOther}
}

type Priority string

const (
	PriorityLow    Priority = "low"
	PriorityNormal Priority = "normal"
	PriorityHigh   Priority = "high"
	PriorityCritical Priority = "critical"
)

func Priorities() []Priority {
	return []Priority{PriorityLow, PriorityNormal, PriorityHigh, PriorityCritical}
}

func (p Priority) Rank() int {
	for i, candidate := range Priorities() {
		if candidate == p {
			return i + 1
		}
	}
	return 0
}

func (p Priority) Raised() Priority {
	rank := p.Rank()
	if rank == 0 || rank >= len(Priorities()) {
		return p
	}
	return Priorities()[rank]
}

func ParseStatus(raw string) (Status, bool) {
	for _, s := range Statuses() {
		if string(s) == raw {
			return s, true
		}
	}
	return "", false
}

func ParseCategory(raw string) (Category, bool) {
	for _, c := range Categories() {
		if string(c) == raw {
			return c, true
		}
	}
	return "", false
}

func ParsePriority(raw string) (Priority, bool) {
	for _, p := range Priorities() {
		if string(p) == raw {
			return p, true
		}
	}
	return "", false
}

type Sla struct {
	ResponseDue        *time.Time `dynamodbav:"response_due,omitempty"`
	ResolutionDue      *time.Time `dynamodbav:"resolution_due,omitempty"`
	ResponseBreached   bool       `dynamodbav:"response_breached"`
	ResolutionBreached bool       `dynamodbav:"resolution_breached"`
	Paused             bool       `dynamodbav:"paused"`
}

type Ticket struct {
	PK          string `dynamodbav:"pk"`
	SK          string `dynamodbav:"sk"`
	CustomerPK  string `dynamodbav:"customer_pk"`
	CustomerSK  string `dynamodbav:"customer_sk"`
	StatusPK    string `dynamodbav:"status_pk"`
	StatusSK    string `dynamodbav:"status_sk"`
	AssigneePK  string `dynamodbav:"assignee_pk,omitempty"`
	AssigneeSK  string `dynamodbav:"assignee_sk,omitempty"`
	TeamPK      string `dynamodbav:"team_pk,omitempty"`
	TeamSK      string `dynamodbav:"team_sk,omitempty"`
	ID          string `dynamodbav:"id"`
	Title       string `dynamodbav:"title"`
	Description string `dynamodbav:"description"`

	Category   Category `dynamodbav:"category"`
	Priority   Priority `dynamodbav:"priority"`
	Status     Status   `dynamodbav:"status"`
	CustomerID string   `dynamodbav:"customer_id"`
	AssigneeID string   `dynamodbav:"assignee_id,omitempty"`
	TeamID     string   `dynamodbav:"team_id,omitempty"`

	Tags          []string `dynamodbav:"tags,omitempty"`
	WatcherIDs    []string `dynamodbav:"watcher_ids,omitempty"`
	AssetIDs      []string `dynamodbav:"asset_ids,omitempty"`
	ArticleIDs    []string `dynamodbav:"article_ids,omitempty"`
	AttachmentIDs []string `dynamodbav:"attachment_ids,omitempty"`

	Sla        Sla        `dynamodbav:"sla"`
	ResolvedAt *time.Time `dynamodbav:"resolved_at,omitempty"`
	Version    int64      `dynamodbav:"version"`
	LastActor  string     `dynamodbav:"last_actor"`
	CreatedAt  time.Time  `dynamodbav:"created_at"`
	UpdatedAt  time.Time  `dynamodbav:"updated_at"`
}

const (
	MetaSK        = "META"
	CommentPrefix = "COMMENT#"
	HistoryPrefix = "HISTORY#"
)

func TicketPK(id string) string {
	return "TICKET#" + id
}

func (t *Ticket) Reindex() {
	t.PK = TicketPK(t.ID)
	t.SK = MetaSK
	updated := store.TimeKey(t.UpdatedAt)
	t.CustomerPK, t.CustomerSK = "CUSTOMER#"+t.CustomerID, updated
	t.StatusPK, t.StatusSK = "STATUS#"+string(t.Status), updated
	t.AssigneePK, t.AssigneeSK = "", ""
	if t.AssigneeID != "" {
		t.AssigneePK, t.AssigneeSK = "ASSIGNEE#"+t.AssigneeID, updated
	}
	t.TeamPK, t.TeamSK = "", ""
	if t.TeamID != "" {
		t.TeamPK, t.TeamSK = "TEAM#"+t.TeamID, updated
	}
}

func (t Ticket) IsWatcher(sub string) bool {
	return contains(t.WatcherIDs, sub)
}

func (t Ticket) HasTag(tag string) bool {
	return contains(t.Tags, tag)
}

func (t Ticket) Matches(query string) bool {
	q := strings.ToLower(strings.TrimSpace(query))
	if q == "" {
		return true
	}
	if strings.HasPrefix(strings.ToLower(t.ID), q) {
		return true
	}
	if strings.Contains(strings.ToLower(t.Title), q) || strings.Contains(strings.ToLower(t.Description), q) {
		return true
	}
	for _, tag := range t.Tags {
		if strings.Contains(strings.ToLower(tag), q) {
			return true
		}
	}
	return false
}

func contains(list []string, value string) bool {
	for _, item := range list {
		if item == value {
			return true
		}
	}
	return false
}

func Without(list []string, value string) []string {
	var out []string
	for _, item := range list {
		if item != value {
			out = append(out, item)
		}
	}
	return out
}

func With(list []string, value string) []string {
	if contains(list, value) {
		return list
	}
	return append(append([]string(nil), list...), value)
}

type Comment struct {
	PK            string    `dynamodbav:"pk"`
	SK            string    `dynamodbav:"sk"`
	ID            string    `dynamodbav:"id"`
	TicketID      string    `dynamodbav:"ticket_id"`
	AuthorID      string    `dynamodbav:"author_id"`
	Body          string    `dynamodbav:"body"`
	Internal      bool      `dynamodbav:"internal"`
	AttachmentIDs []string  `dynamodbav:"attachment_ids,omitempty"`
	Mentions      []string  `dynamodbav:"mentions,omitempty"`
	LastActor     string    `dynamodbav:"last_actor"`
	CreatedAt     time.Time `dynamodbav:"created_at"`
}

func NewComment(ticketID, id, author, body string, internal bool, at time.Time) Comment {
	return Comment{
		PK:        TicketPK(ticketID),
		SK:        CommentPrefix + store.TimeKey(at) + "#" + id,
		ID:        id,
		TicketID:  ticketID,
		AuthorID:  author,
		Body:      body,
		Internal:  internal,
		LastActor: author,
		CreatedAt: at,
	}
}

type History struct {
	PK       string    `dynamodbav:"pk"`
	SK       string    `dynamodbav:"sk"`
	ID       string    `dynamodbav:"id"`
	TicketID string    `dynamodbav:"ticket_id"`
	Field    string    `dynamodbav:"field"`
	From     string    `dynamodbav:"from"`
	To       string    `dynamodbav:"to"`
	ActorID  string    `dynamodbav:"actor_id"`
	At       time.Time `dynamodbav:"at"`
}

func NewHistory(ticketID string, n int, field, from, to, actor string, at time.Time) History {
	key := store.TimeKey(at) + "#" + strconv.Itoa(n)
	return History{
		PK:       TicketPK(ticketID),
		SK:       HistoryPrefix + key,
		ID:       key,
		TicketID: ticketID,
		Field:    field,
		From:     from,
		To:       to,
		ActorID:  actor,
		At:       at,
	}
}
