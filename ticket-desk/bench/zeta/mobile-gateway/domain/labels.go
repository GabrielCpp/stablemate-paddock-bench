package domain

import "strings"

var statusLabels = map[string]string{
	"open":             "Received",
	"triaged":          "Being looked at",
	"in_progress":      "In progress",
	"pending_customer": "Waiting for you",
	"resolved":         "Resolved",
	"closed":           "Closed",
	"cancelled":        "Cancelled",
}

func StatusLabel(status string) string {
	if label, ok := statusLabels[status]; ok {
		return label
	}
	return status
}

func EnumName(text, prefix string) string {
	return strings.ToLower(strings.TrimPrefix(text, prefix))
}

func EnumValue(name, prefix string, values map[string]int32) (int32, bool) {
	value, ok := values[prefix+strings.ToUpper(name)]
	return value, ok
}

func CanComment(status string) bool {
	return status != "closed" && status != "cancelled"
}

func CanReopen(status string) bool {
	return status == "resolved"
}

func Open(status string) bool {
	switch status {
	case "resolved", "closed", "cancelled":
		return false
	}
	return true
}
