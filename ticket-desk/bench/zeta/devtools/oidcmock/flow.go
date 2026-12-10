package oidcmock

import (
	"crypto/sha256"
	"crypto/subtle"
	"encoding/base64"
	"html/template"
	"net/http"
	"net/url"
	"strings"
	"time"
)

var page = template.Must(template.New("authorize").Parse(`<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Sign in</title></head>
<body>
<h1>Sign in</h1>
<p>Pick an account.</p>
<ul>
{{range .Users}}<li>
<form method="post" action="/authorize">
{{range $name, $value := $.Fields}}<input type="hidden" name="{{$name}}" value="{{$value}}">{{end}}
<input type="hidden" name="login" value="{{.Login}}">
<button type="submit">{{.Name}} ({{.Email}}, {{.Role}})</button>
</form>
</li>{{end}}
</ul>
</body>
</html>
`))

var flowFields = []string{"client_id", "redirect_uri", "state", "code_challenge", "code_challenge_method", "nonce", "scope", "response_type"}

func (s *Server) authorizePage(w http.ResponseWriter, r *http.Request) {
	q := r.URL.Query()
	if q.Get("redirect_uri") == "" || q.Get("client_id") == "" {
		http.Error(w, "client_id and redirect_uri are required", http.StatusBadRequest)
		return
	}
	if rt := q.Get("response_type"); rt != "" && rt != "code" {
		http.Error(w, "only the code flow is supported", http.StatusBadRequest)
		return
	}
	fields := map[string]string{}
	for _, name := range flowFields {
		fields[name] = q.Get(name)
	}
	w.Header().Set("Content-Type", "text/html; charset=utf-8")
	_ = page.Execute(w, map[string]any{"Users": s.users, "Fields": fields})
}

func (s *Server) authorizeSubmit(w http.ResponseWriter, r *http.Request) {
	if err := r.ParseForm(); err != nil {
		http.Error(w, "bad request", http.StatusBadRequest)
		return
	}
	user, ok := s.find(r.PostForm.Get("login"))
	if !ok {
		http.Error(w, "unknown account", http.StatusBadRequest)
		return
	}
	redirect, err := url.Parse(r.PostForm.Get("redirect_uri"))
	if err != nil || redirect.Scheme == "" {
		http.Error(w, "invalid redirect_uri", http.StatusBadRequest)
		return
	}
	code := randomToken()
	s.mu.Lock()
	s.codes[code] = grant{
		user:      user,
		clientID:  r.PostForm.Get("client_id"),
		redirect:  r.PostForm.Get("redirect_uri"),
		challenge: r.PostForm.Get("code_challenge"),
		method:    r.PostForm.Get("code_challenge_method"),
		nonce:     r.PostForm.Get("nonce"),
		scope:     r.PostForm.Get("scope"),
		expires:   s.now().Add(codeLifetime),
	}
	s.mu.Unlock()
	query := redirect.Query()
	query.Set("code", code)
	if state := r.PostForm.Get("state"); state != "" {
		query.Set("state", state)
	}
	redirect.RawQuery = query.Encode()
	http.Redirect(w, r, redirect.String(), http.StatusFound)
}

func oauthError(w http.ResponseWriter, status int, code string) {
	writeJSON(w, status, map[string]string{"error": code})
}

func pkceMatches(g grant, verifier string) bool {
	if g.challenge == "" {
		return true
	}
	if verifier == "" {
		return false
	}
	if g.method == "plain" {
		return subtle.ConstantTimeCompare([]byte(verifier), []byte(g.challenge)) == 1
	}
	digest := sha256.Sum256([]byte(verifier))
	return subtle.ConstantTimeCompare([]byte(base64.RawURLEncoding.EncodeToString(digest[:])), []byte(g.challenge)) == 1
}

func (s *Server) token(w http.ResponseWriter, r *http.Request) {
	if err := r.ParseForm(); err != nil {
		oauthError(w, http.StatusBadRequest, "invalid_request")
		return
	}
	switch r.PostForm.Get("grant_type") {
	case "authorization_code":
		s.exchangeCode(w, r)
	case "refresh_token":
		s.exchangeRefresh(w, r)
	default:
		oauthError(w, http.StatusBadRequest, "unsupported_grant_type")
	}
}

func (s *Server) exchangeCode(w http.ResponseWriter, r *http.Request) {
	code := r.PostForm.Get("code")
	s.mu.Lock()
	g, ok := s.codes[code]
	delete(s.codes, code)
	s.mu.Unlock()
	switch {
	case !ok || s.now().After(g.expires):
		oauthError(w, http.StatusBadRequest, "invalid_grant")
	case g.redirect != r.PostForm.Get("redirect_uri"):
		oauthError(w, http.StatusBadRequest, "invalid_grant")
	case g.clientID != "" && r.PostForm.Get("client_id") != "" && g.clientID != r.PostForm.Get("client_id"):
		oauthError(w, http.StatusBadRequest, "invalid_grant")
	case !pkceMatches(g, r.PostForm.Get("code_verifier")):
		oauthError(w, http.StatusBadRequest, "invalid_grant")
	default:
		s.issue(w, g)
	}
}

func (s *Server) exchangeRefresh(w http.ResponseWriter, r *http.Request) {
	presented := r.PostForm.Get("refresh_token")
	s.mu.Lock()
	g, ok := s.refresh[presented]
	delete(s.refresh, presented)
	s.mu.Unlock()
	if !ok || s.now().After(g.expires) {
		oauthError(w, http.StatusBadRequest, "invalid_grant")
		return
	}
	s.issue(w, g)
}

func (s *Server) issue(w http.ResponseWriter, g grant) {
	access, err := s.sign(s.accessClaims(g.user))
	if err != nil {
		oauthError(w, http.StatusInternalServerError, "server_error")
		return
	}
	idToken, err := s.sign(s.idClaims(g.user, g.clientID, g.nonce))
	if err != nil {
		oauthError(w, http.StatusInternalServerError, "server_error")
		return
	}
	next := g
	next.expires = s.now().Add(refreshLifetime)
	refresh := randomToken()
	s.mu.Lock()
	s.refresh[refresh] = next
	s.mu.Unlock()
	writeJSON(w, http.StatusOK, map[string]any{
		"access_token":  access,
		"id_token":      idToken,
		"refresh_token": refresh,
		"token_type":    "Bearer",
		"expires_in":    int(accessLifetime / time.Second),
		"scope":         g.scope,
	})
}

func (s *Server) userinfo(w http.ResponseWriter, r *http.Request) {
	header := r.Header.Get("Authorization")
	token, found := strings.CutPrefix(header, "Bearer ")
	if !found {
		w.Header().Set("WWW-Authenticate", "Bearer")
		oauthError(w, http.StatusUnauthorized, "invalid_token")
		return
	}
	claims, ok := s.verify(token)
	if !ok {
		w.Header().Set("WWW-Authenticate", `Bearer error="invalid_token"`)
		oauthError(w, http.StatusUnauthorized, "invalid_token")
		return
	}
	out := map[string]any{}
	for _, name := range []string{"sub", "email", "name", "role", "phone_number"} {
		if v, present := claims[name]; present {
			out[name] = v
		}
	}
	writeJSON(w, http.StatusOK, out)
}
