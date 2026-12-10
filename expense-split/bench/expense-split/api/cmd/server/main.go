// Command server starts the expense-split HTTP API.
package main

import (
	"context"
	"fmt"
	"log"
	"net/http"

	"github.com/go-chi/chi/v5"

	"example.com/expense-split/api/internal/app"
	"example.com/expense-split/api/pkg/api"
)

func main() {
	ctx := context.Background()

	settings := app.LoadSettings()

	container, err := app.NewContainer(ctx, settings)
	if err != nil {
		log.Fatalf("failed to build container: %v", err)
	}
	defer func() {
		_ = container.Close()
	}()

	router := chi.NewRouter()
	handler := api.HandlerFromMux(container.Server, router)

	addr := fmt.Sprintf(":%s", settings.HTTPPort)
	container.Logger.Sugar().Infof("listening on %s", addr)

	if err := http.ListenAndServe(addr, handler); err != nil { //nolint:gosec // local dev server, no timeouts required
		log.Fatalf("server exited: %v", err)
	}
}
