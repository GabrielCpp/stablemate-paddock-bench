package domain

import (
	"encoding/json"
	"strings"
	"time"

	"example.com/zeta/internal/bus"
	"example.com/zeta/internal/changes"
	"example.com/zeta/internal/store"
)

const (
	KindTicket       = "ticket"
	KindUser         = "user"
	KindAsset        = "asset"
	KindNotification = "notification"
	KindReport       = "report"
	KindAttachment   = "attachment"
)

type Event struct {
	PK      string `dynamodbav:"pk"`
	SK      string `dynamodbav:"sk"`
	ActorPK string `dynamodbav:"actor_pk"`
	ActorSK string `dynamodbav:"actor_sk"`
	DayPK   string `dynamodbav:"day_pk"`
	DaySK   string `dynamodbav:"day_sk"`

	ID         string    `dynamodbav:"id"`
	Actor      string    `dynamodbav:"actor"`
	Action     string    `dynamodbav:"action"`
	ObjectKind string    `dynamodbav:"object_kind"`
	ObjectID   string    `dynamodbav:"object_id"`
	BeforeJSON string    `dynamodbav:"before_json"`
	AfterJSON  string    `dynamodbav:"after_json"`
	RequestID  string    `dynamodbav:"request_id"`
	Source     string    `dynamodbav:"source"`
	At         time.Time `dynamodbav:"at"`
}

func ObjectPK(kind, id string) string {
	return "OBJECT#" + kind + "#" + id
}

func TimeSK(at time.Time, id string) string {
	return "TS#" + store.TimeKey(at) + "#" + id
}

func Day(at time.Time) string {
	return at.UTC().Format("2006-01-02")
}

func (e *Event) Reindex() {
	e.PK = ObjectPK(e.ObjectKind, e.ObjectID)
	e.SK = TimeSK(e.At, e.ID)
	e.ActorPK = e.Actor
	e.ActorSK = e.SK
	e.DayPK = Day(e.At)
	e.DaySK = e.SK
}

func sides(list []changes.Change) (string, string) {
	before := map[string]string{}
	after := map[string]string{}
	for _, c := range list {
		before[c.Field] = c.From
		after[c.Field] = c.To
	}
	return encode(before), encode(after)
}

func encode(value any) string {
	body, err := json.Marshal(value)
	if err != nil {
		return "{}"
	}
	return string(body)
}

func Translate(env bus.Envelope) (Event, bool, error) {
	at := env.Time
	event := Event{ID: env.ID, Source: env.Source, At: at, BeforeJSON: "{}", AfterJSON: "{}"}
	switch env.DetailType {
	case bus.DetailTicketChanged:
		var d bus.TicketChanged
		if err := env.Decode(&d); err != nil {
			return Event{}, false, err
		}
		event.ObjectKind, event.ObjectID, event.Actor, event.RequestID = KindTicket, d.TicketID, d.Actor, d.RequestID
		event.Action = "ticket." + d.Kind
		event.BeforeJSON, event.AfterJSON = sides(d.Changes)
		if d.Comment != nil {
			event.AfterJSON = encode(map[string]any{"comment_id": d.CommentID, "author": d.Comment.Author, "internal": d.Comment.Internal})
		}
		if !d.OccurredAt.IsZero() {
			event.At = d.OccurredAt
		}
	case bus.DetailUserChanged:
		var d bus.UserChanged
		if err := env.Decode(&d); err != nil {
			return Event{}, false, err
		}
		event.ObjectKind, event.ObjectID, event.Actor, event.RequestID = KindUser, d.Sub, d.Actor, d.RequestID
		event.Action = "user.updated"
		event.BeforeJSON, event.AfterJSON = sides(d.Changes)
		if !d.OccurredAt.IsZero() {
			event.At = d.OccurredAt
		}
	case bus.DetailAssetChanged:
		var d bus.AssetChanged
		if err := env.Decode(&d); err != nil {
			return Event{}, false, err
		}
		event.ObjectKind, event.ObjectID, event.Actor, event.RequestID = KindAsset, d.AssetID, d.Actor, d.RequestID
		event.Action = "asset.updated"
		event.BeforeJSON, event.AfterJSON = sides(d.Changes)
		if !d.OccurredAt.IsZero() {
			event.At = d.OccurredAt
		}
	case bus.DetailSlaBreachWarning, bus.DetailSlaBreached:
		var d bus.SlaEvent
		if err := env.Decode(&d); err != nil {
			return Event{}, false, err
		}
		event.ObjectKind, event.ObjectID, event.Actor = KindTicket, d.TicketID, "svc:sla"
		event.Action = env.DetailType
		event.AfterJSON = encode(map[string]any{"timer": d.Timer, "due": d.Due})
	case bus.DetailNotificationSent:
		var d bus.NotificationSent
		if err := env.Decode(&d); err != nil {
			return Event{}, false, err
		}
		event.Actor, event.Action = "svc:notifications", env.DetailType
		event.ObjectKind, event.ObjectID = KindNotification, d.NotificationID
		switch {
		case d.TicketID != "":
			event.ObjectKind, event.ObjectID = KindTicket, d.TicketID
		case d.AssetID != "":
			event.ObjectKind, event.ObjectID = KindAsset, d.AssetID
		}
		event.AfterJSON = encode(map[string]any{"notification_id": d.NotificationID, "recipient": d.Recipient, "kind": d.Kind, "channels": d.Channels})
	case bus.DetailReportReady:
		var d bus.ReportReady
		if err := env.Decode(&d); err != nil {
			return Event{}, false, err
		}
		event.ObjectKind, event.ObjectID, event.Actor = KindReport, d.ReportID, "svc:reporting"
		event.Action = env.DetailType
		event.AfterJSON = encode(map[string]any{"kind": d.Kind, "recipients": d.Recipients})
	case bus.DetailObjectCreated:
		var d bus.S3ObjectCreated
		if err := env.Decode(&d); err != nil {
			return Event{}, false, err
		}
		event.ObjectKind, event.ObjectID, event.Actor = KindAttachment, d.Object.Key, "svc:attachment"
		event.Action = "attachment.uploaded"
		event.AfterJSON = encode(map[string]any{"size": d.Object.Size})
	default:
		return Event{}, false, nil
	}
	if event.At.IsZero() {
		event.At = time.Now().UTC()
	}
	if event.Actor == "" {
		event.Actor = "unknown"
	}
	event.Actor = strings.TrimSpace(event.Actor)
	event.Reindex()
	return event, true, nil
}
