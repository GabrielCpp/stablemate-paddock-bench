package domain

import (
	"crypto/sha256"
	"encoding/hex"
	"time"

	"example.com/zeta/internal/store"
)

const (
	NotificationPrefix = "NOTIF#"
	DevicePrefix       = "DEVICE#"

	ChannelInApp = "in_app"
	ChannelPush  = "push"
	ChannelSMS   = "sms"
)

func UserPK(sub string) string {
	return "USER#" + sub
}

type Notification struct {
	PK          string    `dynamodbav:"pk"`
	SK          string    `dynamodbav:"sk"`
	ID          string    `dynamodbav:"id"`
	RecipientID string    `dynamodbav:"recipient_id"`
	Kind        string    `dynamodbav:"kind"`
	Title       string    `dynamodbav:"title"`
	Body        string    `dynamodbav:"body"`
	TicketID    string    `dynamodbav:"ticket_id,omitempty"`
	AssetID     string    `dynamodbav:"asset_id,omitempty"`
	Channels    []string  `dynamodbav:"channels"`
	Read        bool      `dynamodbav:"read"`
	LastActor   string    `dynamodbav:"last_actor"`
	CreatedAt   time.Time `dynamodbav:"created_at"`
}

func NotificationID(eventID, recipient string) string {
	sum := sha256.Sum256([]byte(eventID + "|" + recipient))
	return hex.EncodeToString(sum[:16])
}

func NewNotification(eventID string, at time.Time, t Target, channels []string) Notification {
	id := NotificationID(eventID, t.Recipient)
	return Notification{
		PK:          UserPK(t.Recipient),
		SK:          NotificationPrefix + store.TimeKey(at) + "#" + id,
		ID:          id,
		RecipientID: t.Recipient,
		Kind:        t.Kind,
		Title:       t.Title,
		Body:        t.Body,
		TicketID:    t.TicketID,
		AssetID:     t.AssetID,
		Channels:    channels,
		LastActor:   "svc:notifications",
		CreatedAt:   at.UTC(),
	}
}

type Device struct {
	PK           string    `dynamodbav:"pk"`
	SK           string    `dynamodbav:"sk"`
	PushToken    string    `dynamodbav:"push_token"`
	Platform     string    `dynamodbav:"platform"`
	AppVersion   string    `dynamodbav:"app_version"`
	LastActor    string    `dynamodbav:"last_actor"`
	RegisteredAt time.Time `dynamodbav:"registered_at"`
}

func NewDevice(sub, platform, token, appVersion string, now time.Time) Device {
	return Device{
		PK:           UserPK(sub),
		SK:           DevicePrefix + token,
		PushToken:    token,
		Platform:     platform,
		AppVersion:   appVersion,
		LastActor:    sub,
		RegisteredAt: now.UTC(),
	}
}

func ValidPlatform(platform string) bool {
	return platform == "android" || platform == "ios"
}
