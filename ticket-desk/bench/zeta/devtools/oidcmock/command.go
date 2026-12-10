package oidcmock

import (
	"context"
	"errors"
	"log/slog"
	"net/http"
	"os"
	"time"

	"example.com/zeta/internal/config"
	"example.com/zeta/internal/runtime"
)

func Build(_ context.Context, _ config.Settings, logger *slog.Logger) (runtime.Runner, error) {
	issuer := getenv("OIDC_MOCK_ISSUER", "http://localhost:9000")
	srv, err := New(issuer, getenv("OIDC_MOCK_AUDIENCE", "zeta"), DefaultUsers())
	if err != nil {
		return nil, err
	}
	httpServer := &http.Server{
		Addr:              getenv("OIDC_MOCK_ADDR", ":9000"),
		Handler:           srv.Handler(),
		ReadHeaderTimeout: 5 * time.Second,
	}
	return func(ctx context.Context) error {
		go func() {
			<-ctx.Done()
			shutdown, cancel := context.WithTimeout(context.Background(), 5*time.Second)
			defer cancel()
			_ = httpServer.Shutdown(shutdown)
		}()
		logger.Info("oidc mock listening", "addr", httpServer.Addr, "issuer", issuer)
		if err := httpServer.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			return err
		}
		return nil
	}, nil
}

func getenv(key, fallback string) string {
	if v := os.Getenv(key); v != "" {
		return v
	}
	return fallback
}
