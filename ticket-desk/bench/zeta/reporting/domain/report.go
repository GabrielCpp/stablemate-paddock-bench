package domain

import (
	"sort"
	"strings"
	"time"

	"example.com/zeta/internal/store"
)

const (
	KindQueue    = "queue"
	KindWorkload = "workload"
	KindSla      = "sla"
	MetaSK       = "META"
	AdhocID      = "adhoc"
)

func ValidKind(kind string) bool {
	return kind == KindQueue || kind == KindWorkload || kind == KindSla
}

func SchedulePK(id string) string {
	return "SCHEDULE#" + id
}

func ResultSK(at time.Time) string {
	return "RESULT#" + store.TimeKey(at)
}

type Schedule struct {
	PK         string     `dynamodbav:"pk"`
	SK         string     `dynamodbav:"sk"`
	ID         string     `dynamodbav:"id"`
	Kind       string     `dynamodbav:"kind"`
	Cron       string     `dynamodbav:"cron"`
	Recipients []string   `dynamodbav:"recipients,omitempty"`
	CreatedBy  string     `dynamodbav:"created_by"`
	LastRunAt  *time.Time `dynamodbav:"last_run_at,omitempty"`
	LastActor  string     `dynamodbav:"last_actor"`
	CreatedAt  time.Time  `dynamodbav:"created_at"`
}

func (s *Schedule) Reindex() {
	s.PK = SchedulePK(s.ID)
	s.SK = MetaSK
}

type Result struct {
	PK          string    `dynamodbav:"pk"`
	SK          string    `dynamodbav:"sk"`
	ID          string    `dynamodbav:"id"`
	ScheduleID  string    `dynamodbav:"schedule_id"`
	Kind        string    `dynamodbav:"kind"`
	PayloadJSON string    `dynamodbav:"payload_json"`
	LastActor   string    `dynamodbav:"last_actor"`
	CreatedAt   time.Time `dynamodbav:"created_at"`
}

func (r *Result) Reindex() {
	r.PK = SchedulePK(r.ScheduleID)
	r.SK = ResultSK(r.CreatedAt)
}

type Row struct {
	Status    string
	Category  string
	Priority  string
	Team      string
	Assignee  string
	CreatedAt time.Time
}

type Period struct {
	From time.Time `json:"from"`
	To   time.Time `json:"to"`
}

type Queue struct {
	Period     Period         `json:"period"`
	Total      int            `json:"total"`
	ByStatus   map[string]int `json:"by_status"`
	ByCategory map[string]int `json:"by_category"`
	ByPriority map[string]int `json:"by_priority"`
	ByTeam     map[string]int `json:"by_team"`
}

func BuildQueue(period Period, rows []Row) Queue {
	q := Queue{Period: period, ByStatus: map[string]int{}, ByCategory: map[string]int{}, ByPriority: map[string]int{}, ByTeam: map[string]int{}}
	for _, r := range rows {
		q.Total++
		q.ByStatus[r.Status]++
		q.ByCategory[r.Category]++
		q.ByPriority[r.Priority]++
		team := r.Team
		if team == "" {
			team = "unassigned"
		}
		q.ByTeam[team]++
	}
	return q
}

type AgentLoad struct {
	AgentID          string `json:"agent_id"`
	AgentName        string `json:"agent_name"`
	Open             int    `json:"open"`
	InProgress       int    `json:"in_progress"`
	MedianAgeSeconds int64  `json:"median_age_seconds"`
}

func BuildWorkload(rows []Row, names map[string]string, now time.Time) []AgentLoad {
	type acc struct {
		load AgentLoad
		ages []int64
	}
	byAgent := map[string]*acc{}
	for _, r := range rows {
		if r.Assignee == "" {
			continue
		}
		a, ok := byAgent[r.Assignee]
		if !ok {
			a = &acc{load: AgentLoad{AgentID: r.Assignee, AgentName: names[r.Assignee]}}
			byAgent[r.Assignee] = a
		}
		switch r.Status {
		case "in_progress":
			a.load.InProgress++
		default:
			a.load.Open++
		}
		a.ages = append(a.ages, int64(now.Sub(r.CreatedAt).Seconds()))
	}
	out := make([]AgentLoad, 0, len(byAgent))
	for _, a := range byAgent {
		sort.Slice(a.ages, func(i, j int) bool { return a.ages[i] < a.ages[j] })
		a.load.MedianAgeSeconds = a.ages[len(a.ages)/2]
		out = append(out, a.load)
	}
	sort.Slice(out, func(i, j int) bool { return out[i].AgentID < out[j].AgentID })
	return out
}

type TeamSla struct {
	TeamID               string  `json:"team_id"`
	ResponseMet          int     `json:"response_met"`
	ResponseBreached     int     `json:"response_breached"`
	ResolutionMet        int     `json:"resolution_met"`
	ResolutionBreached   int     `json:"resolution_breached"`
	AvgResponseMinutes   float64 `json:"avg_response_minutes"`
	AvgResolutionMinutes float64 `json:"avg_resolution_minutes"`
}

type SlaReport struct {
	Period Period    `json:"period"`
	Teams  []TeamSla `json:"teams"`
}

func fieldMatches(field string, value int) bool {
	for _, part := range strings.Split(field, ",") {
		step := 1
		base := part
		if i := strings.Index(part, "/"); i >= 0 {
			n, ok := atoi(part[i+1:])
			if !ok || n <= 0 {
				return false
			}
			step, base = n, part[:i]
		}
		lo, hi := 0, 1<<30
		switch {
		case base == "*":
		case strings.Contains(base, "-"):
			bounds := strings.SplitN(base, "-", 2)
			a, okA := atoi(bounds[0])
			b, okB := atoi(bounds[1])
			if !okA || !okB {
				return false
			}
			lo, hi = a, b
		default:
			n, ok := atoi(base)
			if !ok {
				return false
			}
			if step == 1 && !strings.Contains(part, "/") {
				if n == value {
					return true
				}
				continue
			}
			lo, hi = n, 1<<30
		}
		if value >= lo && value <= hi && (value-lo)%step == 0 {
			return true
		}
	}
	return false
}

func atoi(s string) (int, bool) {
	if s == "" {
		return 0, false
	}
	n := 0
	for _, r := range s {
		if r < '0' || r > '9' {
			return 0, false
		}
		n = n*10 + int(r-'0')
	}
	return n, true
}

func ValidCron(expr string) bool {
	fields := strings.Fields(expr)
	if len(fields) != 5 {
		return false
	}
	for _, f := range fields {
		for _, part := range strings.Split(f, ",") {
			if part == "" || strings.Trim(part, "0123456789*/-") != "" {
				return false
			}
		}
	}
	return true
}

func CronMatches(expr string, at time.Time) bool {
	f := strings.Fields(expr)
	if len(f) != 5 {
		return false
	}
	at = at.UTC()
	return fieldMatches(f[0], at.Minute()) &&
		fieldMatches(f[1], at.Hour()) &&
		fieldMatches(f[2], at.Day()) &&
		fieldMatches(f[3], int(at.Month())) &&
		fieldMatches(f[4], int(at.Weekday()))
}

func Due(expr string, after, now time.Time) bool {
	start := after.UTC().Truncate(time.Minute).Add(time.Minute)
	limit := now.UTC().Truncate(time.Minute)
	if limit.Sub(start) > 7*24*time.Hour {
		start = limit.Add(-7 * 24 * time.Hour)
	}
	for t := start; !t.After(limit); t = t.Add(time.Minute) {
		if CronMatches(expr, t) {
			return true
		}
	}
	return false
}
