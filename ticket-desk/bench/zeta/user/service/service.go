package service

import (
	"context"
	"sort"
	"strings"

	"example.com/zeta/internal/apperr"
	"example.com/zeta/internal/auth"
	"example.com/zeta/internal/clock"
	"example.com/zeta/internal/pagination"
	"example.com/zeta/user/domain"
)

type Repository interface {
	User(ctx context.Context, sub string) (domain.User, bool, error)
	CreateUser(ctx context.Context, user domain.User) error
	SaveUser(ctx context.Context, user domain.User) error
	ByEmail(ctx context.Context, email string) ([]domain.User, error)
	ByRole(ctx context.Context, role string) ([]domain.User, error)
	AllUsers(ctx context.Context) ([]domain.User, error)
	Team(ctx context.Context, id string) (domain.Team, error)
	CreateTeam(ctx context.Context, team domain.Team) error
	SaveTeam(ctx context.Context, team domain.Team) error
	Teams(ctx context.Context) ([]domain.Team, error)
}

type Service struct {
	repo  Repository
	clock clock.Clock
}

func New(repo Repository, clk clock.Clock) *Service {
	return &Service{repo: repo, clock: clk}
}

type Caller struct {
	User   domain.User
	System bool
}

func (c Caller) Staff() bool {
	return c.System || c.User.Staff()
}

func (c Caller) Admin() bool {
	return c.System || c.User.Role == auth.RoleAdmin
}

func (c Caller) Sub() string {
	if c.System {
		return "system"
	}
	return c.User.Sub
}

func (s *Service) Caller(ctx context.Context) (Caller, error) {
	claims, err := auth.Require(ctx)
	if err != nil {
		return Caller{}, err
	}
	if claims.Role == auth.RoleSystem {
		return Caller{System: true, User: domain.User{Sub: claims.Sub, Role: auth.RoleSystem}}, nil
	}
	user, err := s.ensure(ctx, claims)
	return Caller{User: user}, err
}

func (s *Service) ensure(ctx context.Context, claims auth.Claims) (domain.User, error) {
	user, found, err := s.repo.User(ctx, claims.Sub)
	if err != nil || found {
		return user, err
	}
	created := domain.NewUser(claims.Sub, claims.Email, claims.Name, claims.Phone, claims.Role, s.clock.Now())
	if err := s.repo.CreateUser(ctx, created); err != nil {
		if apperr.Is(err, apperr.KindConflict) {
			user, _, err = s.repo.User(ctx, claims.Sub)
			return user, err
		}
		return domain.User{}, err
	}
	return created, nil
}

func (s *Service) Me(ctx context.Context) (domain.User, error) {
	caller, err := s.Caller(ctx)
	if err != nil {
		return domain.User{}, err
	}
	if caller.System {
		return domain.User{}, apperr.Invalid("a service has no profile")
	}
	return caller.User, nil
}

type View struct {
	domain.User
	ShowEmail bool
	ShowPhone bool
}

func (s *Service) Get(ctx context.Context, sub string) (View, error) {
	caller, err := s.Caller(ctx)
	if err != nil {
		return View{}, err
	}
	user, err := s.lookup(ctx, sub)
	if err != nil {
		return View{}, err
	}
	return View{User: user, ShowEmail: caller.Staff() || caller.User.Sub == user.Sub, ShowPhone: caller.System || caller.User.Sub == user.Sub}, nil
}

func (s *Service) lookup(ctx context.Context, sub string) (domain.User, error) {
	if sub == "" {
		return domain.User{}, apperr.Invalid("sub is required")
	}
	user, found, err := s.repo.User(ctx, sub)
	if err != nil {
		return domain.User{}, err
	}
	if found {
		return user, nil
	}
	if !strings.Contains(sub, "@") {
		all, err := s.repo.AllUsers(ctx)
		if err != nil {
			return domain.User{}, err
		}
		for _, candidate := range all {
			if strings.HasPrefix(candidate.Email, strings.ToLower(sub)+"@") {
				return candidate, nil
			}
		}
	} else {
		matches, err := s.repo.ByEmail(ctx, sub)
		if err != nil {
			return domain.User{}, err
		}
		if len(matches) > 0 {
			return matches[0], nil
		}
	}
	return domain.User{}, apperr.NotFound("user %s not found", sub)
}

func (s *Service) requireAdmin(ctx context.Context) (Caller, error) {
	caller, err := s.Caller(ctx)
	if err != nil {
		return Caller{}, err
	}
	if !caller.Admin() {
		return Caller{}, apperr.Forbidden("this action is for admins")
	}
	return caller, nil
}

func (s *Service) requireStaff(ctx context.Context) (Caller, error) {
	caller, err := s.Caller(ctx)
	if err != nil {
		return Caller{}, err
	}
	if !caller.Staff() {
		return Caller{}, apperr.Forbidden("this action is for agents")
	}
	return caller, nil
}

type Page struct {
	Users     []domain.User
	NextToken string
}

func (s *Service) List(ctx context.Context, role auth.Role, size int32, token string) (Page, error) {
	if _, err := s.requireAdmin(ctx); err != nil {
		return Page{}, err
	}
	var users []domain.User
	var err error
	if role != "" {
		users, err = s.repo.ByRole(ctx, string(role))
	} else {
		users, err = s.repo.AllUsers(ctx)
	}
	if err != nil {
		return Page{}, err
	}
	sortByName(users)
	page, next, err := pagination.Page(users, size, token)
	return Page{Users: page, NextToken: next}, err
}

func sortByName(users []domain.User) {
	sort.SliceStable(users, func(i, j int) bool {
		return strings.ToLower(users[i].Name) < strings.ToLower(users[j].Name)
	})
}

func (s *Service) Agents(ctx context.Context, teamID string) ([]domain.User, error) {
	if _, err := s.requireStaff(ctx); err != nil {
		return nil, err
	}
	agents, err := s.repo.ByRole(ctx, string(auth.RoleAgent))
	if err != nil {
		return nil, err
	}
	var out []domain.User
	for _, a := range agents {
		if teamID == "" || a.TeamID == teamID {
			out = append(out, a)
		}
	}
	sortByName(out)
	return out, nil
}

func (s *Service) SetRole(ctx context.Context, sub string, role auth.Role) (domain.User, error) {
	caller, err := s.requireAdmin(ctx)
	if err != nil {
		return domain.User{}, err
	}
	if !domain.ValidRole(role) {
		return domain.User{}, apperr.Invalid("role must be customer, agent or admin")
	}
	user, found, err := s.repo.User(ctx, sub)
	if err != nil {
		return domain.User{}, err
	}
	if !found {
		return domain.User{}, apperr.NotFound("user %s not found", sub)
	}
	user.Role = role
	user.UpdatedAt = s.clock.Now()
	user.LastActor = caller.Sub()
	return user, s.repo.SaveUser(ctx, user)
}

func (s *Service) Preferences(ctx context.Context, sub string) (domain.User, error) {
	caller, err := s.Caller(ctx)
	if err != nil {
		return domain.User{}, err
	}
	if sub == "" || (!caller.System && sub == caller.User.Sub) {
		if caller.System {
			return domain.User{}, apperr.Invalid("sub is required")
		}
		return caller.User, nil
	}
	if !caller.System {
		return domain.User{}, apperr.Forbidden("preferences are private")
	}
	user, found, err := s.repo.User(ctx, sub)
	if err != nil {
		return domain.User{}, err
	}
	if !found {
		return domain.User{}, apperr.NotFound("user %s not found", sub)
	}
	return user, nil
}

type PrefsInput struct {
	Kinds    []domain.KindPref
	Locale   string
	TimeZone string
}

func (s *Service) SetPreferences(ctx context.Context, in PrefsInput) (domain.User, error) {
	caller, err := s.Caller(ctx)
	if err != nil {
		return domain.User{}, err
	}
	if caller.System {
		return domain.User{}, apperr.Invalid("a service has no preferences")
	}
	user := caller.User
	merged, ok := domain.MergePrefs(user.Prefs, in.Kinds)
	if !ok {
		return domain.User{}, apperr.Invalid("unknown notification kind")
	}
	user.Prefs = merged
	if in.Locale != "" {
		user.Locale = in.Locale
	}
	if in.TimeZone != "" {
		user.TimeZone = in.TimeZone
	}
	user.UpdatedAt = s.clock.Now()
	user.LastActor = user.Sub
	return user, s.repo.SaveUser(ctx, user)
}

func (s *Service) CreateTeam(ctx context.Context, name, lead string, members []string) (domain.Team, error) {
	caller, err := s.requireAdmin(ctx)
	if err != nil {
		return domain.Team{}, err
	}
	if !domain.ValidTeamName(name) {
		return domain.Team{}, apperr.Invalid("team name is required")
	}
	team := domain.NewTeam(domain.TeamID(name), strings.TrimSpace(name), lead, domain.Unique(members), caller.Sub(), s.clock.Now())
	if err := s.checkMembers(ctx, team); err != nil {
		return domain.Team{}, err
	}
	if err := s.repo.CreateTeam(ctx, team); err != nil {
		return domain.Team{}, err
	}
	return team, s.syncMembers(ctx, team, nil, caller.Sub())
}

func (s *Service) checkMembers(ctx context.Context, team domain.Team) error {
	for _, sub := range team.MemberIDs {
		user, found, err := s.repo.User(ctx, sub)
		if err != nil {
			return err
		}
		if !found || !user.Staff() {
			return apperr.Invalid("%s is not an agent", sub)
		}
	}
	return nil
}

func (s *Service) syncMembers(ctx context.Context, team domain.Team, previous []string, actor string) error {
	now := s.clock.Now()
	for _, sub := range previous {
		if containsString(team.MemberIDs, sub) {
			continue
		}
		user, found, err := s.repo.User(ctx, sub)
		if err != nil || !found || user.TeamID != team.ID {
			continue
		}
		user.TeamID, user.IsTeamLead = "", false
		user.UpdatedAt, user.LastActor = now, actor
		if err := s.repo.SaveUser(ctx, user); err != nil {
			return err
		}
	}
	for _, sub := range team.MemberIDs {
		user, found, err := s.repo.User(ctx, sub)
		if err != nil {
			return err
		}
		if !found {
			continue
		}
		lead := sub == team.LeadID
		if user.TeamID == team.ID && user.IsTeamLead == lead {
			continue
		}
		user.TeamID, user.IsTeamLead = team.ID, lead
		user.UpdatedAt, user.LastActor = now, actor
		if err := s.repo.SaveUser(ctx, user); err != nil {
			return err
		}
	}
	return nil
}

func containsString(list []string, value string) bool {
	for _, item := range list {
		if item == value {
			return true
		}
	}
	return false
}

func (s *Service) UpdateTeam(ctx context.Context, id, name, lead string) (domain.Team, error) {
	caller, err := s.requireAdmin(ctx)
	if err != nil {
		return domain.Team{}, err
	}
	team, err := s.repo.Team(ctx, id)
	if err != nil {
		return domain.Team{}, err
	}
	previous := team.MemberIDs
	if name != "" {
		if !domain.ValidTeamName(name) {
			return domain.Team{}, apperr.Invalid("team name is invalid")
		}
		team.Name = strings.TrimSpace(name)
	}
	if lead != "" {
		team.LeadID = lead
		team.MemberIDs = domain.Add(team.MemberIDs, lead)
	}
	team.UpdatedAt, team.LastActor = s.clock.Now(), caller.Sub()
	if err := s.checkMembers(ctx, team); err != nil {
		return domain.Team{}, err
	}
	if err := s.repo.SaveTeam(ctx, team); err != nil {
		return domain.Team{}, err
	}
	return team, s.syncMembers(ctx, team, previous, caller.Sub())
}

func (s *Service) SetTeamMembers(ctx context.Context, id string, members []string) (domain.Team, error) {
	caller, err := s.requireAdmin(ctx)
	if err != nil {
		return domain.Team{}, err
	}
	team, err := s.repo.Team(ctx, id)
	if err != nil {
		return domain.Team{}, err
	}
	previous := team.MemberIDs
	team.MemberIDs = domain.Unique(members)
	if team.LeadID != "" {
		team.MemberIDs = domain.Add(team.MemberIDs, team.LeadID)
	}
	team.UpdatedAt, team.LastActor = s.clock.Now(), caller.Sub()
	if err := s.checkMembers(ctx, team); err != nil {
		return domain.Team{}, err
	}
	if err := s.repo.SaveTeam(ctx, team); err != nil {
		return domain.Team{}, err
	}
	return team, s.syncMembers(ctx, team, previous, caller.Sub())
}

func (s *Service) Team(ctx context.Context, id string) (domain.Team, error) {
	if _, err := s.requireStaff(ctx); err != nil {
		return domain.Team{}, err
	}
	return s.repo.Team(ctx, id)
}

func (s *Service) ListTeams(ctx context.Context) ([]domain.Team, error) {
	if _, err := s.requireStaff(ctx); err != nil {
		return nil, err
	}
	teams, err := s.repo.Teams(ctx)
	if err != nil {
		return nil, err
	}
	sort.Slice(teams, func(i, j int) bool { return teams[i].Name < teams[j].Name })
	return teams, nil
}
