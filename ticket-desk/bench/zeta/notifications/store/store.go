package store

import (
	"context"

	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb/types"

	"example.com/zeta/internal/apperr"
	dynamo "example.com/zeta/internal/store"
	"example.com/zeta/notifications/domain"
)

func NotificationsSpec(name string) dynamo.Spec {
	return dynamo.Spec{Name: name}
}

func DevicesSpec(name string) dynamo.Spec {
	return dynamo.Spec{Name: name}
}

type Store struct {
	notifications dynamo.Table
	devices       dynamo.Table
}

func New(db *dynamodb.Client, notifications, devices string) *Store {
	return &Store{notifications: dynamo.NewTable(db, notifications), devices: dynamo.NewTable(db, devices)}
}

func (s *Store) PutNotification(ctx context.Context, n domain.Notification) error {
	return s.notifications.PutNew(ctx, n)
}

func (s *Store) Notifications(ctx context.Context, sub string) ([]domain.Notification, error) {
	var out []domain.Notification
	err := s.notifications.Query(ctx, dynamo.Query{PK: domain.UserPK(sub), SKPrefix: domain.NotificationPrefix, Reverse: true}, &out)
	return out, err
}

func (s *Store) NotificationsSince(ctx context.Context, sub, since string) ([]domain.Notification, error) {
	var out []domain.Notification
	err := s.notifications.Query(ctx, dynamo.Query{
		PK:     domain.UserPK(sub),
		SKFrom: domain.NotificationPrefix + since,
		SKTo:   domain.NotificationPrefix + "~",
	}, &out)
	return out, err
}

func (s *Store) MarkRead(ctx context.Context, n domain.Notification) error {
	_, err := s.notifications.Update(ctx, n.PK, n.SK, dynamo.Update{
		Expression: "SET #r = :true, last_actor = :actor",
		Condition:  "attribute_exists(pk)",
		Names:      map[string]string{"#r": "read"},
		Values:     map[string]types.AttributeValue{":true": dynamo.B(true), ":actor": dynamo.S(n.RecipientID)},
	})
	if apperr.Is(err, apperr.KindConflict) {
		return nil
	}
	return err
}

func (s *Store) PutDevice(ctx context.Context, d domain.Device) error {
	return s.devices.Put(ctx, d)
}

func (s *Store) DeleteDevice(ctx context.Context, sub, token string) error {
	return s.devices.Delete(ctx, domain.UserPK(sub), domain.DevicePrefix+token)
}

func (s *Store) Devices(ctx context.Context, sub string) ([]domain.Device, error) {
	var out []domain.Device
	err := s.devices.Query(ctx, dynamo.Query{PK: domain.UserPK(sub), SKPrefix: domain.DevicePrefix}, &out)
	return out, err
}

func (s *Store) Find(ctx context.Context, id string) (domain.Notification, error) {
	var rows []domain.Notification
	values := map[string]types.AttributeValue{":id": dynamo.S(id)}
	if err := s.notifications.Scan(ctx, "id = :id", values, &rows); err != nil {
		return domain.Notification{}, err
	}
	if len(rows) == 0 {
		return domain.Notification{}, apperr.NotFound("notification %s not found", id)
	}
	return rows[0], nil
}
