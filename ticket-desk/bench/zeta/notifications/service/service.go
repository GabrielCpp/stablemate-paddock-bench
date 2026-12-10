package service

import (
	"context"

	"example.com/zeta/internal/apperr"
	"example.com/zeta/internal/auth"
	"example.com/zeta/internal/bus"
	"example.com/zeta/internal/clock"
	"example.com/zeta/internal/pagination"
	dynamo "example.com/zeta/internal/store"
	"example.com/zeta/notifications/domain"
	"example.com/zeta/notifications/store"
)

type Service struct {
	repo  *store.Store
	bus   bus.Publisher
	clock clock.Clock
}

func New(repo *store.Store, publisher bus.Publisher, clk clock.Clock) *Service {
	return &Service{repo: repo, bus: publisher, clock: clk}
}

func self(ctx context.Context) (string, error) {
	claims, err := auth.Require(ctx)
	if err != nil {
		return "", err
	}
	if claims.Role == auth.RoleSystem {
		return "", apperr.Forbidden("this call is for signed-in users")
	}
	return claims.Sub, nil
}

type SendInput struct {
	Recipients []string
	Kind       string
	Title      string
	Body       string
	TicketID   string
	AssetID    string
}

func (s *Service) Send(ctx context.Context, in SendInput) (string, error) {
	claims, err := auth.Require(ctx)
	if err != nil {
		return "", err
	}
	if claims.Role != auth.RoleSystem {
		return "", apperr.Forbidden("only services can send notifications")
	}
	if len(in.Recipients) == 0 || in.Kind == "" || in.Title == "" {
		return "", apperr.Invalid("recipients, kind and title are required")
	}
	return s.bus.Publish(ctx, bus.SourceNotifications, bus.DetailNotificationRequested, bus.NotificationRequested{
		Recipients: in.Recipients,
		Kind:       in.Kind,
		Title:      in.Title,
		Body:       in.Body,
		TicketID:   in.TicketID,
		AssetID:    in.AssetID,
		Actor:      claims.Sub,
	})
}

type Page struct {
	Items     []domain.Notification
	NextToken string
	Unread    int32
}

func (s *Service) List(ctx context.Context, unreadOnly bool, size int32, token string) (Page, error) {
	sub, err := self(ctx)
	if err != nil {
		return Page{}, err
	}
	all, err := s.repo.Notifications(ctx, sub)
	if err != nil {
		return Page{}, err
	}
	var unread int32
	var rows []domain.Notification
	for _, n := range all {
		if !n.Read {
			unread++
		}
		if !unreadOnly || !n.Read {
			rows = append(rows, n)
		}
	}
	items, next, err := pagination.Page(rows, size, token)
	if err != nil {
		return Page{}, err
	}
	return Page{Items: items, NextToken: next, Unread: unread}, nil
}

func (s *Service) MarkRead(ctx context.Context, ids []string) (int32, error) {
	sub, err := self(ctx)
	if err != nil {
		return 0, err
	}
	wanted := map[string]bool{}
	for _, id := range ids {
		wanted[id] = true
	}
	return s.mark(ctx, sub, func(n domain.Notification) bool { return wanted[n.ID] })
}

func (s *Service) MarkAllRead(ctx context.Context) (int32, error) {
	sub, err := self(ctx)
	if err != nil {
		return 0, err
	}
	return s.mark(ctx, sub, func(domain.Notification) bool { return true })
}

func (s *Service) mark(ctx context.Context, sub string, pick func(domain.Notification) bool) (int32, error) {
	all, err := s.repo.Notifications(ctx, sub)
	if err != nil {
		return 0, err
	}
	var marked int32
	for _, n := range all {
		if n.Read || !pick(n) {
			continue
		}
		if err := s.repo.MarkRead(ctx, n); err != nil {
			return marked, err
		}
		marked++
	}
	return marked, nil
}

func (s *Service) RegisterDevice(ctx context.Context, platform, token, appVersion string) (domain.Device, error) {
	sub, err := self(ctx)
	if err != nil {
		return domain.Device{}, err
	}
	if !domain.ValidPlatform(platform) {
		return domain.Device{}, apperr.Invalid("platform must be android or ios")
	}
	if token == "" {
		return domain.Device{}, apperr.Invalid("push_token is required")
	}
	device := domain.NewDevice(sub, platform, token, appVersion, s.clock.Now())
	if err := s.repo.PutDevice(ctx, device); err != nil {
		return domain.Device{}, err
	}
	return device, nil
}

func (s *Service) UnregisterDevice(ctx context.Context, token string) error {
	sub, err := self(ctx)
	if err != nil {
		return err
	}
	return s.repo.DeleteDevice(ctx, sub, token)
}

type Subscription struct {
	Sub   string
	Since string
}

func (s *Service) Subscribe(ctx context.Context) (Subscription, error) {
	sub, err := self(ctx)
	if err != nil {
		return Subscription{}, err
	}
	return Subscription{Sub: sub, Since: dynamo.TimeKey(s.clock.Now())}, nil
}

func (s *Service) Since(ctx context.Context, sub Subscription) ([]domain.Notification, error) {
	return s.repo.NotificationsSince(ctx, sub.Sub, sub.Since)
}
