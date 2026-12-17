package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"os"
	"strings"
	"time"
)

const scheme = "https://"

func newKey(args []string) {
	if len(args) > 0 {
		fail(2, "usage: evctl new-key")
	}
	base := setting("AUTH0_DOMAIN")
	if !strings.Contains(base, "://") {
		base = scheme + base
	}
	base = strings.TrimRight(base, "/")
	var proof struct {
		Token string `json:"access_token"`
	}
	ask(base+"/oauth/token", "", map[string]string{
		"grant_type":    "client_credentials",
		"client_id":     setting("EVCTL_CLIENT_ID"),
		"client_secret": setting("EVCTL_CLIENT_SECRET"),
		"audience":      base + "/api/v2/",
	}, &proof)
	var key struct {
		ID string `json:"kid"`
	}
	for range 2 {
		ask(base+"/api/v2/keys/signing/rotate", proof.Token, map[string]string{}, &key)
	}
	fmt.Printf("new tokens are signed by %s\n", key.ID)
}

func setting(name string) string {
	value := os.Getenv(name)
	if value == "" {
		fail(2, name+" is not set")
	}
	return value
}

func ask(url, token string, body map[string]string, into any) {
	sent, _ := json.Marshal(body)
	request, err := http.NewRequest(http.MethodPost, url, bytes.NewReader(sent))
	if err != nil {
		fail(1, err.Error())
	}
	request.Header.Set("Content-Type", "application/json")
	if token != "" {
		request.Header.Set("Authorization", "Bearer "+token)
	}
	client := http.Client{Timeout: 10 * time.Second}
	reply, err := client.Do(request)
	if err != nil {
		fail(1, "the sign-in service did not answer: "+err.Error())
	}
	defer reply.Body.Close()
	said, _ := io.ReadAll(reply.Body)
	if reply.StatusCode/100 != 2 {
		fail(1, fmt.Sprintf("the sign-in service answered %d: %s", reply.StatusCode, strings.TrimSpace(string(said))))
	}
	if err := json.Unmarshal(said, into); err != nil {
		fail(1, "the sign-in service answered something that is not JSON: "+err.Error())
	}
}
