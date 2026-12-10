package store

import (
	"context"
	"strings"

	"github.com/aws/aws-sdk-go-v2/service/dynamodb"

	"example.com/zeta/internal/apperr"
	dynamo "example.com/zeta/internal/store"
	"example.com/zeta/user/domain"
)

const (
	IndexRole  = "role"
	IndexEmail = "email"
)

func UserSpec(name string) dynamo.Spec {
	return dynamo.Spec{
		Name:   name,
		Stream: true,
		Indexes: []dynamo.Index{
			{Name: IndexRole, Range: true},
			{Name: IndexEmail},
		},
	}
}

func TeamSpec(name string) dynamo.Spec {
	return dynamo.Spec{Name: name}
}

type Store struct {
	users dynamo.Table
	teams dynamo.Table
}

func New(db *dynamodb.Client, usersTable, teamsTable string) *Store {
	return &Store{users: dynamo.NewTable(db, usersTable), teams: dynamo.NewTable(db, teamsTable)}
}

func (s *Store) User(ctx context.Context, sub string) (domain.User, bool, error) {
	var user domain.User
	found, err := s.users.Get(ctx, domain.UserPrefix+sub, domain.MetaSK, &user)
	return user, found, err
}

func (s *Store) CreateUser(ctx context.Context, user domain.User) error {
	user.Reindex()
	return s.users.PutNew(ctx, user)
}

func (s *Store) SaveUser(ctx context.Context, user domain.User) error {
	user.Reindex()
	return s.users.Put(ctx, user)
}

func (s *Store) ByEmail(ctx context.Context, email string) ([]domain.User, error) {
	var out []domain.User
	err := s.users.Query(ctx, dynamo.Query{Index: IndexEmail, PK: "EMAIL#" + strings.ToLower(email)}, &out)
	return out, err
}

func (s *Store) ByRole(ctx context.Context, role string) ([]domain.User, error) {
	var out []domain.User
	err := s.users.Query(ctx, dynamo.Query{Index: IndexRole, PK: "ROLE#" + role}, &out)
	return out, err
}

func (s *Store) AllUsers(ctx context.Context) ([]domain.User, error) {
	var out []domain.User
	err := s.users.ScanMeta(ctx, &out)
	return out, err
}

func (s *Store) Team(ctx context.Context, id string) (domain.Team, error) {
	var team domain.Team
	found, err := s.teams.Get(ctx, domain.TeamPrefix+id, domain.MetaSK, &team)
	if err != nil {
		return domain.Team{}, err
	}
	if !found {
		return domain.Team{}, apperr.NotFound("team %s not found", id)
	}
	return team, nil
}

func (s *Store) CreateTeam(ctx context.Context, team domain.Team) error {
	return s.teams.PutNew(ctx, team)
}

func (s *Store) SaveTeam(ctx context.Context, team domain.Team) error {
	return s.teams.Put(ctx, team)
}

func (s *Store) Teams(ctx context.Context) ([]domain.Team, error) {
	var out []domain.Team
	err := s.teams.ScanMeta(ctx, &out)
	return out, err
}
