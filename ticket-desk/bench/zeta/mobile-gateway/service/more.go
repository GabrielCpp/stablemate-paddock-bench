package service

import (
	"context"

	assetv1 "example.com/zeta/gen/go/asset/v1"
	knowledgev1 "example.com/zeta/gen/go/knowledge/v1"
	mobilev1 "example.com/zeta/gen/go/mobilegateway/v1"
	notificationsv1 "example.com/zeta/gen/go/notifications/v1"
	ticketv1 "example.com/zeta/gen/go/ticket/v1"
	userv1 "example.com/zeta/gen/go/user/v1"
)

func article(a *knowledgev1.Article) *mobilev1.Article {
	return &mobilev1.Article{
		Id:        a.GetId(),
		Title:     a.GetTitle(),
		Body:      a.GetBody(),
		Category:  a.GetCategory(),
		Tags:      a.GetTags(),
		Helpful:   a.GetHelpful(),
		Unhelpful: a.GetUnhelpful(),
		UpdatedAt: a.GetUpdatedAt(),
	}
}

func (s *Service) SearchKnowledge(ctx context.Context, req *mobilev1.SearchKnowledgeRequest) (*mobilev1.SearchKnowledgeResponse, error) {
	res, err := s.c.Knowledge.SearchArticles(ctx, &knowledgev1.SearchArticlesRequest{Query: req.GetQuery(), PageSize: req.GetPageSize(), PageToken: req.GetPageToken()})
	if err != nil {
		return nil, err
	}
	out := &mobilev1.SearchKnowledgeResponse{NextPageToken: res.GetNextPageToken()}
	for _, a := range res.GetArticles() {
		out.Articles = append(out.Articles, articleSummary(a))
	}
	return out, nil
}

func (s *Service) GetArticle(ctx context.Context, req *mobilev1.GetArticleRequest) (*mobilev1.Article, error) {
	a, err := s.c.Knowledge.GetArticle(ctx, &knowledgev1.ArticleIdRequest{ArticleId: req.GetArticleId()})
	if err != nil {
		return nil, err
	}
	return article(a), nil
}

func (s *Service) RateArticle(ctx context.Context, req *mobilev1.RateArticleRequest) (*mobilev1.Article, error) {
	a, err := s.c.Knowledge.RateArticle(ctx, &knowledgev1.RateArticleRequest{ArticleId: req.GetArticleId(), Helpful: req.GetHelpful()})
	if err != nil {
		return nil, err
	}
	return article(a), nil
}

func (s *Service) ListMyAssets(ctx context.Context, _ *mobilev1.ListMyAssetsRequest) (*mobilev1.ListMyAssetsResponse, error) {
	res, err := s.c.Assets.ListMyAssets(ctx, &assetv1.ListMyAssetsRequest{})
	if err != nil {
		return nil, err
	}
	out := &mobilev1.ListMyAssetsResponse{}
	for _, a := range res.GetAssets() {
		out.Assets = append(out.Assets, assetCard(a))
	}
	return out, nil
}

func (s *Service) GetAsset(ctx context.Context, req *mobilev1.GetAssetRequest) (*mobilev1.AssetCard, error) {
	a, err := s.c.Assets.GetAsset(ctx, &assetv1.GetAssetRequest{AssetId: req.GetAssetId()})
	if err != nil {
		return nil, err
	}
	return assetCard(a), nil
}

func (s *Service) ReportAssetProblem(ctx context.Context, req *mobilev1.ReportAssetProblemRequest) (*mobilev1.TicketSummary, error) {
	asset, err := s.c.Assets.GetAsset(ctx, &assetv1.GetAssetRequest{AssetId: req.GetAssetId()})
	if err != nil {
		return nil, err
	}
	title := req.GetTitle()
	if title == "" {
		title = "Problem with " + asset.GetTag()
	}
	created, err := s.c.Tickets.CreateTicket(ctx, &ticketv1.CreateTicketRequest{
		Title:       title,
		Description: req.GetDescription(),
		Category:    ticketv1.TicketCategory_TICKET_CATEGORY_HARDWARE,
		AssetIds:    []string{asset.GetId()},
	})
	if err != nil {
		return nil, err
	}
	return s.summary(ctx, created), nil
}

func inbox(n *notificationsv1.Notification) *mobilev1.InboxItem {
	return &mobilev1.InboxItem{
		Id:        n.GetId(),
		Kind:      n.GetKind(),
		Title:     n.GetTitle(),
		Body:      n.GetBody(),
		TicketId:  n.GetTicketId(),
		AssetId:   n.GetAssetId(),
		Read:      n.GetRead(),
		CreatedAt: n.GetCreatedAt(),
	}
}

func (s *Service) ListNotifications(ctx context.Context, req *mobilev1.ListNotificationsRequest) (*mobilev1.ListNotificationsResponse, error) {
	out := &mobilev1.ListNotificationsResponse{}
	if req.GetUnreadOnly() {
		res, err := s.c.Notifications.ListUnread(ctx, &notificationsv1.ListUnreadRequest{PageSize: req.GetPageSize(), PageToken: req.GetPageToken()})
		if err != nil {
			return nil, err
		}
		out.NextPageToken, out.UnreadCount = res.GetNextPageToken(), res.GetUnreadCount()
		for _, n := range res.GetNotifications() {
			out.Items = append(out.Items, inbox(n))
		}
		return out, nil
	}
	res, err := s.c.Notifications.ListNotifications(ctx, &notificationsv1.ListNotificationsRequest{PageSize: req.GetPageSize(), PageToken: req.GetPageToken()})
	if err != nil {
		return nil, err
	}
	out.NextPageToken = res.GetNextPageToken()
	for _, n := range res.GetNotifications() {
		out.Items = append(out.Items, inbox(n))
	}
	unread, err := s.c.Notifications.ListUnread(ctx, &notificationsv1.ListUnreadRequest{PageSize: 1})
	if err != nil {
		return nil, err
	}
	out.UnreadCount = unread.GetUnreadCount()
	return out, nil
}

func (s *Service) MarkRead(ctx context.Context, req *mobilev1.MarkReadRequest) (*mobilev1.MarkReadResponse, error) {
	res, err := s.c.Notifications.MarkRead(ctx, &notificationsv1.MarkReadRequest{Ids: req.GetIds()})
	if err != nil {
		return nil, err
	}
	return &mobilev1.MarkReadResponse{Marked: res.GetMarked()}, nil
}

func (s *Service) MarkAllRead(ctx context.Context, _ *mobilev1.MarkAllReadRequest) (*mobilev1.MarkReadResponse, error) {
	res, err := s.c.Notifications.MarkAllRead(ctx, &notificationsv1.MarkAllReadRequest{})
	if err != nil {
		return nil, err
	}
	return &mobilev1.MarkReadResponse{Marked: res.GetMarked()}, nil
}

func (s *Service) RegisterDevice(ctx context.Context, req *mobilev1.RegisterDeviceRequest) (*mobilev1.RegisterDeviceResponse, error) {
	_, err := s.c.Notifications.RegisterDevice(ctx, &notificationsv1.RegisterDeviceRequest{
		Platform:   req.GetPlatform(),
		PushToken:  req.GetPushToken(),
		AppVersion: req.GetAppVersion(),
	})
	if err != nil {
		return nil, err
	}
	return &mobilev1.RegisterDeviceResponse{}, nil
}

func settings(p *userv1.Preferences) *mobilev1.Settings {
	out := &mobilev1.Settings{Locale: p.GetLocale(), TimeZone: p.GetTimeZone()}
	for _, k := range p.GetKinds() {
		out.Channels = append(out.Channels, &mobilev1.ChannelPreference{Kind: k.GetKind(), Push: k.GetPush(), Sms: k.GetSms(), InApp: k.GetInApp()})
	}
	return out
}

func (s *Service) GetPreferences(ctx context.Context, _ *mobilev1.GetPreferencesRequest) (*mobilev1.Settings, error) {
	me, err := caller(ctx)
	if err != nil {
		return nil, err
	}
	p, err := s.c.Users.GetPreferences(ctx, &userv1.GetPreferencesRequest{Sub: me.Sub})
	if err != nil {
		return nil, err
	}
	return settings(p), nil
}

func (s *Service) SetPreferences(ctx context.Context, req *mobilev1.SetPreferencesRequest) (*mobilev1.Settings, error) {
	prefs := &userv1.Preferences{Locale: req.GetSettings().GetLocale(), TimeZone: req.GetSettings().GetTimeZone()}
	for _, c := range req.GetSettings().GetChannels() {
		prefs.Kinds = append(prefs.Kinds, &userv1.KindPreference{Kind: c.GetKind(), Push: c.GetPush(), Sms: c.GetSms(), InApp: c.GetInApp()})
	}
	p, err := s.c.Users.SetPreferences(ctx, &userv1.SetPreferencesRequest{Preferences: prefs})
	if err != nil {
		return nil, err
	}
	return settings(p), nil
}
