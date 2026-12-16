package main

import (
	"fmt"
	"log"
	"time"

	"github.com/launchdarkly/go-sdk-common/v3/ldcontext"
	ld "github.com/launchdarkly/go-server-sdk/v7"
	"github.com/launchdarkly/go-server-sdk/v7/interfaces"
	"github.com/launchdarkly/go-server-sdk/v7/ldcomponents"
)

// LDFlags evaluates flags through a LaunchDarkly client.
type LDFlags struct {
	client *ld.LDClient
}

// NewLDFlags starts the client and returns it with its close function.
func NewLDFlags(sdkKey, baseURI string) (*LDFlags, func()) {
	var cfg ld.Config
	if baseURI != "" {
		cfg.ServiceEndpoints = interfaces.ServiceEndpoints{Polling: baseURI, Events: baseURI, Streaming: baseURI}
		cfg.Events = ldcomponents.SendEvents().FlushInterval(time.Second)
	}
	client, err := ld.MakeCustomClient(sdkKey, cfg, 5*time.Second)
	if err != nil {
		log.Printf("flag service not ready: %v", err)
	}
	return &LDFlags{client: client}, func() { _ = client.Close() }
}

// ShowDetail reports whether show-event-detail is "on" for the user key.
func (f *LDFlags) ShowDetail(userKey string) (bool, error) {
	if !f.client.Initialized() {
		return false, fmt.Errorf("flag client not initialized")
	}
	v, err := f.client.StringVariation(flagKey, ldcontext.New(userKey), "off")
	if err != nil {
		return false, err
	}
	return v == "on", nil
}
