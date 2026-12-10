package domain

import (
	"fmt"
	"sort"

	"example.com/zeta/internal/bus"
	"example.com/zeta/internal/changes"
)

const (
	KindTicketAssigned   = "ticket.assigned"
	KindTicketStatus     = "ticket.status"
	KindTicketComment    = "ticket.comment"
	KindTicketMention    = "ticket.mention"
	KindSlaBreachWarning = "sla.breach_warning"
	KindSlaBreached      = "sla.breached"
	KindAssetAssigned    = "asset.assigned"
	KindReportReady      = "report.ready"
)

type Target struct {
	Recipient string
	Kind      string
	Title     string
	Body      string
	TicketID  string
	AssetID   string
}

type StaffCheck func(sub string) bool

func TicketTargets(ev bus.TicketChanged, isStaff StaffCheck) []Target {
	snap := ev.Snapshot
	id := ev.TicketID
	title := snap.String("title")
	parties := unique(append([]string{snap.String("customer_id"), snap.String("assignee_id")}, snap.Strings("watcher_ids")...))
	picked := map[string]Target{}
	add := func(t Target) {
		if t.Recipient == "" || t.Recipient == ev.Actor {
			return
		}
		if _, taken := picked[t.Recipient]; !taken {
			t.TicketID = id
			picked[t.Recipient] = t
		}
	}
	switch ev.Kind {
	case "comment":
		if ev.Comment == nil {
			return nil
		}
		for _, sub := range unique(ev.Comment.Mentions) {
			if ev.Comment.Internal && !isStaff(sub) {
				continue
			}
			add(Target{Recipient: sub, Kind: KindTicketMention, Title: fmt.Sprintf("You were mentioned on %s", id), Body: ev.Comment.Body})
		}
		for _, sub := range parties {
			if ev.Comment.Internal && !isStaff(sub) {
				continue
			}
			add(Target{Recipient: sub, Kind: KindTicketComment, Title: fmt.Sprintf("New comment on %s", id), Body: ev.Comment.Body})
		}
	case "created":
		for _, sub := range parties {
			add(Target{Recipient: sub, Kind: KindTicketStatus, Title: fmt.Sprintf("%s was opened", id), Body: title})
		}
	default:
		if change, ok := changes.Lookup(ev.Changes, "assignee_id"); ok && change.To != "" {
			add(Target{Recipient: change.To, Kind: KindTicketAssigned, Title: fmt.Sprintf("%s was assigned to you", id), Body: title})
		}
		if change, ok := changes.Lookup(ev.Changes, "status"); ok {
			for _, sub := range parties {
				add(Target{Recipient: sub, Kind: KindTicketStatus, Title: fmt.Sprintf("%s is now %s", id, change.To), Body: title})
			}
		}
	}
	return ordered(picked)
}

func SlaTargets(detail string, ev bus.SlaEvent, lead string) []Target {
	kind := KindSlaBreached
	verb := "breached"
	if detail == bus.DetailSlaBreachWarning {
		kind = KindSlaBreachWarning
		verb = "is about to breach"
	}
	picked := map[string]Target{}
	for _, sub := range []string{lead, ev.Assignee} {
		if sub == "" {
			continue
		}
		picked[sub] = Target{
			Recipient: sub,
			Kind:      kind,
			Title:     fmt.Sprintf("%s %s timer %s", ev.TicketID, ev.Timer, verb),
			Body:      ev.Title,
			TicketID:  ev.TicketID,
		}
	}
	return ordered(picked)
}

func AssetTargets(ev bus.AssetChanged) []Target {
	change, ok := changes.Lookup(ev.Changes, "holder_id")
	if !ok || change.To == "" || change.To == ev.Actor {
		return nil
	}
	return []Target{{
		Recipient: change.To,
		Kind:      KindAssetAssigned,
		Title:     fmt.Sprintf("%s was assigned to you", ev.AssetID),
		Body:      ev.Snapshot.String("name"),
		AssetID:   ev.AssetID,
	}}
}

func ReportTargets(ev bus.ReportReady) []Target {
	picked := map[string]Target{}
	for _, sub := range ev.Recipients {
		picked[sub] = Target{Recipient: sub, Kind: KindReportReady, Title: fmt.Sprintf("Report %s is ready", ev.ReportID), Body: ev.Kind}
	}
	return ordered(picked)
}

func RequestedTargets(ev bus.NotificationRequested) []Target {
	picked := map[string]Target{}
	for _, sub := range ev.Recipients {
		if sub == "" || sub == ev.Actor {
			continue
		}
		picked[sub] = Target{Recipient: sub, Kind: ev.Kind, Title: ev.Title, Body: ev.Body, TicketID: ev.TicketID, AssetID: ev.AssetID}
	}
	return ordered(picked)
}

func ordered(picked map[string]Target) []Target {
	out := make([]Target, 0, len(picked))
	for _, t := range picked {
		out = append(out, t)
	}
	sort.Slice(out, func(i, j int) bool { return out[i].Recipient < out[j].Recipient })
	return out
}

func unique(list []string) []string {
	seen := map[string]bool{}
	var out []string
	for _, item := range list {
		if item != "" && !seen[item] {
			seen[item] = true
			out = append(out, item)
		}
	}
	return out
}
