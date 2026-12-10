package diff_test

import (
	"testing"

	"github.com/stretchr/testify/require"

	"example.com/zeta/dynamostream/diff"
	"example.com/zeta/internal/changes"
)

func ticket(fields map[string]any) map[string]any {
	base := map[string]any{"pk": "TICKET#TD-1", "sk": "META", "status": "open", "title": "VPN", "version": float64(1), "last_actor": "casey"}
	for name, value := range fields {
		base[name] = value
	}
	return base
}

func TestStatusAndAssigneeChangeTogether(t *testing.T) {
	oldImage := ticket(nil)
	newImage := ticket(map[string]any{"status": "in_progress", "assignee_id": "alex", "last_actor": "alex", "version": float64(2)})
	require.Equal(t, []changes.Change{
		{Field: "assignee_id", From: "", To: "alex"},
		{Field: "status", From: "open", To: "in_progress"},
	}, diff.Changes(oldImage, newImage))
}

func TestKeyFieldsAndBookkeepingAreNotChanges(t *testing.T) {
	oldImage := ticket(map[string]any{"status_pk": "STATUS#open", "updated_at": "a"})
	newImage := ticket(map[string]any{"status_pk": "STATUS#triaged", "updated_at": "b", "last_actor": "alex", "version": float64(2)})
	require.Empty(t, diff.Changes(oldImage, newImage))
}

func TestSlaStateAndResolvedAtAreIgnored(t *testing.T) {
	oldImage := ticket(map[string]any{"sla": map[string]any{"paused": false}})
	newImage := ticket(map[string]any{"sla": map[string]any{"paused": true}, "resolved_at": "2026-01-01T00:00:00Z"})
	require.Empty(t, diff.Changes(oldImage, newImage))
}

func TestListFieldsCompareByContent(t *testing.T) {
	oldImage := ticket(map[string]any{"watcher_ids": []any{"dana"}})
	same := ticket(map[string]any{"watcher_ids": []any{"dana"}})
	more := ticket(map[string]any{"watcher_ids": []any{"dana", "blair"}})
	require.Empty(t, diff.Changes(oldImage, same))
	require.Len(t, diff.Changes(oldImage, more), 1)
}

func TestSnapshotDropsKeysAndBookkeeping(t *testing.T) {
	snapshot := diff.Snapshot(ticket(map[string]any{"status_pk": "STATUS#open"}))
	require.Equal(t, map[string]any{"status": "open", "title": "VPN"}, snapshot)
}

func TestActorPrefersTheNewImage(t *testing.T) {
	require.Equal(t, "alex", diff.Actor(ticket(nil), ticket(map[string]any{"last_actor": "alex"})))
	require.Equal(t, "casey", diff.Actor(ticket(nil), nil))
}
