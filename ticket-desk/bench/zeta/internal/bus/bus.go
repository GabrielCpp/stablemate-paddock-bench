package bus

import (
	"context"
	"encoding/json"
	"fmt"
	"time"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/eventbridge"
	"github.com/aws/aws-sdk-go-v2/service/eventbridge/types"

	"example.com/zeta/internal/changes"
)

const (
	SourceDynamoStream  = "zeta.dynamostream"
	SourceSla           = "zeta.sla"
	SourceNotifications = "zeta.notifications"
	SourceReporting     = "zeta.reporting"
	SourceS3            = "aws.s3"
	SourceAttachment    = "zeta.attachment"

	DetailTicketChanged         = "ticket.changed"
	DetailUserChanged           = "user.changed"
	DetailAssetChanged          = "asset.changed"
	DetailSlaBreachWarning      = "sla.breach_warning"
	DetailSlaBreached           = "sla.breached"
	DetailNotificationSent      = "notification.sent"
	DetailNotificationRequested = "notification.requested"
	DetailReportReady           = "report.ready"
	DetailObjectCreated         = "Object Created"
)

type Snapshot map[string]any

func (s Snapshot) String(key string) string {
	v, _ := s[key].(string)
	return v
}

func (s Snapshot) Strings(key string) []string {
	switch v := s[key].(type) {
	case []string:
		return v
	case []any:
		out := make([]string, 0, len(v))
		for _, item := range v {
			if text, ok := item.(string); ok {
				out = append(out, text)
			}
		}
		return out
	}
	return nil
}

type Comment struct {
	ID       string   `json:"id"`
	Author   string   `json:"author"`
	Internal bool     `json:"internal"`
	Body     string   `json:"body"`
	Mentions []string `json:"mentions,omitempty"`
}

type TicketChanged struct {
	TicketID   string           `json:"ticket_id"`
	Actor      string           `json:"actor"`
	RequestID  string           `json:"request_id,omitempty"`
	Kind       string           `json:"kind"`
	Changes    []changes.Change `json:"changes"`
	CommentID  string           `json:"comment_id,omitempty"`
	Comment    *Comment         `json:"comment,omitempty"`
	Snapshot   Snapshot         `json:"snapshot"`
	OccurredAt time.Time        `json:"occurred_at"`
}

type UserChanged struct {
	Sub        string           `json:"sub"`
	Actor      string           `json:"actor"`
	RequestID  string           `json:"request_id,omitempty"`
	Changes    []changes.Change `json:"changes"`
	Snapshot   Snapshot         `json:"snapshot"`
	OccurredAt time.Time        `json:"occurred_at"`
}

type AssetChanged struct {
	AssetID    string           `json:"asset_id"`
	Actor      string           `json:"actor"`
	RequestID  string           `json:"request_id,omitempty"`
	Changes    []changes.Change `json:"changes"`
	Snapshot   Snapshot         `json:"snapshot"`
	OccurredAt time.Time        `json:"occurred_at"`
}

type SlaEvent struct {
	TicketID string    `json:"ticket_id"`
	Timer    string    `json:"timer"`
	Due      time.Time `json:"due"`
	Team     string    `json:"team"`
	Assignee string    `json:"assignee,omitempty"`
	Title    string    `json:"title,omitempty"`
}

type NotificationSent struct {
	NotificationID string   `json:"notification_id"`
	Recipient      string   `json:"recipient"`
	Kind           string   `json:"kind"`
	Channels       []string `json:"channels"`
	TicketID       string   `json:"ticket_id,omitempty"`
	AssetID        string   `json:"asset_id,omitempty"`
}

type NotificationRequested struct {
	Recipients []string `json:"recipients"`
	Kind       string   `json:"kind"`
	Title      string   `json:"title"`
	Body       string   `json:"body"`
	TicketID   string   `json:"ticket_id,omitempty"`
	AssetID    string   `json:"asset_id,omitempty"`
	Actor      string   `json:"actor"`
}

type ReportReady struct {
	ReportID   string   `json:"report_id"`
	Kind       string   `json:"kind"`
	Recipients []string `json:"recipients"`
}

type S3ObjectCreated struct {
	Bucket struct {
		Name string `json:"name"`
	} `json:"bucket"`
	Object struct {
		Key  string `json:"key"`
		Size int64  `json:"size"`
	} `json:"object"`
}

type Envelope struct {
	ID         string          `json:"id"`
	DetailType string          `json:"detail-type"`
	Source     string          `json:"source"`
	Time       time.Time       `json:"time"`
	Detail     json.RawMessage `json:"detail"`
}

func (e Envelope) Decode(into any) error {
	return json.Unmarshal(e.Detail, into)
}

type Publisher interface {
	Publish(ctx context.Context, source, detailType string, detail any) (string, error)
}

type EventBridge struct {
	client  *eventbridge.Client
	busName string
}

func NewEventBridge(client *eventbridge.Client, busName string) *EventBridge {
	return &EventBridge{client: client, busName: busName}
}

func (e *EventBridge) Publish(ctx context.Context, source, detailType string, detail any) (string, error) {
	body, err := json.Marshal(detail)
	if err != nil {
		return "", err
	}
	out, err := e.client.PutEvents(ctx, &eventbridge.PutEventsInput{
		Entries: []types.PutEventsRequestEntry{{
			EventBusName: aws.String(e.busName),
			Source:       aws.String(source),
			DetailType:   aws.String(detailType),
			Detail:       aws.String(string(body)),
		}},
	})
	if err != nil {
		return "", err
	}
	if out.FailedEntryCount > 0 {
		entry := out.Entries[0]
		return "", fmt.Errorf("put events: %s: %s", aws.ToString(entry.ErrorCode), aws.ToString(entry.ErrorMessage))
	}
	return aws.ToString(out.Entries[0].EventId), nil
}
