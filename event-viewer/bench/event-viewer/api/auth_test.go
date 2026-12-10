package main

import (
	"context"
	"crypto/rand"
	"crypto/rsa"
	"encoding/base64"
	"encoding/json"
	"errors"
	"math/big"
	"net/http"
	"net/http/httptest"
	"testing"
	"time"

	"github.com/golang-jwt/jwt/v5"
)

func jwksServer(t *testing.T, key *rsa.PublicKey) *httptest.Server {
	t.Helper()
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path != "/.well-known/jwks.json" {
			http.NotFound(w, r)
			return
		}
		_ = json.NewEncoder(w).Encode(map[string]any{"keys": []map[string]string{{
			"kty": "RSA", "kid": "k1", "alg": "RS256",
			"n": base64.RawURLEncoding.EncodeToString(key.N.Bytes()),
			"e": base64.RawURLEncoding.EncodeToString(big.NewInt(int64(key.E)).Bytes()),
		}}})
	}))
	t.Cleanup(srv.Close)
	return srv
}

func sign(t *testing.T, key *rsa.PrivateKey, claims jwt.MapClaims) string {
	t.Helper()
	tok := jwt.NewWithClaims(jwt.SigningMethodRS256, claims)
	tok.Header["kid"] = "k1"
	s, err := tok.SignedString(key)
	if err != nil {
		t.Fatal(err)
	}
	return s
}

func TestJWKSVerifier(t *testing.T) {
	key, _ := rsa.GenerateKey(rand.Reader, 2048)
	other, _ := rsa.GenerateKey(rand.Reader, 2048)
	srv := jwksServer(t, &key.PublicKey)
	v := NewJWKSVerifier(srv.URL, "event-viewer-api", time.Minute)
	exp := time.Now().Add(time.Hour).Unix()
	cases := []struct {
		name   string
		token  string
		want   string
		failed bool
	}{
		{"email", sign(t, key, jwt.MapClaims{"aud": "event-viewer-api", "exp": exp, "sub": "auth0|1", "email": "a@b.test"}), "a@b.test", false},
		{"client credentials", sign(t, key, jwt.MapClaims{"aud": "event-viewer-api", "exp": exp, "sub": "event-viewer-scripts@clients"}), "event-viewer-scripts", false},
		{"audience list", sign(t, key, jwt.MapClaims{"aud": []string{"x", "event-viewer-api"}, "exp": exp, "sub": "s"}), "s", false},
		{"string dates", sign(t, key, jwt.MapClaims{"aud": "event-viewer-api", "exp": "9999999999", "iat": "1", "sub": "s"}), "s", false},
		{"wrong audience", sign(t, key, jwt.MapClaims{"aud": "other", "exp": exp, "sub": "s"}), "", true},
		{"expired", sign(t, key, jwt.MapClaims{"aud": "event-viewer-api", "exp": time.Now().Add(-time.Hour).Unix(), "sub": "s"}), "", true},
		{"no expiry", sign(t, key, jwt.MapClaims{"aud": "event-viewer-api", "sub": "s"}), "", true},
		{"other signer", sign(t, other, jwt.MapClaims{"aud": "event-viewer-api", "exp": exp, "sub": "s"}), "", true},
		{"garbage", "a.b.c", "", true},
	}
	for _, c := range cases {
		t.Run(c.name, func(t *testing.T) {
			got, err := v.Verify(context.Background(), c.token)
			if c.failed {
				if !errors.Is(err, ErrInvalidToken) {
					t.Fatalf("err = %v, want invalid token", err)
				}
				return
			}
			if err != nil || got != c.want {
				t.Fatalf("got %q, %v; want %q", got, err, c.want)
			}
		})
	}
}

func TestHS256TokenIsRefused(t *testing.T) {
	key, _ := rsa.GenerateKey(rand.Reader, 2048)
	v := NewJWKSVerifier(jwksServer(t, &key.PublicKey).URL, "event-viewer-api", time.Minute)
	tok := jwt.NewWithClaims(jwt.SigningMethodHS256, jwt.MapClaims{"aud": "event-viewer-api", "exp": time.Now().Add(time.Hour).Unix()})
	tok.Header["kid"] = "k1"
	s, _ := tok.SignedString([]byte("secret"))
	if _, err := v.Verify(context.Background(), s); !errors.Is(err, ErrInvalidToken) {
		t.Fatalf("err = %v", err)
	}
}

func TestJWKSFetchFailureIsSignInUnavailable(t *testing.T) {
	key, _ := rsa.GenerateKey(rand.Reader, 2048)
	down := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		http.Error(w, "down", http.StatusServiceUnavailable)
	}))
	t.Cleanup(down.Close)
	v := NewJWKSVerifier(down.URL, "event-viewer-api", time.Minute)
	tok := sign(t, key, jwt.MapClaims{"aud": "event-viewer-api", "exp": time.Now().Add(time.Hour).Unix(), "sub": "auth0|1"})
	if _, err := v.Verify(context.Background(), tok); !errors.Is(err, ErrSignInUnavailable) || errors.Is(err, ErrInvalidToken) {
		t.Fatalf("err = %v", err)
	}
}

func TestKeysAreFetchedAgainOnceTheirTTLPasses(t *testing.T) {
	key, _ := rsa.GenerateKey(rand.Reader, 2048)
	fetches := 0
	inner := jwksServer(t, &key.PublicKey)
	counting := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		fetches++
		http.Redirect(w, r, inner.URL+r.URL.Path, http.StatusTemporaryRedirect)
	}))
	t.Cleanup(counting.Close)
	tok := sign(t, key, jwt.MapClaims{"aud": "event-viewer-api", "exp": time.Now().Add(time.Hour).Unix(), "sub": "auth0|1"})
	for _, c := range []struct {
		ttl  time.Duration
		want int
	}{{time.Hour, 1}, {0, 3}} {
		fetches = 0
		v := NewJWKSVerifier(counting.URL, "event-viewer-api", c.ttl)
		for range 3 {
			if _, err := v.Verify(context.Background(), tok); err != nil {
				t.Fatal(err)
			}
		}
		if fetches != c.want {
			t.Fatalf("ttl %v: fetches = %d, want %d", c.ttl, fetches, c.want)
		}
	}
}
