package domain

import (
	"sort"
	"strings"
	"time"

	"example.com/zeta/internal/auth"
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
	MetaSK               = "META"
	UserPrefix           = "USER#"
	TeamPrefix           = "TEAM#"
	DefaultLocale        = "en"
	DefaultTimeZone      = "Europe/Paris"
	maxNameLength        = 120
	maxTeamNameLength    = 80
	minTeamIDLength      = 2
	teamIDSeparator      = "-"
	teamIDChars          = "abcdefghijklmnopqrstuvwxyz0123456789"
)

func Kinds() []string {
	return []string{
		KindTicketAssigned, KindTicketStatus, KindTicketComment, KindTicketMention,
		KindSlaBreachWarning, KindSlaBreached, KindAssetAssigned, KindReportReady,
	}
}

type KindPref struct {
	Kind  string `dynamodbav:"kind"`
	Push  bool   `dynamodbav:"push"`
	SMS   bool   `dynamodbav:"sms"`
	InApp bool   `dynamodbav:"in_app"`
}

type User struct {
	PK         string     `dynamodbav:"pk"`
	SK         string     `dynamodbav:"sk"`
	RolePK     string     `dynamodbav:"role_pk"`
	RoleSK     string     `dynamodbav:"role_sk"`
	EmailPK    string     `dynamodbav:"email_pk,omitempty"`
	Sub        string     `dynamodbav:"sub"`
	Email      string     `dynamodbav:"email"`
	Name       string     `dynamodbav:"name"`
	Phone      string     `dynamodbav:"phone,omitempty"`
	Role       auth.Role  `dynamodbav:"role"`
	TeamID     string     `dynamodbav:"team_id,omitempty"`
	IsTeamLead bool       `dynamodbav:"is_team_lead"`
	Locale     string     `dynamodbav:"locale,omitempty"`
	TimeZone   string     `dynamodbav:"time_zone,omitempty"`
	Prefs      []KindPref `dynamodbav:"prefs,omitempty"`
	LastActor  string     `dynamodbav:"last_actor"`
	CreatedAt  time.Time  `dynamodbav:"created_at"`
	UpdatedAt  time.Time  `dynamodbav:"updated_at"`
}

func (u *User) Reindex() {
	u.PK = UserPrefix + u.Sub
	u.SK = MetaSK
	u.RolePK = "ROLE#" + string(u.Role)
	u.RoleSK = strings.ToLower(u.Name) + "#" + u.Sub
	u.EmailPK = ""
	if u.Email != "" {
		u.EmailPK = "EMAIL#" + strings.ToLower(u.Email)
	}
}

func (u User) Staff() bool {
	return u.Role == auth.RoleAgent || u.Role == auth.RoleAdmin
}

func ValidRole(role auth.Role) bool {
	return role == auth.RoleCustomer || role == auth.RoleAgent || role == auth.RoleAdmin
}

func NewUser(sub, email, name, phone string, role auth.Role, now time.Time) User {
	if !ValidRole(role) {
		role = auth.RoleCustomer
	}
	name = strings.TrimSpace(name)
	if name == "" {
		name = DisplayName(email, sub)
	}
	u := User{
		Sub:       sub,
		Email:     strings.ToLower(email),
		Name:      name,
		Phone:     phone,
		Role:      role,
		LastActor: sub,
		CreatedAt: now,
		UpdatedAt: now,
	}
	u.Reindex()
	return u
}

func DisplayName(email, sub string) string {
	local := sub
	if at := strings.Index(email, "@"); at > 0 {
		local = email[:at]
	}
	if len(local) > maxNameLength {
		local = local[:maxNameLength]
	}
	return strings.ToUpper(local[:1]) + local[1:]
}

func DefaultPrefs(role auth.Role) []KindPref {
	sms := role == auth.RoleCustomer
	prefs := make([]KindPref, 0, len(Kinds()))
	for _, kind := range Kinds() {
		prefs = append(prefs, KindPref{
			Kind:  kind,
			Push:  true,
			SMS:   sms && strings.HasPrefix(kind, "ticket."),
			InApp: true,
		})
	}
	return prefs
}

func (u User) EffectivePrefs() []KindPref {
	stored := map[string]KindPref{}
	for _, p := range u.Prefs {
		stored[p.Kind] = p
	}
	out := DefaultPrefs(u.Role)
	for i, p := range out {
		if override, ok := stored[p.Kind]; ok {
			override.InApp = true
			out[i] = override
		}
	}
	return out
}

func MergePrefs(current []KindPref, updates []KindPref) ([]KindPref, bool) {
	known := map[string]bool{}
	for _, kind := range Kinds() {
		known[kind] = true
	}
	byKind := map[string]KindPref{}
	for _, p := range current {
		byKind[p.Kind] = p
	}
	for _, p := range updates {
		if !known[p.Kind] {
			return nil, false
		}
		p.InApp = true
		byKind[p.Kind] = p
	}
	merged := make([]KindPref, 0, len(byKind))
	for _, p := range byKind {
		merged = append(merged, p)
	}
	sort.Slice(merged, func(i, j int) bool { return merged[i].Kind < merged[j].Kind })
	return merged, true
}

type Team struct {
	PK        string    `dynamodbav:"pk"`
	SK        string    `dynamodbav:"sk"`
	ID        string    `dynamodbav:"id"`
	Name      string    `dynamodbav:"name"`
	LeadID    string    `dynamodbav:"lead_id,omitempty"`
	MemberIDs []string  `dynamodbav:"member_ids,omitempty"`
	LastActor string    `dynamodbav:"last_actor"`
	UpdatedAt time.Time `dynamodbav:"updated_at"`
}

func NewTeam(id, name, lead string, members []string, actor string, now time.Time) Team {
	team := Team{PK: TeamPrefix + id, SK: MetaSK, ID: id, Name: name, LeadID: lead, LastActor: actor, UpdatedAt: now}
	team.MemberIDs = members
	if lead != "" {
		team.MemberIDs = Add(team.MemberIDs, lead)
	}
	return team
}

func TeamID(name string) string {
	var b strings.Builder
	lastSeparator := true
	for _, r := range strings.ToLower(strings.TrimSpace(name)) {
		if strings.ContainsRune(teamIDChars, r) {
			b.WriteRune(r)
			lastSeparator = false
		} else if !lastSeparator {
			b.WriteString(teamIDSeparator)
			lastSeparator = true
		}
	}
	return strings.Trim(b.String(), teamIDSeparator)
}

func ValidTeamName(name string) bool {
	trimmed := strings.TrimSpace(name)
	return len(TeamID(trimmed)) >= minTeamIDLength && len(trimmed) <= maxTeamNameLength
}

func Add(list []string, value string) []string {
	for _, item := range list {
		if item == value {
			return list
		}
	}
	return append(append([]string(nil), list...), value)
}

func Remove(list []string, value string) []string {
	var out []string
	for _, item := range list {
		if item != value {
			out = append(out, item)
		}
	}
	return out
}

func Unique(list []string) []string {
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
