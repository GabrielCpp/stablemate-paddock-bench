package handlers

import (
	"context"
	"errors"
	"log/slog"
	"time"

	"example.com/zeta/internal/apperr"
	"example.com/zeta/internal/bus"
	"example.com/zeta/internal/userdir"
	"example.com/zeta/notifications/domain"
	"example.com/zeta/notifications/store"
)

type Directory interface {
	Person(ctx context.Context, sub string) (userdir.Person, error)
	Preference(ctx context.Context, sub, kind string) (push, sms bool, err error)
	TeamLead(ctx context.Context, team string) (string, error)
}

type Dispatch struct {
	repo   *store.Store
	users  Directory
	sms    SMSSender
	push   PushSender
	bus    bus.Publisher
	logger *slog.Logger
	now    func() time.Time
}

func NewDispatch(repo *store.Store, users Directory, sms SMSSender, push PushSender, publisher bus.Publisher, logger *slog.Logger) *Dispatch {
	return &Dispatch{repo: repo, users: users, sms: sms, push: push, bus: publisher, logger: logger, now: time.Now}
}

func (d *Dispatch) Handle(ctx context.Context, ev bus.Envelope) error {
	targets, err := d.resolve(ctx, ev)
	if err != nil {
		return err
	}
	at := ev.Time
	if at.IsZero() {
		at = d.now()
	}
	var failures []error
	for _, target := range targets {
		if err := d.deliver(ctx, ev.ID, at, target); err != nil {
			failures = append(failures, err)
		}
	}
	return errors.Join(failures...)
}

func (d *Dispatch) resolve(ctx context.Context, ev bus.Envelope) ([]domain.Target, error) {
	switch ev.DetailType {
	case bus.DetailTicketChanged:
		var detail bus.TicketChanged
		if err := ev.Decode(&detail); err != nil {
			return nil, nil
		}
		return domain.TicketTargets(detail, d.staffCheck(ctx)), nil
	case bus.DetailSlaBreached, bus.DetailSlaBreachWarning:
		var detail bus.SlaEvent
		if err := ev.Decode(&detail); err != nil {
			return nil, nil
		}
		lead, err := d.users.TeamLead(ctx, detail.Team)
		if err != nil && !apperr.Is(err, apperr.KindNotFound) {
			return nil, err
		}
		return domain.SlaTargets(ev.DetailType, detail, lead), nil
	case bus.DetailAssetChanged:
		var detail bus.AssetChanged
		if err := ev.Decode(&detail); err != nil {
			return nil, nil
		}
		return domain.AssetTargets(detail), nil
	case bus.DetailReportReady:
		var detail bus.ReportReady
		if err := ev.Decode(&detail); err != nil {
			return nil, nil
		}
		return domain.ReportTargets(detail), nil
	case bus.DetailNotificationRequested:
		var detail bus.NotificationRequested
		if err := ev.Decode(&detail); err != nil {
			return nil, nil
		}
		return domain.RequestedTargets(detail), nil
	}
	return nil, nil
}

func (d *Dispatch) staffCheck(ctx context.Context) domain.StaffCheck {
	cache := map[string]bool{}
	return func(sub string) bool {
		if staff, ok := cache[sub]; ok {
			return staff
		}
		person, err := d.users.Person(ctx, sub)
		cache[sub] = err == nil && person.Staff()
		return cache[sub]
	}
}

func (d *Dispatch) deliver(ctx context.Context, eventID string, at time.Time, target domain.Target) error {
	person, err := d.users.Person(ctx, target.Recipient)
	if apperr.Is(err, apperr.KindNotFound) {
		return nil
	}
	if err != nil {
		return err
	}
	push, sms, err := d.users.Preference(ctx, target.Recipient, target.Kind)
	if err != nil {
		return err
	}
	devices, err := d.repo.Devices(ctx, target.Recipient)
	if err != nil {
		return err
	}
	channels := []string{domain.ChannelInApp}
	if push && len(devices) > 0 {
		channels = append(channels, domain.ChannelPush)
	}
	if sms && person.Phone != "" {
		channels = append(channels, domain.ChannelSMS)
	}
	row := domain.NewNotification(eventID, at, target, channels)
	if err := d.repo.PutNotification(ctx, row); err != nil {
		if apperr.Is(err, apperr.KindConflict) {
			return nil
		}
		return err
	}
	sent := []string{domain.ChannelInApp}
	for _, channel := range channels[1:] {
		switch channel {
		case domain.ChannelPush:
			if d.sendPush(ctx, devices, row) {
				sent = append(sent, channel)
			}
		case domain.ChannelSMS:
			if err := d.sms.Send(ctx, person.Phone, smsText(row)); err != nil {
				d.logger.WarnContext(ctx, "sms not sent", "recipient", row.RecipientID, "error", err)
				continue
			}
			sent = append(sent, channel)
		}
	}
	_, err = d.bus.Publish(ctx, bus.SourceNotifications, bus.DetailNotificationSent, bus.NotificationSent{
		NotificationID: row.ID,
		Recipient:      row.RecipientID,
		Kind:           row.Kind,
		Channels:       sent,
		TicketID:       row.TicketID,
		AssetID:        row.AssetID,
	})
	return err
}

func (d *Dispatch) sendPush(ctx context.Context, devices []domain.Device, row domain.Notification) bool {
	delivered := false
	for _, device := range devices {
		if err := d.push.Send(ctx, device, row); err != nil {
			d.logger.WarnContext(ctx, "push not sent", "recipient", row.RecipientID, "platform", device.Platform, "error", err)
			continue
		}
		delivered = true
	}
	return delivered
}

func smsText(n domain.Notification) string {
	if n.Body == "" {
		return n.Title
	}
	return n.Title + ": " + n.Body
}
