package main

import (
	"context"
	"errors"
	"fmt"
	"log"
	"net/http"
	"os"
	"time"

	"github.com/aws/aws-sdk-go-v2/config"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/spf13/cobra"
)

const shutdownLimit = 10 * time.Second

func serveCommand() *cobra.Command {
	return &cobra.Command{
		Use:   "serve",
		Short: "Start the events API",
		Args:  cobra.NoArgs,
		RunE:  func(cmd *cobra.Command, _ []string) error { return serve(cmd.Context()) },
	}
}

func serve(ctx context.Context) error {
	table, err := requireEnv("EVENTS_TABLE")
	if err != nil {
		return err
	}
	domain, err := requireEnv("AUTH0_DOMAIN")
	if err != nil {
		return err
	}
	ttl, err := time.ParseDuration(envOr("JWKS_CACHE_TTL", "10m"))
	if err != nil {
		return fmt.Errorf("JWKS_CACHE_TTL: %w", err)
	}
	awsCfg, err := config.LoadDefaultConfig(ctx)
	if err != nil {
		return fmt.Errorf("aws config: %w", err)
	}
	store := NewDynamoStore(dynamodb.NewFromConfig(awsCfg), table)
	verifier := NewJWKSVerifier(IssuerURL(domain), "event-viewer-api", ttl)
	flags, closeFlags := NewLDFlags(os.Getenv("LD_SDK_KEY"), os.Getenv("LD_BASE_URI"))
	defer closeFlags()
	server := &http.Server{
		Addr:              ":" + envOr("PORT", "8080"),
		Handler:           NewServer(store, flags, verifier).Routes(),
		ReadHeaderTimeout: 10 * time.Second,
	}
	failed := make(chan error, 1)
	go func() { failed <- server.ListenAndServe() }()
	log.Printf("listening on %s", server.Addr)
	select {
	case err := <-failed:
		return err
	case <-ctx.Done():
	}
	closing, cancel := context.WithTimeout(context.Background(), shutdownLimit)
	defer cancel()
	if err := server.Shutdown(closing); err != nil {
		return err
	}
	if err := <-failed; !errors.Is(err, http.ErrServerClosed) {
		return err
	}
	return nil
}
