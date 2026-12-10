package domain

import (
	"path"
	"strings"
	"time"

	"example.com/zeta/internal/store"
)

type ScanStatus string

const (
	ScanPending ScanStatus = "pending"
	ScanClean   ScanStatus = "clean"
	ScanBlocked ScanStatus = "blocked"
)

const (
	OwnerTicket = "ticket"
	OwnerDraft  = "draft"
	MetaSK      = "META"
	MaxSize     = 25 << 20
)

var blockedSuffixes = []string{".exe", ".bat", ".ps1"}

var executableTypes = map[string]bool{
	"application/x-msdownload":                      true,
	"application/x-msdos-program":                   true,
	"application/x-executable":                      true,
	"application/x-sh":                              true,
	"application/vnd.microsoft.portable-executable": true,
}

func ValidOwnerKind(kind string) bool {
	return kind == OwnerTicket || kind == OwnerDraft
}

func AttachmentPK(id string) string {
	return "ATTACHMENT#" + id
}

func OwnerKey(kind, id string) string {
	return "OWNER#" + kind + "#" + id
}

func KeyIndex(s3Key string) string {
	return "KEY#" + s3Key
}

func ObjectKey(kind, ownerID, id, fileName string) string {
	return kind + "-" + ownerID + "/" + id + "/" + fileName
}

func CleanFileName(name string) string {
	name = strings.TrimSpace(path.Base(strings.ReplaceAll(name, "\\", "/")))
	if name == "." || name == "/" {
		return ""
	}
	return name
}

func Verdict(fileName, contentType string) ScanStatus {
	lower := strings.ToLower(fileName)
	for _, suffix := range blockedSuffixes {
		if strings.HasSuffix(lower, suffix) {
			return ScanBlocked
		}
	}
	base, _, _ := strings.Cut(strings.ToLower(contentType), ";")
	if executableTypes[strings.TrimSpace(base)] {
		return ScanBlocked
	}
	return ScanClean
}

type Attachment struct {
	PK      string `dynamodbav:"pk"`
	SK      string `dynamodbav:"sk"`
	OwnerPK string `dynamodbav:"owner_pk"`
	OwnerSK string `dynamodbav:"owner_sk"`
	KeyPK   string `dynamodbav:"key_pk"`

	ID          string     `dynamodbav:"id"`
	OwnerKind   string     `dynamodbav:"owner_kind"`
	OwnerID     string     `dynamodbav:"owner_id"`
	FileName    string     `dynamodbav:"file_name"`
	ContentType string     `dynamodbav:"content_type"`
	Size        int64      `dynamodbav:"size"`
	S3Key       string     `dynamodbav:"s3_key"`
	ScanStatus  ScanStatus `dynamodbav:"scan_status"`
	UploaderID  string     `dynamodbav:"uploader_id"`
	Uploaded    bool       `dynamodbav:"uploaded"`
	ScannedAt   *time.Time `dynamodbav:"scanned_at,omitempty"`
	Version     int64      `dynamodbav:"version"`
	LastActor   string     `dynamodbav:"last_actor"`
	CreatedAt   time.Time  `dynamodbav:"created_at"`
	UpdatedAt   time.Time  `dynamodbav:"updated_at"`
}

func (a *Attachment) Reindex() {
	a.PK = AttachmentPK(a.ID)
	a.SK = MetaSK
	a.OwnerPK = OwnerKey(a.OwnerKind, a.OwnerID)
	a.OwnerSK = store.TimeKey(a.CreatedAt)
	a.KeyPK = KeyIndex(a.S3Key)
}
