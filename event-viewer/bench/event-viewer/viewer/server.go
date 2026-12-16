package main

import (
	"context"
	"encoding/json"
	"errors"
	"log"
	"net/http"
	"strings"
)

const (
	eventLimit = 20
	flagKey    = "show-event-detail"
)

// Event is one stored bus event.
type Event struct {
	ID       string          `json:"id"`
	Type     string          `json:"type"`
	Source   string          `json:"source"`
	StoredAt string          `json:"storedAt"`
	Detail   json.RawMessage `json:"detail,omitempty"`
}

// Reader reads the newest events, newest first.
type Reader interface {
	Latest(ctx context.Context, limit int) ([]Event, error)
}

// Flags reads the show-event-detail flag for one user key.
type Flags interface {
	ShowDetail(userKey string) (bool, error)
}

// Verifier checks a bearer token and returns the user key it stands for.
type Verifier interface {
	Verify(ctx context.Context, token string) (string, error)
}

// Server answers the events API.
type Server struct {
	store    Reader
	flags    Flags
	verifier Verifier
}

// NewServer wires the ports of the events API.
func NewServer(store Reader, flags Flags, verifier Verifier) *Server {
	return &Server{store: store, flags: flags, verifier: verifier}
}

// Routes returns the HTTP routes of the API.
func (s *Server) Routes() http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /healthz", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		_, _ = w.Write([]byte(`{"status":"ok"}`))
	})
	mux.HandleFunc("GET /api/events", s.events)
	return mux
}

type eventsResponse struct {
	Events            []Event `json:"events"`
	DetailUnavailable bool    `json:"detailUnavailable,omitempty"`
}

func (s *Server) events(w http.ResponseWriter, r *http.Request) {
	token, ok := strings.CutPrefix(r.Header.Get("Authorization"), "Bearer ")
	if !ok || strings.TrimSpace(token) == "" {
		unauthorized(w)
		return
	}
	userKey, err := s.verifier.Verify(r.Context(), strings.TrimSpace(token))
	if errors.Is(err, ErrSignInUnavailable) {
		log.Printf("verify: %v", err)
		http.Error(w, "sign-in unavailable", http.StatusServiceUnavailable)
		return
	}
	if err != nil {
		log.Printf("verify: %v", err)
		unauthorized(w)
		return
	}
	events, err := s.store.Latest(r.Context(), eventLimit)
	if err != nil {
		log.Printf("store: %v", err)
		http.Error(w, "store unavailable", http.StatusBadGateway)
		return
	}
	if events == nil {
		events = []Event{}
	}
	resp := eventsResponse{Events: events}
	show, err := s.flags.ShowDetail(userKey)
	if err != nil {
		log.Printf("flag: %v", err)
		resp.DetailUnavailable = true
		show = false
	}
	if !show {
		for i := range resp.Events {
			resp.Events[i].Detail = nil
		}
	}
	w.Header().Set("Content-Type", "application/json")
	_ = json.NewEncoder(w).Encode(resp)
}

func unauthorized(w http.ResponseWriter) {
	w.Header().Set("WWW-Authenticate", "Bearer")
	http.Error(w, "unauthorized", http.StatusUnauthorized)
}
