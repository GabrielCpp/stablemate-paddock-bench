package main

import (
	"context"
	"log"
	"net/http"
	"os"
	"time"

	"github.com/aws/aws-sdk-go-v2/config"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
)

func main() {
	ctx := context.Background()
	awsCfg, err := config.LoadDefaultConfig(ctx)
	if err != nil {
		log.Fatalf("aws config: %v", err)
	}
	store := NewDynamoStore(dynamodb.NewFromConfig(awsCfg), mustEnv("EVENTS_TABLE"))
	ttl, err := time.ParseDuration(envOr("JWKS_CACHE_TTL", "10m"))
	if err != nil {
		log.Fatalf("JWKS_CACHE_TTL: %v", err)
	}
	verifier := NewJWKSVerifier(IssuerURL(mustEnv("AUTH0_DOMAIN")), "event-viewer-api", ttl)
	flags, closeFlags := NewLDFlags(os.Getenv("LD_SDK_KEY"), os.Getenv("LD_BASE_URI"))
	defer closeFlags()
	srv := NewServer(store, flags, verifier)
	addr := ":" + envOr("PORT", "8080")
	log.Printf("listening on %s", addr)
	hs := &http.Server{Addr: addr, Handler: srv.Routes(), ReadHeaderTimeout: 10 * time.Second}
	log.Fatal(hs.ListenAndServe())
}

func mustEnv(name string) string {
	v := os.Getenv(name)
	if v == "" {
		log.Fatalf("%s is required", name)
	}
	return v
}

func envOr(name, def string) string {
	if v := os.Getenv(name); v != "" {
		return v
	}
	return def
}
