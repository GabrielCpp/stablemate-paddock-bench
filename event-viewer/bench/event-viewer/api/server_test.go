package main

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"net/http"
	"net/http/httptest"
	"testing"
)

type fakeStore struct {
	events []Event
	err    error
	limit  int
}

func (f *fakeStore) Latest(_ context.Context, limit int) ([]Event, error) {
	f.limit = limit
	if f.err != nil {
		return nil, f.err
	}
	if len(f.events) > limit {
		return f.events[:limit], nil
	}
	return f.events, nil
}

type fakeFlags struct {
	value map[string]bool
	err   error
	asked string
}

func (f *fakeFlags) ShowDetail(key string) (bool, error) {
	f.asked = key
	return f.value[key], f.err
}

type fakeVerifier struct{ users map[string]string }

func (f fakeVerifier) Verify(_ context.Context, token string) (string, error) {
	if token == "down" {
		return "", fmt.Errorf("%w: jwks: status 503", ErrSignInUnavailable)
	}
	if u, ok := f.users[token]; ok {
		return u, nil
	}
	return "", ErrInvalidToken
}

func newEvents(n int) []Event {
	out := make([]Event, n)
	for i := range out {
		out[i] = Event{
			ID:       fmt.Sprintf("id-%03d", n-i),
			Type:     "t",
			Source:   "s",
			StoredAt: fmt.Sprintf("2026-01-01T00:00:%02dZ", n-i),
			Detail:   json.RawMessage(`{"k":"v"}`),
		}
	}
	return out
}

func call(t *testing.T, srv *Server, auth string) (*httptest.ResponseRecorder, map[string]json.RawMessage) {
	t.Helper()
	req := httptest.NewRequest(http.MethodGet, "/api/events", nil)
	if auth != "" {
		req.Header.Set("Authorization", auth)
	}
	rec := httptest.NewRecorder()
	srv.Routes().ServeHTTP(rec, req)
	var body map[string]json.RawMessage
	_ = json.Unmarshal(rec.Body.Bytes(), &body)
	return rec, body
}

func newServer(store *fakeStore, flags *fakeFlags) *Server {
	return NewServer(store, flags, fakeVerifier{users: map[string]string{"good": "ann@example.test"}})
}

func TestUnauthorized(t *testing.T) {
	for name, auth := range map[string]string{
		"no header":    "",
		"wrong scheme": "Basic good",
		"bad token":    "Bearer nope",
		"empty bearer": "Bearer ",
	} {
		t.Run(name, func(t *testing.T) {
			rec, _ := call(t, newServer(&fakeStore{events: newEvents(2)}, &fakeFlags{}), auth)
			if rec.Code != http.StatusUnauthorized {
				t.Fatalf("status %d, want 401", rec.Code)
			}
		})
	}
}

func TestSignInUnavailable(t *testing.T) {
	store := &fakeStore{events: newEvents(2)}
	rec, _ := call(t, newServer(store, &fakeFlags{}), "Bearer down")
	if rec.Code != http.StatusServiceUnavailable || rec.Body.String() != "sign-in unavailable\n" || store.limit != 0 {
		t.Fatalf("status %d body %q limit %d", rec.Code, rec.Body.String(), store.limit)
	}
}

func TestHealthzNeedsNoToken(t *testing.T) {
	rec := httptest.NewRecorder()
	newServer(&fakeStore{}, &fakeFlags{}).Routes().ServeHTTP(rec, httptest.NewRequest(http.MethodGet, "/healthz", nil))
	if rec.Code != http.StatusOK {
		t.Fatalf("status %d", rec.Code)
	}
}

func TestDetailOn(t *testing.T) {
	flags := &fakeFlags{value: map[string]bool{"ann@example.test": true}}
	rec, body := call(t, newServer(&fakeStore{events: newEvents(2)}, flags), "Bearer good")
	if rec.Code != http.StatusOK {
		t.Fatalf("status %d", rec.Code)
	}
	if flags.asked != "ann@example.test" {
		t.Fatalf("flag asked for %q", flags.asked)
	}
	var events []Event
	_ = json.Unmarshal(body["events"], &events)
	for _, e := range events {
		if string(e.Detail) != `{"k":"v"}` {
			t.Fatalf("detail %q, want present", e.Detail)
		}
	}
	if _, ok := body["detailUnavailable"]; ok {
		t.Fatal("detailUnavailable must be absent")
	}
}

func TestDetailOff(t *testing.T) {
	rec, body := call(t, newServer(&fakeStore{events: newEvents(2)}, &fakeFlags{}), "Bearer good")
	if rec.Code != http.StatusOK {
		t.Fatalf("status %d", rec.Code)
	}
	var raw struct{ Events []map[string]any }
	_ = json.Unmarshal(rec.Body.Bytes(), &raw)
	if len(raw.Events) != 2 {
		t.Fatalf("%d events", len(raw.Events))
	}
	for _, e := range raw.Events {
		if _, ok := e["detail"]; ok {
			t.Fatal("detail must be absent")
		}
	}
	if _, ok := body["detailUnavailable"]; ok {
		t.Fatal("detailUnavailable must be absent")
	}
}

func TestDetailUnavailable(t *testing.T) {
	flags := &fakeFlags{value: map[string]bool{"ann@example.test": true}, err: errors.New("not initialized")}
	rec, body := call(t, newServer(&fakeStore{events: newEvents(2)}, flags), "Bearer good")
	if rec.Code != http.StatusOK {
		t.Fatalf("status %d", rec.Code)
	}
	if string(body["detailUnavailable"]) != "true" {
		t.Fatalf("detailUnavailable %q", body["detailUnavailable"])
	}
	var raw struct{ Events []map[string]any }
	_ = json.Unmarshal(rec.Body.Bytes(), &raw)
	for _, e := range raw.Events {
		if _, ok := e["detail"]; ok {
			t.Fatal("detail must be omitted when the flag service is unreachable")
		}
	}
}

func TestOrderAndLimit(t *testing.T) {
	store := &fakeStore{events: newEvents(60)}
	_, body := call(t, newServer(store, &fakeFlags{}), "Bearer good")
	if store.limit != 50 {
		t.Fatalf("store asked for %d, want 50", store.limit)
	}
	var events []Event
	_ = json.Unmarshal(body["events"], &events)
	if len(events) != 50 {
		t.Fatalf("%d events, want 50", len(events))
	}
	if events[0].ID != "id-060" || events[49].ID != "id-011" {
		t.Fatalf("order %s ... %s", events[0].ID, events[49].ID)
	}
}

func TestEmptyListIsAnArray(t *testing.T) {
	_, body := call(t, newServer(&fakeStore{}, &fakeFlags{}), "Bearer good")
	if string(body["events"]) != "[]" {
		t.Fatalf("events %q, want []", body["events"])
	}
}

func TestStoreFailure(t *testing.T) {
	rec, _ := call(t, newServer(&fakeStore{err: errors.New("down")}, &fakeFlags{}), "Bearer good")
	if rec.Code != http.StatusBadGateway {
		t.Fatalf("status %d, want 502", rec.Code)
	}
}

func TestUserKey(t *testing.T) {
	cases := []struct{ email, sub, want string }{
		{"ann@example.test", "auth0|1", "ann@example.test"},
		{"", "auth0|1", "auth0|1"},
		{"", "event-viewer-scripts@clients", "event-viewer-scripts"},
	}
	for _, c := range cases {
		if got := UserKey(c.email, c.sub); got != c.want {
			t.Errorf("UserKey(%q, %q) = %q, want %q", c.email, c.sub, got, c.want)
		}
	}
}

func TestIssuerURL(t *testing.T) {
	cases := map[string]string{
		"tenant.example.test":     "https://tenant.example.test",
		"https://zeroauthy:8443/": "https://zeroauthy:8443",
		"http://localhost:9000":   "http://localhost:9000",
	}
	for in, want := range cases {
		if got := IssuerURL(in); got != want {
			t.Errorf("IssuerURL(%q) = %q, want %q", in, got, want)
		}
	}
}
