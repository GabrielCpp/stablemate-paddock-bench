package auth

import (
	"context"
	"crypto/subtle"
	"strings"
	"sync"

	"github.com/coreos/go-oidc/v3/oidc"

	"example.com/zeta/internal/apperr"
)

type Options struct {
	Issuer       string
	Audience     string
	JWKSURL      string
	ServiceToken string
}

type Verifier struct {
	opts Options

	mu       sync.Mutex
	verifier *oidc.IDTokenVerifier
}

func NewVerifier(opts Options) *Verifier {
	return &Verifier{opts: opts}
}

func (v *Verifier) Verify(ctx context.Context, rawToken string) (Claims, error) {
	if v.opts.ServiceToken != "" && subtle.ConstantTimeCompare([]byte(rawToken), []byte(v.opts.ServiceToken)) == 1 {
		return Claims{Sub: "svc", Role: RoleSystem}, nil
	}
	verifier, err := v.load(ctx)
	if err != nil {
		return Claims{}, apperr.Unavailable(err, "identity provider unreachable")
	}
	token, err := verifier.Verify(ctx, rawToken)
	if err != nil {
		return Claims{}, apperr.Unauthenticated("invalid token")
	}
	var body struct {
		Email string `json:"email"`
		Name  string `json:"name"`
		Phone string `json:"phone_number"`
		Role  string `json:"role"`
	}
	if err := token.Claims(&body); err != nil {
		return Claims{}, apperr.Unauthenticated("invalid token claims")
	}
	role, ok := ParseRole(body.Role)
	if !ok || role == RoleSystem {
		role = RoleCustomer
	}
	return Claims{Sub: token.Subject, Role: role, Email: body.Email, Name: body.Name, Phone: body.Phone}, nil
}

func (v *Verifier) load(ctx context.Context) (*oidc.IDTokenVerifier, error) {
	v.mu.Lock()
	defer v.mu.Unlock()
	if v.verifier != nil {
		return v.verifier, nil
	}
	cfg := &oidc.Config{
		ClientID:             v.opts.Audience,
		SkipClientIDCheck:    v.opts.Audience == "",
		SupportedSigningAlgs: []string{oidc.RS256},
	}
	if v.opts.JWKSURL != "" {
		keys := oidc.NewRemoteKeySet(context.Background(), v.opts.JWKSURL)
		v.verifier = oidc.NewVerifier(v.opts.Issuer, keys, cfg)
		return v.verifier, nil
	}
	provider, err := oidc.NewProvider(context.Background(), v.opts.Issuer)
	if err != nil {
		return nil, err
	}
	v.verifier = provider.Verifier(cfg)
	return v.verifier, nil
}

func BearerToken(header string) (string, bool) {
	scheme, token, found := strings.Cut(strings.TrimSpace(header), " ")
	if !found || !strings.EqualFold(scheme, "bearer") || token == "" {
		return "", false
	}
	return strings.TrimSpace(token), true
}
