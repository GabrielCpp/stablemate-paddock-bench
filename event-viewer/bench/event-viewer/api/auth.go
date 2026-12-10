package main

import (
	"context"
	"crypto/rsa"
	"encoding/base64"
	"encoding/json"
	"errors"
	"fmt"
	"math/big"
	"net/http"
	"strings"
	"sync"
	"time"

	"github.com/golang-jwt/jwt/v5"
)

// ErrInvalidToken marks a token that fails verification.
var ErrInvalidToken = errors.New("invalid token")

// ErrSignInUnavailable marks a token that cannot be checked because the sign-in service's keys could not be fetched.
var ErrSignInUnavailable = errors.New("sign-in unavailable")

// IssuerURL turns AUTH0_DOMAIN, with or without a scheme, into a base URL.
func IssuerURL(domain string) string {
	if strings.Contains(domain, "://") {
		return strings.TrimRight(domain, "/")
	}
	return "https://" + strings.TrimRight(domain, "/")
}

// JWKSVerifier verifies RS256 tokens against a remote JWKS.
type JWKSVerifier struct {
	url      string
	audience string
	client   *http.Client
	mu       sync.Mutex
	keys     map[string]*rsa.PublicKey
	fetched  time.Time
	ttl      time.Duration
}

// NewJWKSVerifier returns a verifier for one issuer base URL and audience that keeps the fetched keys for ttl.
func NewJWKSVerifier(baseURL, audience string, ttl time.Duration) *JWKSVerifier {
	return &JWKSVerifier{
		url:      baseURL + "/.well-known/jwks.json",
		audience: audience,
		client:   &http.Client{Timeout: 10 * time.Second},
		ttl:      ttl,
	}
}

// Verify checks signature, expiry and audience and returns the user key.
func (v *JWKSVerifier) Verify(ctx context.Context, token string) (string, error) {
	claims := &tokenClaims{}
	_, err := jwt.ParseWithClaims(token, claims, func(t *jwt.Token) (any, error) {
		kid, _ := t.Header["kid"].(string)
		return v.key(ctx, kid)
	}, jwt.WithValidMethods([]string{"RS256"}), jwt.WithAudience(v.audience), jwt.WithExpirationRequired())
	if errors.Is(err, ErrSignInUnavailable) {
		return "", err
	}
	if err != nil {
		return "", fmt.Errorf("%w: %v", ErrInvalidToken, err)
	}
	return UserKey(claims.Email, claims.Subject), nil
}

type numericDate struct{ jwt.NumericDate }

func (d *numericDate) UnmarshalJSON(b []byte) error {
	return d.NumericDate.UnmarshalJSON([]byte(strings.Trim(string(b), `"`)))
}

type tokenClaims struct {
	Issuer    string           `json:"iss"`
	Subject   string           `json:"sub"`
	Audience  jwt.ClaimStrings `json:"aud"`
	Expires   *numericDate     `json:"exp"`
	NotBefore *numericDate     `json:"nbf"`
	IssuedAt  *numericDate     `json:"iat"`
	Email     string           `json:"email"`
}

func date(d *numericDate) (*jwt.NumericDate, error) {
	if d == nil {
		return nil, nil
	}
	return &d.NumericDate, nil
}

func (c *tokenClaims) GetExpirationTime() (*jwt.NumericDate, error) { return date(c.Expires) }
func (c *tokenClaims) GetNotBefore() (*jwt.NumericDate, error)      { return date(c.NotBefore) }
func (c *tokenClaims) GetIssuedAt() (*jwt.NumericDate, error)       { return date(c.IssuedAt) }
func (c *tokenClaims) GetIssuer() (string, error)                   { return c.Issuer, nil }
func (c *tokenClaims) GetSubject() (string, error)                  { return c.Subject, nil }
func (c *tokenClaims) GetAudience() (jwt.ClaimStrings, error)       { return c.Audience, nil }

// UserKey is the email claim, else the subject with a machine suffix mapped to the client id.
func UserKey(email, sub string) string {
	if email != "" {
		return email
	}
	return strings.TrimSuffix(sub, "@clients")
}

func (v *JWKSVerifier) key(ctx context.Context, kid string) (*rsa.PublicKey, error) {
	v.mu.Lock()
	defer v.mu.Unlock()
	fresh := v.keys != nil && time.Since(v.fetched) < v.ttl
	if k, ok := v.keys[kid]; ok && fresh {
		return k, nil
	}
	if fresh && time.Since(v.fetched) < 10*time.Second {
		return nil, fmt.Errorf("unknown key id %q", kid)
	}
	if err := v.refresh(ctx); err != nil {
		return nil, fmt.Errorf("%w: %v", ErrSignInUnavailable, err)
	}
	k, ok := v.keys[kid]
	if !ok {
		return nil, fmt.Errorf("unknown key id %q", kid)
	}
	return k, nil
}

func (v *JWKSVerifier) refresh(ctx context.Context) error {
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, v.url, nil)
	if err != nil {
		return err
	}
	resp, err := v.client.Do(req)
	if err != nil {
		return err
	}
	defer resp.Body.Close()
	if resp.StatusCode != http.StatusOK {
		return fmt.Errorf("jwks: status %d", resp.StatusCode)
	}
	var doc struct {
		Keys []struct {
			Kid string `json:"kid"`
			Kty string `json:"kty"`
			N   string `json:"n"`
			E   string `json:"e"`
		} `json:"keys"`
	}
	if err := json.NewDecoder(resp.Body).Decode(&doc); err != nil {
		return err
	}
	keys := map[string]*rsa.PublicKey{}
	for _, k := range doc.Keys {
		if k.Kty != "RSA" {
			continue
		}
		n, err := base64.RawURLEncoding.DecodeString(k.N)
		if err != nil {
			continue
		}
		e, err := base64.RawURLEncoding.DecodeString(k.E)
		if err != nil {
			continue
		}
		keys[k.Kid] = &rsa.PublicKey{N: new(big.Int).SetBytes(n), E: int(new(big.Int).SetBytes(e).Int64())}
	}
	v.keys = keys
	v.fetched = time.Now()
	return nil
}
