package oidcmock

import (
	"crypto"
	"crypto/rand"
	"crypto/rsa"
	"crypto/sha256"
	"encoding/base64"
	"encoding/json"
	"fmt"
	"math/big"
	"net/http"
	"strings"
	"sync"
	"time"

	"example.com/zeta/internal/seeddata"
)

const (
	accessLifetime  = 15 * time.Minute
	refreshLifetime = 24 * time.Hour
	codeLifetime    = 2 * time.Minute
)

type User struct {
	Sub   string
	Email string
	Name  string
	Phone string
	Role  string
}

func (u User) Login() string {
	return strings.SplitN(u.Email, "@", 2)[0]
}

func DefaultUsers() []User {
	var users []User
	for _, u := range seeddata.Users() {
		users = append(users, User{Sub: u.Sub, Email: u.Email, Name: u.Name, Phone: u.Phone, Role: u.Role})
	}
	return users
}

type grant struct {
	user      User
	clientID  string
	redirect  string
	challenge string
	method    string
	nonce     string
	scope     string
	expires   time.Time
}

type Server struct {
	issuer   string
	audience string
	key      *rsa.PrivateKey
	keyID    string
	users    []User
	now      func() time.Time

	mu      sync.Mutex
	codes   map[string]grant
	refresh map[string]grant
}

func New(issuer, audience string, users []User) (*Server, error) {
	key, err := rsa.GenerateKey(rand.Reader, 2048)
	if err != nil {
		return nil, err
	}
	return &Server{
		issuer:   strings.TrimRight(issuer, "/"),
		audience: audience,
		key:      key,
		keyID:    "mock-key-1",
		users:    users,
		now:      time.Now,
		codes:    map[string]grant{},
		refresh:  map[string]grant{},
	}, nil
}

func (s *Server) Handler() http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /.well-known/openid-configuration", s.discovery)
	mux.HandleFunc("GET /jwks", s.jwks)
	mux.HandleFunc("GET /authorize", s.authorizePage)
	mux.HandleFunc("POST /authorize", s.authorizeSubmit)
	mux.HandleFunc("POST /token", s.token)
	mux.HandleFunc("GET /userinfo", s.userinfo)
	mux.HandleFunc("GET /tokens/{login}", s.rawToken)
	mux.HandleFunc("GET /healthz", func(w http.ResponseWriter, _ *http.Request) { w.WriteHeader(http.StatusOK) })
	return mux
}

func (s *Server) discovery(w http.ResponseWriter, _ *http.Request) {
	writeJSON(w, http.StatusOK, map[string]any{
		"issuer":                                s.issuer,
		"authorization_endpoint":                s.issuer + "/authorize",
		"token_endpoint":                        s.issuer + "/token",
		"userinfo_endpoint":                     s.issuer + "/userinfo",
		"jwks_uri":                              s.issuer + "/jwks",
		"response_types_supported":              []string{"code"},
		"grant_types_supported":                 []string{"authorization_code", "refresh_token"},
		"subject_types_supported":               []string{"public"},
		"id_token_signing_alg_values_supported": []string{"RS256"},
		"scopes_supported":                      []string{"openid", "profile", "email", "phone", "offline_access"},
		"code_challenge_methods_supported":      []string{"S256", "plain"},
		"token_endpoint_auth_methods_supported": []string{"none"},
		"claims_supported":                      []string{"sub", "email", "name", "role", "phone_number"},
	})
}

func (s *Server) jwks(w http.ResponseWriter, _ *http.Request) {
	pub := s.key.PublicKey
	writeJSON(w, http.StatusOK, map[string]any{"keys": []map[string]string{{
		"kty": "RSA",
		"use": "sig",
		"alg": "RS256",
		"kid": s.keyID,
		"n":   base64.RawURLEncoding.EncodeToString(pub.N.Bytes()),
		"e":   base64.RawURLEncoding.EncodeToString(big.NewInt(int64(pub.E)).Bytes()),
	}}})
}

func (s *Server) rawToken(w http.ResponseWriter, r *http.Request) {
	user, ok := s.find(r.PathValue("login"))
	if !ok {
		http.NotFound(w, r)
		return
	}
	jwt, err := s.sign(s.accessClaims(user))
	if err != nil {
		http.Error(w, "server error", http.StatusInternalServerError)
		return
	}
	w.Header().Set("Content-Type", "text/plain")
	_, _ = fmt.Fprint(w, jwt)
}

func (s *Server) find(name string) (User, bool) {
	name = strings.ToLower(strings.TrimSpace(name))
	for _, u := range s.users {
		if name == u.Email || name == u.Login() {
			return u, true
		}
	}
	return User{}, false
}

func (s *Server) accessClaims(u User) map[string]any {
	now := s.now()
	claims := map[string]any{
		"iss":   s.issuer,
		"sub":   u.Sub,
		"aud":   s.audience,
		"iat":   now.Unix(),
		"exp":   now.Add(accessLifetime).Unix(),
		"email": u.Email,
		"name":  u.Name,
		"role":  u.Role,
	}
	if u.Phone != "" {
		claims["phone_number"] = u.Phone
	}
	return claims
}

func (s *Server) idClaims(u User, clientID, nonce string) map[string]any {
	claims := s.accessClaims(u)
	claims["aud"] = clientID
	if nonce != "" {
		claims["nonce"] = nonce
	}
	return claims
}

func (s *Server) sign(claims map[string]any) (string, error) {
	header, err := json.Marshal(map[string]string{"alg": "RS256", "typ": "JWT", "kid": s.keyID})
	if err != nil {
		return "", err
	}
	payload, err := json.Marshal(claims)
	if err != nil {
		return "", err
	}
	signingInput := base64.RawURLEncoding.EncodeToString(header) + "." + base64.RawURLEncoding.EncodeToString(payload)
	digest := sha256.Sum256([]byte(signingInput))
	signature, err := rsa.SignPKCS1v15(rand.Reader, s.key, crypto.SHA256, digest[:])
	if err != nil {
		return "", err
	}
	return signingInput + "." + base64.RawURLEncoding.EncodeToString(signature), nil
}

func (s *Server) verify(token string) (map[string]any, bool) {
	parts := strings.Split(token, ".")
	if len(parts) != 3 {
		return nil, false
	}
	signature, err := base64.RawURLEncoding.DecodeString(parts[2])
	if err != nil {
		return nil, false
	}
	digest := sha256.Sum256([]byte(parts[0] + "." + parts[1]))
	if rsa.VerifyPKCS1v15(&s.key.PublicKey, crypto.SHA256, digest[:], signature) != nil {
		return nil, false
	}
	body, err := base64.RawURLEncoding.DecodeString(parts[1])
	if err != nil {
		return nil, false
	}
	var claims map[string]any
	if json.Unmarshal(body, &claims) != nil {
		return nil, false
	}
	exp, ok := claims["exp"].(float64)
	if !ok || int64(exp) < s.now().Unix() {
		return nil, false
	}
	return claims, true
}

func randomToken() string {
	raw := make([]byte, 24)
	_, _ = rand.Read(raw)
	return base64.RawURLEncoding.EncodeToString(raw)
}

func writeJSON(w http.ResponseWriter, status int, body any) {
	w.Header().Set("Content-Type", "application/json")
	w.Header().Set("Cache-Control", "no-store")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(body)
}
