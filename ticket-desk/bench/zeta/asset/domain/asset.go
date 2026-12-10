package domain

import (
	"strings"
	"time"

	"example.com/zeta/internal/store"
)

type Kind string

const (
	KindLaptop     Kind = "laptop"
	KindMonitor    Kind = "monitor"
	KindPhone      Kind = "phone"
	KindPeripheral Kind = "peripheral"
	KindLicense    Kind = "license"
)

type Status string

const (
	StatusInStock  Status = "in_stock"
	StatusAssigned Status = "assigned"
	StatusInRepair Status = "in_repair"
	StatusRetired  Status = "retired"
)

const (
	MetaSK        = "META"
	HistoryPrefix = "HISTORY#"
	tagLockSK     = "LOCK"
)

func ValidKind(kind Kind) bool {
	switch kind {
	case KindLaptop, KindMonitor, KindPhone, KindPeripheral, KindLicense:
		return true
	}
	return false
}

func AssetPK(id string) string {
	return "ASSET#" + id
}

func TagLockPK(tag string) string {
	return "TAG#" + strings.ToUpper(tag)
}

func TagLockSK() string {
	return tagLockSK
}

type Asset struct {
	PK       string `dynamodbav:"pk"`
	SK       string `dynamodbav:"sk"`
	HolderPK string `dynamodbav:"holder_pk,omitempty"`
	HolderSK string `dynamodbav:"holder_sk,omitempty"`
	TagPK    string `dynamodbav:"tag_pk"`
	StatusPK string `dynamodbav:"status_pk"`
	StatusSK string `dynamodbav:"status_sk"`

	ID           string     `dynamodbav:"id"`
	Tag          string     `dynamodbav:"tag"`
	Kind         Kind       `dynamodbav:"kind"`
	Model        string     `dynamodbav:"model"`
	Serial       string     `dynamodbav:"serial"`
	Status       Status     `dynamodbav:"status"`
	HolderID     string     `dynamodbav:"holder_id,omitempty"`
	Location     string     `dynamodbav:"location"`
	PurchaseDate *time.Time `dynamodbav:"purchase_date,omitempty"`
	WarrantyEnd  *time.Time `dynamodbav:"warranty_end,omitempty"`
	Notes        string     `dynamodbav:"notes"`
	Version      int64      `dynamodbav:"version"`
	LastActor    string     `dynamodbav:"last_actor"`
	CreatedAt    time.Time  `dynamodbav:"created_at"`
	UpdatedAt    time.Time  `dynamodbav:"updated_at"`
}

func (a *Asset) Reindex() {
	a.PK = AssetPK(a.ID)
	a.SK = MetaSK
	a.TagPK = "TAG#" + strings.ToUpper(a.Tag)
	updated := store.TimeKey(a.UpdatedAt)
	a.StatusPK, a.StatusSK = "STATUS#"+string(a.Status), updated
	a.HolderPK, a.HolderSK = "", ""
	if a.HolderID != "" {
		a.HolderPK, a.HolderSK = "HOLDER#"+a.HolderID, updated
	}
}

func (a Asset) HeldBy(sub string) bool {
	return a.HolderID != "" && a.HolderID == sub
}

func (a Asset) Matches(query string) bool {
	q := strings.ToLower(strings.TrimSpace(query))
	if q == "" {
		return true
	}
	return strings.Contains(strings.ToLower(a.Tag), q) ||
		strings.Contains(strings.ToLower(a.Serial), q) ||
		strings.HasPrefix(strings.ToLower(a.Model), q)
}

type History struct {
	PK        string    `dynamodbav:"pk"`
	SK        string    `dynamodbav:"sk"`
	ID        string    `dynamodbav:"id"`
	AssetID   string    `dynamodbav:"asset_id"`
	Field     string    `dynamodbav:"field"`
	From      string    `dynamodbav:"from"`
	To        string    `dynamodbav:"to"`
	ActorID   string    `dynamodbav:"actor_id"`
	TicketID  string    `dynamodbav:"ticket_id,omitempty"`
	LastActor string    `dynamodbav:"last_actor"`
	At        time.Time `dynamodbav:"at"`
}

func NewHistory(assetID string, n int, field, from, to, actor, ticketID string, at time.Time) History {
	id := store.TimeKey(at) + "-" + string(rune('a'+n))
	return History{
		PK:        AssetPK(assetID),
		SK:        HistoryPrefix + id,
		ID:        id,
		AssetID:   assetID,
		Field:     field,
		From:      from,
		To:        to,
		ActorID:   actor,
		TicketID:  ticketID,
		LastActor: actor,
		At:        at,
	}
}

type TagLock struct {
	PK      string `dynamodbav:"pk"`
	SK      string `dynamodbav:"sk"`
	AssetID string `dynamodbav:"asset_id"`
}

func NewTagLock(tag, assetID string) TagLock {
	return TagLock{PK: TagLockPK(tag), SK: tagLockSK, AssetID: assetID}
}

func CanAssign(status Status) bool {
	return status == StatusInStock || status == StatusAssigned
}
