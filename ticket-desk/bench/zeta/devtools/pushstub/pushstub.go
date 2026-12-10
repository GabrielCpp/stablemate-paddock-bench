package pushstub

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

	"example.com/zeta/internal/config"
	"example.com/zeta/internal/runtime"
)

type Push struct {
	ID         string            `json:"id"`
	Token      string            `json:"token"`
	Platform   string            `json:"platform"`
	Title      string            `json:"title"`
	Body       string            `json:"body"`
	Data       map[string]string `json:"data"`
	ReceivedAt time.Time         `json:"received_at"`
}

type Server struct {
	key config.Secret

	mu     sync.Mutex
	pushes []Push
}

func New(key config.Secret) *Server {
	return &Server{key: key}
}

func (s *Server) Handler() http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("POST /send", s.record)
	mux.HandleFunc("GET /sent", s.list)
	mux.HandleFunc("DELETE /sent", s.clear)
	mux.HandleFunc("GET /healthz", func(w http.ResponseWriter, _ *http.Request) { w.WriteHeader(http.StatusOK) })
	return mux
}

func (s *Server) record(w http.ResponseWriter, r *http.Request) {
	presented := r.Header.Get("X-Api-Key")
	if subtle.ConstantTimeCompare([]byte(presented), []byte(s.key.Reveal())) != 1 {
		http.Error(w, "unauthorized", http.StatusUnauthorized)
		return
	}
	var push Push
	if err := json.NewDecoder(http.MaxBytesReader(w, r.Body, 1<<20)).Decode(&push); err != nil || push.Token == "" {
		http.Error(w, "token is required", http.StatusBadRequest)
		return
	}
	s.mu.Lock()
	push.ID = "PU" + strconv.Itoa(len(s.pushes)+1)
	push.ReceivedAt = time.Now().UTC()
	s.pushes = append(s.pushes, push)
	s.mu.Unlock()
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(http.StatusCreated)
	_ = json.NewEncoder(w).Encode(map[string]string{"id": push.ID, "status": "accepted"})
}

func (s *Server) list(w http.ResponseWriter, _ *http.Request) {
	s.mu.Lock()
	out := append([]Push{}, s.pushes...)
	s.mu.Unlock()
	w.Header().Set("Content-Type", "application/json")
	_ = json.NewEncoder(w).Encode(out)
}

func (s *Server) clear(w http.ResponseWriter, _ *http.Request) {
	s.mu.Lock()
	s.pushes = nil
	s.mu.Unlock()
	w.WriteHeader(http.StatusNoContent)
}

func Build(_ context.Context, settings config.Settings, logger *slog.Logger) (runtime.Runner, error) {
	if err := settings.Require("PUSH_API_KEY"); err != nil {
		return nil, err
	}
	addr := os.Getenv("PUSH_STUB_ADDR")
	if addr == "" {
		addr = ":9200"
	}
	httpServer := &http.Server{
		Addr:              addr,
		Handler:           New(settings.PushAPIKey).Handler(),
		ReadHeaderTimeout: 5 * time.Second,
	}
	return func(ctx context.Context) error {
		go func() {
			<-ctx.Done()
			shutdown, cancel := context.WithTimeout(context.Background(), 5*time.Second)
			defer cancel()
			_ = httpServer.Shutdown(shutdown)
		}()
		logger.Info("push stub listening", "addr", addr)
		if err := httpServer.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			return err
		}
		return nil
	}, nil
}
