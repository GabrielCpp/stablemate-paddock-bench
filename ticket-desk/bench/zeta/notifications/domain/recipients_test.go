package domain

import (
	"testing"

	"example.com/zeta/internal/bus"
	"example.com/zeta/internal/changes"
)

func staffOnly(staff ...string) StaffCheck {
	return func(sub string) bool {
		for _, s := range staff {
			if s == sub {
				return true
			}
		}
		return false
	}
}

func snapshot() bus.Snapshot {
	return bus.Snapshot{
		"title":       "VPN drops",
		"customer_id": "casey",
		"assignee_id": "alex",
		"watcher_ids": []any{"dana", "blair"},
	}
}

func recipients(targets []Target) map[string]string {
	out := map[string]string{}
	for _, t := range targets {
		out[t.Recipient] = t.Kind
	}
	return out
}

func TestStatusChangeSkipsTheActor(t *testing.T) {
	ev := bus.TicketChanged{
		TicketID: "TD-1", Actor: "alex", Kind: "updated", Snapshot: snapshot(),
		Changes: []changes.Change{{Field: "status", From: "in_progress", To: "resolved"}},
	}
	got := recipients(TicketTargets(ev, staffOnly("alex", "blair")))
	if _, told := got["alex"]; told {
		t.Fatalf("the actor was notified: %v", got)
	}
	for _, sub := range []string{"casey", "dana", "blair"} {
		if got[sub] != KindTicketStatus {
			t.Errorf("%s: want %s, got %q", sub, KindTicketStatus, got[sub])
		}
	}
}

func TestAssignmentNotifiesTheNewAssignee(t *testing.T) {
	ev := bus.TicketChanged{
		TicketID: "TD-1", Actor: "morgan", Kind: "updated", Snapshot: snapshot(),
		Changes: []changes.Change{{Field: "assignee_id", From: "", To: "alex"}},
	}
	got := recipients(TicketTargets(ev, staffOnly("alex")))
	if got["alex"] != KindTicketAssigned || len(got) != 1 {
		t.Fatalf("unexpected recipients: %v", got)
	}
}

func TestInternalCommentReachesStaffOnly(t *testing.T) {
	ev := bus.TicketChanged{
		TicketID: "TD-1", Actor: "alex", Kind: "comment", Snapshot: snapshot(),
		Comment: &bus.Comment{Author: "alex", Internal: true, Body: "check the gateway", Mentions: []string{"dana", "casey"}},
	}
	got := recipients(TicketTargets(ev, staffOnly("alex", "dana", "blair")))
	if _, told := got["casey"]; told {
		t.Fatalf("a customer saw an internal comment: %v", got)
	}
	if got["dana"] != KindTicketMention {
		t.Errorf("dana: want a mention, got %q", got["dana"])
	}
	if got["blair"] != KindTicketComment {
		t.Errorf("blair: want a comment, got %q", got["blair"])
	}
}

func TestPublicCommentReachesTheCustomer(t *testing.T) {
	ev := bus.TicketChanged{
		TicketID: "TD-1", Actor: "alex", Kind: "comment", Snapshot: snapshot(),
		Comment: &bus.Comment{Author: "alex", Body: "restarted the tunnel"},
	}
	got := recipients(TicketTargets(ev, staffOnly("alex")))
	if got["casey"] != KindTicketComment {
		t.Fatalf("casey was not told: %v", got)
	}
}

func TestSlaTargetsDeduplicateLeadAndAssignee(t *testing.T) {
	ev := bus.SlaEvent{TicketID: "TD-2", Timer: "response", Assignee: "alex"}
	if got := SlaTargets(bus.DetailSlaBreached, ev, "alex"); len(got) != 1 || got[0].Kind != KindSlaBreached {
		t.Fatalf("unexpected targets: %v", got)
	}
	if got := SlaTargets(bus.DetailSlaBreachWarning, ev, "dana"); len(got) != 2 || got[0].Kind != KindSlaBreachWarning {
		t.Fatalf("unexpected targets: %v", got)
	}
}

func TestAssetTargetsGoToTheNewHolder(t *testing.T) {
	ev := bus.AssetChanged{AssetID: "AS-3", Actor: "alex", Changes: []changes.Change{{Field: "holder_id", From: "", To: "casey"}}}
	if got := AssetTargets(ev); len(got) != 1 || got[0].Recipient != "casey" {
		t.Fatalf("unexpected targets: %v", got)
	}
	ev.Actor = "casey"
	if got := AssetTargets(ev); len(got) != 0 {
		t.Fatalf("the actor was notified: %v", got)
	}
}
