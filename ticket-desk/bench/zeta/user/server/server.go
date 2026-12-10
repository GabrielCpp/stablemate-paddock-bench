package server

import (
	"context"

	"google.golang.org/grpc"
	"google.golang.org/protobuf/types/known/timestamppb"

	userv1 "example.com/zeta/gen/go/user/v1"
	"example.com/zeta/internal/apperr"
	"example.com/zeta/internal/auth"
	"example.com/zeta/user/domain"
	"example.com/zeta/user/service"
)

type Server struct {
	userv1.UnimplementedUserServiceServer
	users *service.Service
}

func New(users *service.Service) *Server {
	return &Server{users: users}
}

func (s *Server) Register(registrar grpc.ServiceRegistrar) {
	userv1.RegisterUserServiceServer(registrar, s)
}

func roleToProto(role auth.Role) userv1.UserRole {
	switch role {
	case auth.RoleCustomer:
		return userv1.UserRole_USER_ROLE_CUSTOMER
	case auth.RoleAgent:
		return userv1.UserRole_USER_ROLE_AGENT
	case auth.RoleAdmin:
		return userv1.UserRole_USER_ROLE_ADMIN
	}
	return userv1.UserRole_USER_ROLE_UNSPECIFIED
}

func roleFromProto(role userv1.UserRole) (auth.Role, error) {
	switch role {
	case userv1.UserRole_USER_ROLE_UNSPECIFIED:
		return "", nil
	case userv1.UserRole_USER_ROLE_CUSTOMER:
		return auth.RoleCustomer, nil
	case userv1.UserRole_USER_ROLE_AGENT:
		return auth.RoleAgent, nil
	case userv1.UserRole_USER_ROLE_ADMIN:
		return auth.RoleAdmin, nil
	}
	return "", apperr.Invalid("unknown role")
}

func userToProto(u domain.User, showEmail, showPhone bool) *userv1.User {
	out := &userv1.User{
		Sub:        u.Sub,
		Name:       u.Name,
		Role:       roleToProto(u.Role),
		TeamId:     u.TeamID,
		IsTeamLead: u.IsTeamLead,
		CreatedAt:  timestamppb.New(u.CreatedAt),
	}
	if showEmail {
		out.Email = u.Email
	}
	if showPhone {
		out.Phone = u.Phone
	}
	return out
}

func usersToProto(users []domain.User) []*userv1.User {
	out := make([]*userv1.User, 0, len(users))
	for _, u := range users {
		out = append(out, userToProto(u, true, false))
	}
	return out
}

func teamToProto(t domain.Team) *userv1.Team {
	return &userv1.Team{Id: t.ID, Name: t.Name, LeadId: t.LeadID, MemberIds: t.MemberIDs}
}

func prefsToProto(u domain.User) *userv1.Preferences {
	out := &userv1.Preferences{Locale: u.Locale, TimeZone: u.TimeZone}
	if out.Locale == "" {
		out.Locale = domain.DefaultLocale
	}
	if out.TimeZone == "" {
		out.TimeZone = domain.DefaultTimeZone
	}
	for _, p := range u.EffectivePrefs() {
		out.Kinds = append(out.Kinds, &userv1.KindPreference{Kind: p.Kind, Push: p.Push, Sms: p.SMS, InApp: p.InApp})
	}
	return out
}

func (s *Server) GetMe(ctx context.Context, _ *userv1.GetMeRequest) (*userv1.User, error) {
	user, err := s.users.Me(ctx)
	if err != nil {
		return nil, err
	}
	return userToProto(user, true, true), nil
}

func (s *Server) GetUser(ctx context.Context, req *userv1.GetUserRequest) (*userv1.User, error) {
	view, err := s.users.Get(ctx, req.GetSub())
	if err != nil {
		return nil, err
	}
	return userToProto(view.User, view.ShowEmail, view.ShowPhone), nil
}

func (s *Server) ListUsers(ctx context.Context, req *userv1.ListUsersRequest) (*userv1.ListUsersResponse, error) {
	role, err := roleFromProto(req.GetRole())
	if err != nil {
		return nil, err
	}
	page, err := s.users.List(ctx, role, req.GetPageSize(), req.GetPageToken())
	if err != nil {
		return nil, err
	}
	return &userv1.ListUsersResponse{Users: usersToProto(page.Users), NextPageToken: page.NextToken}, nil
}

func (s *Server) ListAgents(ctx context.Context, req *userv1.ListAgentsRequest) (*userv1.ListAgentsResponse, error) {
	agents, err := s.users.Agents(ctx, req.GetTeamId())
	if err != nil {
		return nil, err
	}
	return &userv1.ListAgentsResponse{Agents: usersToProto(agents)}, nil
}

func (s *Server) SetRole(ctx context.Context, req *userv1.SetRoleRequest) (*userv1.User, error) {
	role, err := roleFromProto(req.GetRole())
	if err != nil {
		return nil, err
	}
	user, err := s.users.SetRole(ctx, req.GetSub(), role)
	if err != nil {
		return nil, err
	}
	return userToProto(user, true, false), nil
}

func (s *Server) CreateTeam(ctx context.Context, req *userv1.CreateTeamRequest) (*userv1.Team, error) {
	team, err := s.users.CreateTeam(ctx, req.GetName(), req.GetLeadId(), req.GetMemberIds())
	return teamResult(team, err)
}

func teamResult(team domain.Team, err error) (*userv1.Team, error) {
	if err != nil {
		return nil, err
	}
	return teamToProto(team), nil
}

func (s *Server) UpdateTeam(ctx context.Context, req *userv1.UpdateTeamRequest) (*userv1.Team, error) {
	return teamResult(s.users.UpdateTeam(ctx, req.GetTeamId(), req.GetName(), req.GetLeadId()))
}

func (s *Server) ListTeams(ctx context.Context, _ *userv1.ListTeamsRequest) (*userv1.ListTeamsResponse, error) {
	teams, err := s.users.ListTeams(ctx)
	if err != nil {
		return nil, err
	}
	resp := &userv1.ListTeamsResponse{}
	for _, t := range teams {
		resp.Teams = append(resp.Teams, teamToProto(t))
	}
	return resp, nil
}

func (s *Server) GetTeam(ctx context.Context, req *userv1.GetTeamRequest) (*userv1.Team, error) {
	return teamResult(s.users.Team(ctx, req.GetTeamId()))
}

func (s *Server) SetTeamMembers(ctx context.Context, req *userv1.SetTeamMembersRequest) (*userv1.Team, error) {
	return teamResult(s.users.SetTeamMembers(ctx, req.GetTeamId(), req.GetMemberIds()))
}

func (s *Server) GetPreferences(ctx context.Context, req *userv1.GetPreferencesRequest) (*userv1.Preferences, error) {
	user, err := s.users.Preferences(ctx, req.GetSub())
	if err != nil {
		return nil, err
	}
	return prefsToProto(user), nil
}

func (s *Server) SetPreferences(ctx context.Context, req *userv1.SetPreferencesRequest) (*userv1.Preferences, error) {
	in := service.PrefsInput{Locale: req.GetPreferences().GetLocale(), TimeZone: req.GetPreferences().GetTimeZone()}
	for _, k := range req.GetPreferences().GetKinds() {
		in.Kinds = append(in.Kinds, domain.KindPref{Kind: k.GetKind(), Push: k.GetPush(), SMS: k.GetSms(), InApp: true})
	}
	user, err := s.users.SetPreferences(ctx, in)
	if err != nil {
		return nil, err
	}
	return prefsToProto(user), nil
}
