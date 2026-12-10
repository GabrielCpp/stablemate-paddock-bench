package messagingstub

import (
	"context"
	"crypto/subtle"
	"encoding/json"
	"errors"
	"log/slog"
	"net/http"
	"os"
	"strconv"
	"sync"
	"time"

	"example.com/zeta/internal/auth"
	"example.com/zeta/internal/config"
	"example.com/zeta/internal/runtime"
)

type Message struct {
	ID         string    `json:"id"`
	To         string    `json:"to"`
	Body       string    `json:"body"`
	ReceivedAt time.Time `json:"received_at"`
}

type Server struct {
	token config.Secret

	mu       sync.Mutex
	messages []Message
}

func New(token config.Secret) *Server {
	return &Server{token: token}
}

func (s *Server) Handler() http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("POST /Messages", s.record)
	mux.HandleFunc("GET /messages", s.list)
	mux.HandleFunc("DELETE /messages", s.clear)
	mux.HandleFunc("GET /healthz", func(w http.ResponseWriter, _ *http.Request) { w.WriteHeader(http.StatusOK) })
	return mux
}

func (s *Server) record(w http.ResponseWriter, r *http.Request) {
	presented, ok := auth.BearerToken(r.Header.Get("Authorization"))
	if !ok || subtle.ConstantTimeCompare([]byte(presented), []byte(s.token.Reveal())) != 1 {
		http.Error(w, "unauthorized", http.StatusUnauthorized)
		return
	}
	if err := r.ParseForm(); err != nil || r.PostForm.Get("To") == "" || r.PostForm.Get("Body") == "" {
		http.Error(w, "To and Body are required", http.StatusBadRequest)
		return
	}
	s.mu.Lock()
	message := Message{
		ID:         "SM" + strconv.Itoa(len(s.messages)+1),
		To:         r.PostForm.Get("To"),
		Body:       r.PostForm.Get("Body"),
		ReceivedAt: time.Now().UTC(),
	}
	s.messages = append(s.messages, message)
	s.mu.Unlock()
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(http.StatusCreated)
	_ = json.NewEncoder(w).Encode(map[string]string{"sid": message.ID, "status": "queued"})
}

func (s *Server) list(w http.ResponseWriter, _ *http.Request) {
	s.mu.Lock()
	out := append([]Message{}, s.messages...)
	s.mu.Unlock()
	w.Header().Set("Content-Type", "application/json")
	_ = json.NewEncoder(w).Encode(out)
}

func (s *Server) clear(w http.ResponseWriter, _ *http.Request) {
	s.mu.Lock()
	s.messages = nil
	s.mu.Unlock()
	w.WriteHeader(http.StatusNoContent)
}

func Build(_ context.Context, settings config.Settings, logger *slog.Logger) (runtime.Runner, error) {
	if err := settings.Require("MESSAGING_API_TOKEN"); err != nil {
		return nil, err
	}
	addr := os.Getenv("MESSAGING_STUB_ADDR")
	if addr == "" {
		addr = ":9100"
	}
	httpServer := &http.Server{
		Addr:              addr,
		Handler:           New(settings.MessagingAPIToken).Handler(),
		ReadHeaderTimeout: 5 * time.Second,
	}
	return func(ctx context.Context) error {
		go func() {
			<-ctx.Done()
			shutdown, cancel := context.WithTimeout(context.Background(), 5*time.Second)
			defer cancel()
			_ = httpServer.Shutdown(shutdown)
		}()
		logger.Info("messaging stub listening", "addr", addr)
		if err := httpServer.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			return err
		}
		return nil
	}, nil
}
