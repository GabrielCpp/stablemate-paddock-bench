package service

import (
	"context"
	"sort"

	"google.golang.org/protobuf/types/known/timestamppb"

	assetv1 "example.com/zeta/gen/go/asset/v1"
	attachmentv1 "example.com/zeta/gen/go/attachment/v1"
	knowledgev1 "example.com/zeta/gen/go/knowledge/v1"
	mobilev1 "example.com/zeta/gen/go/mobilegateway/v1"
	notificationsv1 "example.com/zeta/gen/go/notifications/v1"
	slav1 "example.com/zeta/gen/go/sla/v1"
	ticketv1 "example.com/zeta/gen/go/ticket/v1"
	userv1 "example.com/zeta/gen/go/user/v1"
	"example.com/zeta/internal/apperr"
	"example.com/zeta/internal/auth"
	"example.com/zeta/mobile-gateway/domain"
)

const (
	homeTickets  = 5
	homeArticles = 3
	pageSize     = 20
)

type Clients struct {
	Tickets       ticketv1.TicketServiceClient
	Users         userv1.UserServiceClient
	Notifications notificationsv1.NotificationsServiceClient
	Assets        assetv1.AssetServiceClient
	Sla           slav1.SlaServiceClient
	Knowledge     knowledgev1.KnowledgeServiceClient
	Attachments   attachmentv1.AttachmentServiceClient
}

type Service struct {
	c Clients
}

func New(c Clients) *Service {
	return &Service{c: c}
}

func caller(ctx context.Context) (auth.Claims, error) {
	claims, ok := auth.FromContext(ctx)
	if !ok {
		return claims, apperr.Unauthenticated("sign in first")
	}
	return claims, nil
}

func ts(t *timestamppb.Timestamp) *timestamppb.Timestamp {
	if t == nil || (t.Seconds == 0 && t.Nanos == 0) {
		return nil
	}
	return t
}

func statusOf(t *ticketv1.Ticket) string {
	return domain.EnumName(t.GetStatus().String(), "TICKET_STATUS_")
}

func (s *Service) summary(ctx context.Context, t *ticketv1.Ticket) *mobilev1.TicketSummary {
	st := statusOf(t)
	out := &mobilev1.TicketSummary{
		Id:          t.GetId(),
		Title:       t.GetTitle(),
		Status:      st,
		StatusLabel: domain.StatusLabel(st),
		Priority:    domain.EnumName(t.GetPriority().String(), "TICKET_PRIORITY_"),
		Category:    domain.EnumName(t.GetCategory().String(), "TICKET_CATEGORY_"),
		UpdatedAt:   t.GetUpdatedAt(),
		SlaDue:      ts(t.GetSla().GetResolutionDue()),
	}
	out.SlaBreached = t.GetSla().GetResolutionBreached() || t.GetSla().GetResponseBreached()
	if sla, err := s.c.Sla.GetTicketSla(ctx, &slav1.GetTicketSlaRequest{TicketId: t.GetId()}); err == nil {
		out.SlaDue = ts(sla.GetResolution().GetDue())
		out.SlaBreached = sla.GetResolution().GetBreached() || sla.GetResponse().GetBreached()
	}
	return out
}

func articleSummary(a *knowledgev1.Article) *mobilev1.ArticleSummary {
	return &mobilev1.ArticleSummary{
		Id:        a.GetId(),
		Title:     a.GetTitle(),
		Category:  a.GetCategory(),
		Helpful:   a.GetHelpful(),
		UpdatedAt: a.GetUpdatedAt(),
	}
}

func (s *Service) GetHome(ctx context.Context, _ *mobilev1.GetHomeRequest) (*mobilev1.GetHomeResponse, error) {
	me, err := caller(ctx)
	if err != nil {
		return nil, err
	}
	out := &mobilev1.GetHomeResponse{DisplayName: me.Name}
	user, err := s.c.Users.GetMe(ctx, &userv1.GetMeRequest{})
	if err != nil {
		return nil, err
	}
	out.DisplayName = user.GetName()
	tickets, err := s.c.Tickets.ListMyTickets(ctx, &ticketv1.ListMyTicketsRequest{PageSize: pageSize})
	if err != nil {
		return nil, err
	}
	for _, t := range tickets.GetTickets() {
		if len(out.OpenTickets) >= homeTickets {
			break
		}
		if domain.Open(statusOf(t)) {
			out.OpenTickets = append(out.OpenTickets, s.summary(ctx, t))
		}
	}
	unread, err := s.c.Notifications.ListUnread(ctx, &notificationsv1.ListUnreadRequest{PageSize: 1})
	if err != nil {
		return nil, err
	}
	out.UnreadCount = unread.GetUnreadCount()
	assets, err := s.c.Assets.ListMyAssets(ctx, &assetv1.ListMyAssetsRequest{})
	if err != nil {
		return nil, err
	}
	out.AssetCount = int32(len(assets.GetAssets()))
	articles, err := s.c.Knowledge.ListArticles(ctx, &knowledgev1.ListArticlesRequest{
		Status:   knowledgev1.ArticleStatus_ARTICLE_STATUS_PUBLISHED,
		PageSize: 50,
	})
	if err != nil {
		return nil, err
	}
	rows := articles.GetArticles()
	sort.SliceStable(rows, func(i, j int) bool {
		return rows[i].GetUpdatedAt().AsTime().After(rows[j].GetUpdatedAt().AsTime())
	})
	for i, a := range rows {
		if i == homeArticles {
			break
		}
		out.NewestArticles = append(out.NewestArticles, articleSummary(a))
	}
	return out, nil
}

func (s *Service) ListMyTickets(ctx context.Context, req *mobilev1.ListMyTicketsRequest) (*mobilev1.ListMyTicketsResponse, error) {
	res, err := s.c.Tickets.ListMyTickets(ctx, &ticketv1.ListMyTicketsRequest{PageSize: req.GetPageSize(), PageToken: req.GetPageToken()})
	if err != nil {
		return nil, err
	}
	out := &mobilev1.ListMyTicketsResponse{NextPageToken: res.GetNextPageToken()}
	for _, t := range res.GetTickets() {
		out.Tickets = append(out.Tickets, s.summary(ctx, t))
	}
	return out, nil
}

type names struct {
	svc   *Service
	cache map[string]string
}

func (n *names) of(ctx context.Context, sub string) string {
	if sub == "" {
		return ""
	}
	if name, ok := n.cache[sub]; ok {
		return name
	}
	name := "IT support"
	if user, err := n.svc.c.Users.GetUser(ctx, &userv1.GetUserRequest{Sub: sub}); err == nil {
		name = user.GetName()
	}
	n.cache[sub] = name
	return name
}

func attachmentInfo(a *attachmentv1.Attachment) *mobilev1.AttachmentInfo {
	scan := domain.EnumName(a.GetScanStatus().String(), "SCAN_STATUS_")
	return &mobilev1.AttachmentInfo{
		Id:           a.GetId(),
		FileName:     a.GetFileName(),
		ContentType:  a.GetContentType(),
		Size:         a.GetSize(),
		ScanStatus:   scan,
		Downloadable: a.GetUploaded() && scan == "clean",
	}
}

func assetCard(a *assetv1.Asset) *mobilev1.AssetCard {
	return &mobilev1.AssetCard{
		Id:          a.GetId(),
		Tag:         a.GetTag(),
		Kind:        domain.EnumName(a.GetKind().String(), "ASSET_KIND_"),
		Model:       a.GetModel(),
		Status:      domain.EnumName(a.GetStatus().String(), "ASSET_STATUS_"),
		Location:    a.GetLocation(),
		WarrantyEnd: ts(a.GetWarrantyEnd()),
	}
}

func (s *Service) attachments(ctx context.Context, ticketID string, ids []string) (map[string]*mobilev1.AttachmentInfo, []string, error) {
	found := map[string]*mobilev1.AttachmentInfo{}
	var order []string
	add := func(rows []*attachmentv1.Attachment) {
		for _, a := range rows {
			if _, seen := found[a.GetId()]; !seen {
				found[a.GetId()] = attachmentInfo(a)
				order = append(order, a.GetId())
			}
		}
	}
	owned, err := s.c.Attachments.ListAttachments(ctx, &attachmentv1.ListAttachmentsRequest{OwnerKind: "ticket", OwnerId: ticketID})
	if err != nil {
		return nil, nil, err
	}
	add(owned.GetAttachments())
	if len(ids) > 0 {
		linked, err := s.c.Attachments.ListAttachments(ctx, &attachmentv1.ListAttachmentsRequest{Ids: ids})
		if err != nil {
			return nil, nil, err
		}
		add(linked.GetAttachments())
	}
	return found, order, nil
}

func (s *Service) GetTicketDetail(ctx context.Context, req *mobilev1.GetTicketDetailRequest) (*mobilev1.GetTicketDetailResponse, error) {
	me, _ := auth.FromContext(ctx)
	got, err := s.c.Tickets.GetTicket(ctx, &ticketv1.GetTicketRequest{TicketId: req.GetTicketId()})
	if err != nil {
		return nil, err
	}
	t := got.GetTicket()
	comments, err := s.c.Tickets.ListComments(ctx, &ticketv1.ListCommentsRequest{TicketId: t.GetId(), PageSize: 200})
	if err != nil {
		return nil, err
	}
	ids := append([]string{}, t.GetAttachmentIds()...)
	for _, c := range comments.GetComments() {
		ids = append(ids, c.GetAttachmentIds()...)
	}
	byID, order, err := s.attachments(ctx, t.GetId(), ids)
	if err != nil {
		return nil, err
	}
	resolver := &names{svc: s, cache: map[string]string{}}
	st := statusOf(t)
	out := &mobilev1.GetTicketDetailResponse{
		Ticket:       s.summary(ctx, t),
		Description:  t.GetDescription(),
		AssigneeName: got.GetAssignee().GetName(),
		CanComment:   domain.CanComment(st),
		CanReopen:    domain.CanReopen(st),
	}
	if out.AssigneeName == "" {
		out.AssigneeName = resolver.of(ctx, t.GetAssigneeId())
	}
	inComment := map[string]bool{}
	for _, c := range comments.GetComments() {
		if c.GetInternal() {
			continue
		}
		item := &mobilev1.TicketComment{
			Id:         c.GetId(),
			AuthorName: resolver.of(ctx, c.GetAuthorId()),
			Body:       c.GetBody(),
			Mine:       c.GetAuthorId() == me.Sub,
			CreatedAt:  c.GetCreatedAt(),
		}
		for _, id := range c.GetAttachmentIds() {
			if info, ok := byID[id]; ok {
				item.Attachments = append(item.Attachments, info)
				inComment[id] = true
			}
		}
		out.Comments = append(out.Comments, item)
	}
	for _, id := range order {
		if !inComment[id] {
			out.Attachments = append(out.Attachments, byID[id])
		}
	}
	out.Sla = s.slaInfo(ctx, t)
	for _, id := range t.GetAssetIds() {
		if asset, err := s.c.Assets.GetAsset(ctx, &assetv1.GetAssetRequest{AssetId: id}); err == nil {
			out.Assets = append(out.Assets, assetCard(asset))
		}
	}
	return out, nil
}

func (s *Service) slaInfo(ctx context.Context, t *ticketv1.Ticket) *mobilev1.SlaInfo {
	sla, err := s.c.Sla.GetTicketSla(ctx, &slav1.GetTicketSlaRequest{TicketId: t.GetId()})
	if err != nil {
		return &mobilev1.SlaInfo{
			ResponseDue:        ts(t.GetSla().GetResponseDue()),
			ResolutionDue:      ts(t.GetSla().GetResolutionDue()),
			Paused:             t.GetSla().GetPaused(),
			ResponseBreached:   t.GetSla().GetResponseBreached(),
			ResolutionBreached: t.GetSla().GetResolutionBreached(),
		}
	}
	return &mobilev1.SlaInfo{
		ResponseDue:                ts(sla.GetResponse().GetDue()),
		ResolutionDue:              ts(sla.GetResolution().GetDue()),
		Paused:                     sla.GetPaused(),
		ResponseBreached:           sla.GetResponse().GetBreached(),
		ResolutionBreached:         sla.GetResolution().GetBreached(),
		ResolutionRemainingMinutes: sla.GetResolution().GetRemainingMinutes(),
	}
}

func (s *Service) suggestions(ctx context.Context, title, category string) []*mobilev1.ArticleSummary {
	res, err := s.c.Knowledge.SuggestArticles(ctx, &knowledgev1.SuggestArticlesRequest{Title: title, Category: category})
	if err != nil {
		return nil
	}
	var out []*mobilev1.ArticleSummary
	for _, a := range res.GetArticles() {
		out = append(out, articleSummary(a))
	}
	return out
}

func (s *Service) CreateTicket(ctx context.Context, req *mobilev1.CreateTicketRequest) (*mobilev1.CreateTicketResponse, error) {
	category := ticketv1.TicketCategory_TICKET_CATEGORY_OTHER
	if v, ok := domain.EnumValue(req.GetCategory(), "TICKET_CATEGORY_", ticketv1.TicketCategory_value); ok {
		category = ticketv1.TicketCategory(v)
	}
	var priority ticketv1.TicketPriority
	if v, ok := domain.EnumValue(req.GetPriority(), "TICKET_PRIORITY_", ticketv1.TicketPriority_value); ok {
		priority = ticketv1.TicketPriority(v)
	}
	suggestions := s.suggestions(ctx, req.GetTitle(), req.GetCategory())
	created, err := s.c.Tickets.CreateTicket(ctx, &ticketv1.CreateTicketRequest{
		Title:         req.GetTitle(),
		Description:   req.GetDescription(),
		Category:      category,
		Priority:      priority,
		AssetIds:      req.GetAssetIds(),
		AttachmentIds: req.GetAttachmentIds(),
	})
	if err != nil {
		return nil, err
	}
	return &mobilev1.CreateTicketResponse{Ticket: s.summary(ctx, created), Suggestions: suggestions}, nil
}

func (s *Service) SuggestArticles(ctx context.Context, req *mobilev1.SuggestArticlesRequest) (*mobilev1.SuggestArticlesResponse, error) {
	res, err := s.c.Knowledge.SuggestArticles(ctx, &knowledgev1.SuggestArticlesRequest{Title: req.GetTitle(), Category: req.GetCategory()})
	if err != nil {
		return nil, err
	}
	out := &mobilev1.SuggestArticlesResponse{}
	for _, a := range res.GetArticles() {
		out.Articles = append(out.Articles, articleSummary(a))
	}
	return out, nil
}

func (s *Service) AddComment(ctx context.Context, req *mobilev1.AddCommentRequest) (*mobilev1.TicketComment, error) {
	me, err := caller(ctx)
	if err != nil {
		return nil, err
	}
	c, err := s.c.Tickets.AddComment(ctx, &ticketv1.AddCommentRequest{TicketId: req.GetTicketId(), Body: req.GetBody(), AttachmentIds: req.GetAttachmentIds()})
	if err != nil {
		return nil, err
	}
	out := &mobilev1.TicketComment{Id: c.GetId(), AuthorName: me.Name, Body: c.GetBody(), Mine: true, CreatedAt: c.GetCreatedAt()}
	if len(c.GetAttachmentIds()) > 0 {
		if rows, err := s.c.Attachments.ListAttachments(ctx, &attachmentv1.ListAttachmentsRequest{Ids: c.GetAttachmentIds()}); err == nil {
			for _, a := range rows.GetAttachments() {
				out.Attachments = append(out.Attachments, attachmentInfo(a))
			}
		}
	}
	return out, nil
}

func (s *Service) ReopenTicket(ctx context.Context, req *mobilev1.ReopenTicketRequest) (*mobilev1.TicketSummary, error) {
	t, err := s.c.Tickets.ReopenTicket(ctx, &ticketv1.ReopenTicketRequest{TicketId: req.GetTicketId()})
	if err != nil {
		return nil, err
	}
	return s.summary(ctx, t), nil
}

func (s *Service) StartAttachmentUpload(ctx context.Context, req *mobilev1.StartAttachmentUploadRequest) (*mobilev1.StartAttachmentUploadResponse, error) {
	kind := "ticket"
	if req.GetTicketId() == "" {
		kind = "draft"
	}
	res, err := s.c.Attachments.StartUpload(ctx, &attachmentv1.StartUploadRequest{
		OwnerKind:   kind,
		OwnerId:     req.GetTicketId(),
		FileName:    req.GetFileName(),
		ContentType: req.GetContentType(),
		Size:        req.GetSize(),
	})
	if err != nil {
		return nil, err
	}
	return &mobilev1.StartAttachmentUploadResponse{Attachment: attachmentInfo(res.GetAttachment()), UploadUrl: res.GetUploadUrl()}, nil
}

func (s *Service) CompleteAttachmentUpload(ctx context.Context, req *mobilev1.CompleteAttachmentUploadRequest) (*mobilev1.AttachmentInfo, error) {
	a, err := s.c.Attachments.CompleteUpload(ctx, &attachmentv1.CompleteUploadRequest{AttachmentId: req.GetAttachmentId()})
	if err != nil {
		return nil, err
	}
	return attachmentInfo(a), nil
}

func (s *Service) GetAttachmentUrl(ctx context.Context, req *mobilev1.GetAttachmentUrlRequest) (*mobilev1.GetAttachmentUrlResponse, error) {
	res, err := s.c.Attachments.GetDownloadUrl(ctx, &attachmentv1.GetDownloadUrlRequest{AttachmentId: req.GetAttachmentId()})
	if err != nil {
		return nil, err
	}
	return &mobilev1.GetAttachmentUrlResponse{Url: res.GetUrl()}, nil
}
