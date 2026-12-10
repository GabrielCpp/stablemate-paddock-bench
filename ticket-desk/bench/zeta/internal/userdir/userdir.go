package userdir

import (
	"context"
	"sync"
	"time"

	userv1 "example.com/zeta/gen/go/user/v1"
	"example.com/zeta/internal/apperr"
	"example.com/zeta/internal/auth"
)

type Caller struct {
	Sub    string
	Role   auth.Role
	TeamID string
	Lead   bool
	Name   string
	Email  string
}

func (c Caller) IsStaff() bool {
	return c.Role == auth.RoleAgent || c.Role == auth.RoleAdmin || c.Role == auth.RoleSystem
}

func (c Caller) IsAdmin() bool {
	return c.Role == auth.RoleAdmin || c.Role == auth.RoleSystem
}

func (c Caller) IsSystem() bool {
	return c.Role == auth.RoleSystem
}

func RoleFromProto(role userv1.UserRole) auth.Role {
	switch role {
	case userv1.UserRole_USER_ROLE_AGENT:
		return auth.RoleAgent
	case userv1.UserRole_USER_ROLE_ADMIN:
		return auth.RoleAdmin
	}
	return auth.RoleCustomer
}

type entry struct {
	caller  Caller
	fetched time.Time
}

type Directory struct {
	client userv1.UserServiceClient
	ttl    time.Duration

	mu    sync.Mutex
	cache map[string]entry
}

func New(client userv1.UserServiceClient, ttl time.Duration) *Directory {
	return &Directory{client: client, ttl: ttl, cache: map[string]entry{}}
}

func (d *Directory) Caller(ctx context.Context) (Caller, error) {
	claims, err := auth.Require(ctx)
	if err != nil {
		return Caller{}, err
	}
	if claims.Role == auth.RoleSystem {
		return Caller{Sub: claims.Sub, Role: auth.RoleSystem}, nil
	}
	d.mu.Lock()
	cached, ok := d.cache[claims.Sub]
	d.mu.Unlock()
	if ok && time.Since(cached.fetched) < d.ttl {
		return cached.caller, nil
	}
	me, err := d.client.GetMe(ctx, &userv1.GetMeRequest{})
	if err != nil {
		return Caller{}, apperr.Unavailable(err, "user service unavailable")
	}
	caller := Caller{
		Sub:    me.GetSub(),
		Role:   RoleFromProto(me.GetRole()),
		TeamID: me.GetTeamId(),
		Lead:   me.GetIsTeamLead(),
		Name:   me.GetName(),
		Email:  me.GetEmail(),
	}
	d.mu.Lock()
	d.cache[claims.Sub] = entry{caller: caller, fetched: time.Now()}
	d.mu.Unlock()
	return caller, nil
}

type Person struct {
	Sub    string
	Name   string
	Email  string
	Phone  string
	Role   auth.Role
	TeamID string
	Lead   bool
}

func (p Person) Staff() bool {
	return p.Role == auth.RoleAgent || p.Role == auth.RoleAdmin
}

func (d *Directory) User(ctx context.Context, sub string) (Person, error) {
	user, err := d.client.GetUser(ctx, &userv1.GetUserRequest{Sub: sub})
	if err != nil {
		return Person{}, err
	}
	return Person{
		Sub:    user.GetSub(),
		Name:   user.GetName(),
		Email:  user.GetEmail(),
		Phone:  user.GetPhone(),
		Role:   RoleFromProto(user.GetRole()),
		TeamID: user.GetTeamId(),
		Lead:   user.GetIsTeamLead(),
	}, nil
}

func (d *Directory) Name(ctx context.Context, sub string) string {
	if sub == "" {
		return ""
	}
	person, err := d.User(ctx, sub)
	if err != nil || person.Name == "" {
		return sub
	}
	return person.Name
}
