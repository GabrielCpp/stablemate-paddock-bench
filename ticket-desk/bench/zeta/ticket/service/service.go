package service

import (
	"context"
	"regexp"
	"strings"
	"time"

	"example.com/zeta/internal/apperr"
	"example.com/zeta/internal/auth"
	"example.com/zeta/internal/changes"
	"example.com/zeta/internal/clock"
	"example.com/zeta/internal/ids"
	dynamo "example.com/zeta/internal/store"
	"example.com/zeta/internal/userdir"
	"example.com/zeta/ticket/domain"
)

const (
	maxTitleLength       = 200
	maxDescriptionLength = 8000
	maxCommentLength     = 4000
)

type Repository interface {
	NextID(ctx context.Context) (string, error)
	Create(ctx context.Context, ticket domain.Ticket, comments []domain.Comment, history []domain.History) error
	Get(ctx context.Context, id string) (domain.Ticket, error)
	Save(ctx context.Context, previous, updated domain.Ticket, comments []domain.Comment, history []domain.History) error
	Comments(ctx context.Context, id string) ([]domain.Comment, error)
	History(ctx context.Context, id string) ([]domain.History, error)
	All(ctx context.Context) ([]domain.Ticket, error)
	ByCustomer(ctx context.Context, sub string) ([]domain.Ticket, error)
	ByAssignee(ctx context.Context, sub string) ([]domain.Ticket, error)
	ByTeam(ctx context.Context, team string) ([]domain.Ticket, error)
	ByStatus(ctx context.Context, status domain.Status) ([]domain.Ticket, error)
}

type Directory interface {
	Caller(ctx context.Context) (userdir.Caller, error)
	User(ctx context.Context, sub string) (userdir.Person, error)
}

type Assets interface {
	Check(ctx context.Context, assetID string) error
}

type Options struct {
	ReopenWindow time.Duration
}

type Service struct {
	repo      Repository
	directory Directory
	assets    Assets
	clock     clock.Clock
	ids       ids.Generator
	opts      Options
}

func New(repo Repository, directory Directory, assets Assets, clk clock.Clock, generator ids.Generator, opts Options) *Service {
	return &Service{repo: repo, directory: directory, assets: assets, clock: clk, ids: generator, opts: opts}
}

type CreateInput struct {
	Title         string
	Description   string
	Category      domain.Category
	Priority      domain.Priority
	OnBehalfOf    string
	AssetIDs      []string
	AttachmentIDs []string
	Tags          []string
}

func (s *Service) Create(ctx context.Context, in CreateInput) (domain.Ticket, error) {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return domain.Ticket{}, err
	}
	title := strings.TrimSpace(in.Title)
	switch {
	case title == "":
		return domain.Ticket{}, apperr.Invalid("title is required")
	case len(title) > maxTitleLength:
		return domain.Ticket{}, apperr.Invalid("title is longer than %d characters", maxTitleLength)
	case len(in.Description) > maxDescriptionLength:
		return domain.Ticket{}, apperr.Invalid("description is longer than %d characters", maxDescriptionLength)
	case in.Category == "":
		return domain.Ticket{}, apperr.Invalid("category is required")
	}
	priority := in.Priority
	if priority == "" {
		priority = domain.PriorityNormal
	}
	if !domain.CanChoosePriority(caller, priority) {
		return domain.Ticket{}, apperr.Forbidden("customers may choose low or normal priority")
	}
	customer := caller.Sub
	onBehalf := in.OnBehalfOf != "" && in.OnBehalfOf != caller.Sub
	if onBehalf {
		if !domain.CanCreateOnBehalf(caller) {
			return domain.Ticket{}, apperr.Forbidden("only agents create tickets on behalf of a customer")
		}
		if _, err := s.directory.User(ctx, in.OnBehalfOf); err != nil {
			return domain.Ticket{}, err
		}
		customer = in.OnBehalfOf
	}
	for _, assetID := range in.AssetIDs {
		if err := s.assets.Check(ctx, assetID); err != nil {
			return domain.Ticket{}, err
		}
	}
	id, err := s.repo.NextID(ctx)
	if err != nil {
		return domain.Ticket{}, err
	}
	now := s.clock.Now()
	ticket := domain.Ticket{
		ID:            id,
		Title:         title,
		Description:   in.Description,
		Category:      in.Category,
		Priority:      priority,
		Status:        domain.InitialStatus(caller, onBehalf, priority),
		CustomerID:    customer,
		Tags:          in.Tags,
		AssetIDs:      in.AssetIDs,
		AttachmentIDs: in.AttachmentIDs,
		LastActor:     caller.Sub,
		CreatedAt:     now,
		UpdatedAt:     now,
	}
	if ticket.Status == domain.StatusInProgress {
		ticket.AssigneeID = caller.Sub
		ticket.TeamID = caller.TeamID
	}
	if err := s.repo.Create(ctx, ticket, nil, nil); err != nil {
		return domain.Ticket{}, err
	}
	return s.repo.Get(ctx, id)
}

func (s *Service) Get(ctx context.Context, id string) (domain.Ticket, error) {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return domain.Ticket{}, err
	}
	return s.readable(ctx, caller, id)
}

func (s *Service) readable(ctx context.Context, caller userdir.Caller, id string) (domain.Ticket, error) {
	ticket, err := s.repo.Get(ctx, id)
	if err != nil {
		return domain.Ticket{}, err
	}
	if !domain.CanRead(caller, ticket) {
		return domain.Ticket{}, apperr.Forbidden("you cannot read ticket %s", id)
	}
	return ticket, nil
}

func (s *Service) staffTicket(ctx context.Context, id string) (userdir.Caller, domain.Ticket, error) {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return userdir.Caller{}, domain.Ticket{}, err
	}
	if !caller.IsStaff() {
		return userdir.Caller{}, domain.Ticket{}, apperr.Forbidden("this action is for agents")
	}
	ticket, err := s.repo.Get(ctx, id)
	return caller, ticket, err
}

type mutation struct {
	ticket   domain.Ticket
	comments []domain.Comment
	quiet    bool
}

func (s *Service) commit(ctx context.Context, actor string, previous domain.Ticket, m mutation) (domain.Ticket, error) {
	now := s.clock.Now()
	updated := m.ticket
	updated.UpdatedAt = now
	if m.quiet {
		updated.UpdatedAt = previous.UpdatedAt
	}
	updated.LastActor = actor
	if updated.Status == domain.StatusResolved && previous.Status != domain.StatusResolved {
		updated.ResolvedAt = &now
	}
	before, err := dynamo.Fields(previous)
	if err != nil {
		return domain.Ticket{}, err
	}
	after, err := dynamo.Fields(updated)
	if err != nil {
		return domain.Ticket{}, err
	}
	var history []domain.History
	for i, change := range changes.Diff(before, after, ignored) {
		history = append(history, domain.NewHistory(updated.ID, i, change.Field, change.From, change.To, actor, now))
	}
	if err := s.repo.Save(ctx, previous, updated, m.comments, history); err != nil {
		return domain.Ticket{}, err
	}
	return s.repo.Get(ctx, updated.ID)
}

func ignored(field string) bool {
	return dynamo.IsKeyField(field) || field == "sla" || field == "resolved_at"
}

type UpdateInput struct {
	TicketID    string
	Title       string
	Description string
	Category    domain.Category
	Priority    domain.Priority
	Tags        []string
	Fields      []string
}

func (s *Service) Update(ctx context.Context, in UpdateInput) (domain.Ticket, error) {
	caller, ticket, err := s.staffTicket(ctx, in.TicketID)
	if err != nil {
		return domain.Ticket{}, err
	}
	updated := ticket
	fields := in.Fields
	if len(fields) == 0 {
		fields = nonEmptyFields(in)
	}
	for _, field := range fields {
		switch field {
		case "title":
			title := strings.TrimSpace(in.Title)
			if title == "" || len(title) > maxTitleLength {
				return domain.Ticket{}, apperr.Invalid("title must be 1 to %d characters", maxTitleLength)
			}
			updated.Title = title
		case "description":
			if len(in.Description) > maxDescriptionLength {
				return domain.Ticket{}, apperr.Invalid("description is longer than %d characters", maxDescriptionLength)
			}
			updated.Description = in.Description
		case "category":
			if _, ok := domain.ParseCategory(string(in.Category)); !ok {
				return domain.Ticket{}, apperr.Invalid("category is required")
			}
			updated.Category = in.Category
		case "priority":
			if _, ok := domain.ParsePriority(string(in.Priority)); !ok {
				return domain.Ticket{}, apperr.Invalid("priority is required")
			}
			updated.Priority = in.Priority
		case "tags":
			updated.Tags = in.Tags
		default:
			return domain.Ticket{}, apperr.Invalid("field %q cannot be updated", field)
		}
	}
	return s.commit(ctx, caller.Sub, ticket, mutation{ticket: updated})
}

func nonEmptyFields(in UpdateInput) []string {
	var fields []string
	if in.Title != "" {
		fields = append(fields, "title")
	}
	if in.Description != "" {
		fields = append(fields, "description")
	}
	if in.Category != "" {
		fields = append(fields, "category")
	}
	if in.Priority != "" {
		fields = append(fields, "priority")
	}
	if len(in.Tags) > 0 {
		fields = append(fields, "tags")
	}
	return fields
}

type AssignInput struct {
	TicketID   string
	AssigneeID string
	TeamID     string
}

func (s *Service) Assign(ctx context.Context, in AssignInput) (domain.Ticket, error) {
	caller, ticket, err := s.staffTicket(ctx, in.TicketID)
	if err != nil {
		return domain.Ticket{}, err
	}
	if in.AssigneeID == "" && in.TeamID == "" {
		return domain.Ticket{}, apperr.Invalid("an assignee or a team is required")
	}
	if ticket.Status.Terminal() {
		return domain.Ticket{}, apperr.Conflict("ticket %s is %s", ticket.ID, ticket.Status)
	}
	updated := ticket
	if in.AssigneeID != "" {
		person, err := s.directory.User(ctx, in.AssigneeID)
		if err != nil {
			return domain.Ticket{}, err
		}
		if !person.Staff() {
			return domain.Ticket{}, apperr.Invalid("%s is not an agent", in.AssigneeID)
		}
		updated.AssigneeID = in.AssigneeID
		updated.TeamID = person.TeamID
	}
	if in.TeamID != "" {
		updated.TeamID = in.TeamID
	}
	if updated.Status == domain.StatusOpen {
		updated.Status = domain.StatusTriaged
	}
	return s.commit(ctx, caller.Sub, ticket, mutation{ticket: updated})
}

type TransitionInput struct {
	TicketID string
	To       domain.Status
	Comment  string
}

func (s *Service) Transition(ctx context.Context, in TransitionInput) (domain.Ticket, error) {
	caller, ticket, err := s.staffTicket(ctx, in.TicketID)
	if err != nil {
		return domain.Ticket{}, err
	}
	if !domain.CanTransition(ticket.Status, in.To) {
		return domain.Ticket{}, apperr.Conflict("cannot move ticket %s from %s to %s", ticket.ID, ticket.Status, in.To)
	}
	updated := ticket
	updated.Status = in.To
	m := mutation{ticket: updated}
	if text := strings.TrimSpace(in.Comment); text != "" {
		m.comments = append(m.comments, domain.NewComment(ticket.ID, s.ids.NewID(), caller.Sub, text, false, s.clock.Now()))
	}
	return s.commit(ctx, caller.Sub, ticket, m)
}

func (s *Service) Reopen(ctx context.Context, id string) (domain.Ticket, error) {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return domain.Ticket{}, err
	}
	ticket, err := s.readable(ctx, caller, id)
	if err != nil {
		return domain.Ticket{}, err
	}
	if !domain.CanReopenTicket(caller, ticket) {
		return domain.Ticket{}, apperr.Forbidden("only the customer reopens a ticket")
	}
	if !domain.CanReopen(ticket.Status, ticket.ResolvedAt, s.clock.Now(), s.opts.ReopenWindow) {
		return domain.Ticket{}, apperr.Conflict("ticket %s cannot be reopened", id)
	}
	updated := ticket
	updated.Status = domain.StatusOpen
	updated.ResolvedAt = nil
	return s.commit(ctx, caller.Sub, ticket, mutation{ticket: updated})
}

func (s *Service) Cancel(ctx context.Context, id, reason string) (domain.Ticket, error) {
	caller, ticket, err := s.staffTicket(ctx, id)
	if err != nil {
		return domain.Ticket{}, err
	}
	if !domain.CanCancel(ticket.Status) {
		return domain.Ticket{}, apperr.Conflict("ticket %s is already %s", ticket.ID, ticket.Status)
	}
	updated := ticket
	updated.Status = domain.StatusCancelled
	m := mutation{ticket: updated}
	if text := strings.TrimSpace(reason); text != "" {
		m.comments = append(m.comments, domain.NewComment(ticket.ID, s.ids.NewID(), caller.Sub, "Cancelled: "+text, true, s.clock.Now()))
	}
	return s.commit(ctx, caller.Sub, ticket, m)
}

type CommentInput struct {
	TicketID      string
	Body          string
	Internal      bool
	AttachmentIDs []string
}

var mentionPattern = regexp.MustCompile(`(?:^|\s)@([A-Za-z0-9._-]+)`)

func (s *Service) AddComment(ctx context.Context, in CommentInput) (domain.Comment, error) {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return domain.Comment{}, err
	}
	ticket, err := s.readable(ctx, caller, in.TicketID)
	if err != nil {
		return domain.Comment{}, err
	}
	if !domain.CanComment(caller, ticket) {
		return domain.Comment{}, apperr.Forbidden("you cannot comment on ticket %s", ticket.ID)
	}
	body := strings.TrimSpace(in.Body)
	switch {
	case body == "":
		return domain.Comment{}, apperr.Invalid("comment text is required")
	case len(body) > maxCommentLength:
		return domain.Comment{}, apperr.Invalid("comment is longer than %d characters", maxCommentLength)
	case in.Internal && !domain.CanPostInternal(caller):
		return domain.Comment{}, apperr.Forbidden("only agents write internal comments")
	case !domain.AcceptsComments(ticket.Status):
		return domain.Comment{}, apperr.Conflict("ticket %s is %s", ticket.ID, ticket.Status)
	}
	comment := domain.NewComment(ticket.ID, s.ids.NewID(), caller.Sub, body, in.Internal, s.clock.Now())
	comment.AttachmentIDs = in.AttachmentIDs
	comment.Mentions = s.mentions(ctx, body, caller.Sub)
	updated := ticket
	if !caller.IsStaff() && domain.ResumesOnCustomerReply(ticket.Status) {
		updated.Status = domain.StatusInProgress
	}
	if _, err := s.commit(ctx, caller.Sub, ticket, mutation{ticket: updated, comments: []domain.Comment{comment}}); err != nil {
		return domain.Comment{}, err
	}
	return comment, nil
}

func (s *Service) mentions(ctx context.Context, body, author string) []string {
	var subs []string
	for _, match := range mentionPattern.FindAllStringSubmatch(body, -1) {
		person, err := s.directory.User(ctx, match[1])
		if err != nil || person.Sub == author {
			continue
		}
		subs = domain.With(subs, person.Sub)
	}
	return subs
}

func (s *Service) Comments(ctx context.Context, id string) ([]domain.Comment, error) {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return nil, err
	}
	if _, err := s.readable(ctx, caller, id); err != nil {
		return nil, err
	}
	comments, err := s.repo.Comments(ctx, id)
	if err != nil {
		return nil, err
	}
	if domain.CanSeeInternal(caller) {
		return comments, nil
	}
	visible := comments[:0]
	for _, c := range comments {
		if !c.Internal {
			visible = append(visible, c)
		}
	}
	return visible, nil
}

func (s *Service) History(ctx context.Context, id string) ([]domain.History, error) {
	if _, _, err := s.staffTicket(ctx, id); err != nil {
		return nil, err
	}
	return s.repo.History(ctx, id)
}

func (s *Service) AddWatcher(ctx context.Context, id, user string) (domain.Ticket, error) {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return domain.Ticket{}, err
	}
	ticket, err := s.readable(ctx, caller, id)
	if err != nil {
		return domain.Ticket{}, err
	}
	if user == "" {
		user = caller.Sub
	}
	if !domain.CanManageWatcher(caller, ticket, user) {
		return domain.Ticket{}, apperr.Forbidden("you cannot change watchers on ticket %s", id)
	}
	if _, err := s.directory.User(ctx, user); err != nil {
		return domain.Ticket{}, err
	}
	updated := ticket
	updated.WatcherIDs = domain.With(ticket.WatcherIDs, user)
	return s.commit(ctx, caller.Sub, ticket, mutation{ticket: updated})
}

func (s *Service) RemoveWatcher(ctx context.Context, id, user string) (domain.Ticket, error) {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return domain.Ticket{}, err
	}
	ticket, err := s.readable(ctx, caller, id)
	if err != nil {
		return domain.Ticket{}, err
	}
	if user == "" {
		user = caller.Sub
	}
	if !domain.CanManageWatcher(caller, ticket, user) {
		return domain.Ticket{}, apperr.Forbidden("you cannot change watchers on ticket %s", id)
	}
	updated := ticket
	updated.WatcherIDs = domain.Without(ticket.WatcherIDs, user)
	return s.commit(ctx, caller.Sub, ticket, mutation{ticket: updated})
}

func (s *Service) LinkAsset(ctx context.Context, id, assetID string) (domain.Ticket, error) {
	caller, ticket, err := s.staffTicket(ctx, id)
	if err != nil {
		return domain.Ticket{}, err
	}
	if err := s.assets.Check(ctx, assetID); err != nil {
		return domain.Ticket{}, err
	}
	updated := ticket
	updated.AssetIDs = domain.With(ticket.AssetIDs, assetID)
	return s.commit(ctx, caller.Sub, ticket, mutation{ticket: updated})
}

func (s *Service) UnlinkAsset(ctx context.Context, id, assetID string) (domain.Ticket, error) {
	caller, ticket, err := s.staffTicket(ctx, id)
	if err != nil {
		return domain.Ticket{}, err
	}
	updated := ticket
	updated.AssetIDs = domain.Without(ticket.AssetIDs, assetID)
	return s.commit(ctx, caller.Sub, ticket, mutation{ticket: updated})
}

func (s *Service) LinkArticle(ctx context.Context, id, articleID string) (domain.Ticket, error) {
	caller, ticket, err := s.staffTicket(ctx, id)
	if err != nil {
		return domain.Ticket{}, err
	}
	if articleID == "" {
		return domain.Ticket{}, apperr.Invalid("article id is required")
	}
	updated := ticket
	updated.ArticleIDs = domain.With(ticket.ArticleIDs, articleID)
	return s.commit(ctx, caller.Sub, ticket, mutation{ticket: updated})
}

func (s *Service) SyncSla(ctx context.Context, id string, sla domain.Sla) (domain.Ticket, error) {
	claims, err := auth.Require(ctx)
	if err != nil {
		return domain.Ticket{}, err
	}
	if claims.Role != auth.RoleSystem {
		return domain.Ticket{}, apperr.Forbidden("only services sync SLA state")
	}
	ticket, err := s.repo.Get(ctx, id)
	if err != nil {
		return domain.Ticket{}, err
	}
	updated := ticket
	updated.Sla = sla
	return s.commit(ctx, claims.Sub, ticket, mutation{ticket: updated, quiet: true})
}

const AutoCloseActor = "svc:autoclose"

func (s *Service) AutoClose(ctx context.Context, after time.Duration) (int, error) {
	resolved, err := s.repo.ByStatus(ctx, domain.StatusResolved)
	if err != nil {
		return 0, err
	}
	cutoff := s.clock.Now().Add(-after)
	closed := 0
	for _, ticket := range resolved {
		since := ticket.UpdatedAt
		if ticket.ResolvedAt != nil {
			since = *ticket.ResolvedAt
		}
		if since.After(cutoff) {
			continue
		}
		updated := ticket
		updated.Status = domain.StatusClosed
		if _, err := s.commit(ctx, AutoCloseActor, ticket, mutation{ticket: updated}); err != nil {
			if apperr.Is(err, apperr.KindConflict) {
				continue
			}
			return closed, err
		}
		closed++
	}
	return closed, nil
}
