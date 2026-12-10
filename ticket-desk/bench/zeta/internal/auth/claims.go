package auth

import (
	"context"
	"strings"
)

type Role string

const (
	RoleCustomer Role = "customer"
	RoleAgent    Role = "agent"
	RoleAdmin    Role = "admin"
	RoleSystem   Role = "system"
)

type Claims struct {
	Sub   string
	Role  Role
	Email string
	Name  string
	Phone string
}

func ParseRole(raw string) (Role, bool) {
	switch Role(raw) {
	case RoleCustomer, RoleAgent, RoleAdmin, RoleSystem:
		return Role(raw), true
	}
	return "", false
}

func (c Claims) IsStaff() bool {
	return c.Role == RoleAgent || c.Role == RoleAdmin || c.Role == RoleSystem
}

type Token struct {
	Raw     string
	Service string
}

type (
	claimsKey    struct{}
	tokenKey     struct{}
	requestIDKey struct{}
)

func WithClaims(ctx context.Context, c Claims) context.Context {
	return context.WithValue(ctx, claimsKey{}, c)
}

func FromContext(ctx context.Context) (Claims, bool) {
	c, ok := ctx.Value(claimsKey{}).(Claims)
	return c, ok
}

func WithToken(ctx context.Context, t Token) context.Context {
	return context.WithValue(ctx, tokenKey{}, t)
}

func TokenFrom(ctx context.Context) (Token, bool) {
	t, ok := ctx.Value(tokenKey{}).(Token)
	return t, ok && t.Raw != ""
}

func AsService(ctx context.Context, token, name string) context.Context {
	return WithToken(ctx, Token{Raw: token, Service: name})
}

func WithRequestID(ctx context.Context, id string) context.Context {
	return context.WithValue(ctx, requestIDKey{}, id)
}

func RequestID(ctx context.Context) string {
	id, _ := ctx.Value(requestIDKey{}).(string)
	return id
}

func ActorOf(ctx context.Context) string {
	if c, ok := FromContext(ctx); ok {
		return c.Sub
	}
	return "system"
}

func ServiceActor(name string) string {
	return "svc:" + strings.TrimPrefix(name, "svc:")
}
