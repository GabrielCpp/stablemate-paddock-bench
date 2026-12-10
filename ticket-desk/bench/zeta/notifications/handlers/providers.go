package handlers

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"net/http"
	"net/url"
	"strings"
	"time"

	"example.com/zeta/internal/config"
	"example.com/zeta/notifications/domain"
)

type SMSSender interface {
	Send(ctx context.Context, to, body string) error
}

type PushSender interface {
	Send(ctx context.Context, device domain.Device, n domain.Notification) error
}

var httpClient = &http.Client{Timeout: 10 * time.Second}

type MessagingProvider struct {
	baseURL string
	token   config.Secret
}

func NewMessagingProvider(baseURL string, token config.Secret) *MessagingProvider {
	return &MessagingProvider{baseURL: strings.TrimRight(baseURL, "/"), token: token}
}

func (m *MessagingProvider) Send(ctx context.Context, to, body string) error {
	form := url.Values{"To": {to}, "Body": {body}}
	req, err := http.NewRequestWithContext(ctx, http.MethodPost, m.baseURL+"/Messages", strings.NewReader(form.Encode()))
	if err != nil {
		return err
	}
	req.Header.Set("Content-Type", "application/x-www-form-urlencoded")
	req.Header.Set("Authorization", "Bearer "+m.token.Reveal())
	return do(req, "messaging provider")
}

type PushProvider struct {
	baseURL string
	key     config.Secret
}

func NewPushProvider(baseURL string, key config.Secret) *PushProvider {
	return &PushProvider{baseURL: strings.TrimRight(baseURL, "/"), key: key}
}

func (p *PushProvider) Send(ctx context.Context, device domain.Device, n domain.Notification) error {
	payload, err := json.Marshal(map[string]any{
		"token":    device.PushToken,
		"platform": device.Platform,
		"title":    n.Title,
		"body":     n.Body,
		"data":     map[string]string{"kind": n.Kind, "ticket_id": n.TicketID, "asset_id": n.AssetID, "notification_id": n.ID},
	})
	if err != nil {
		return err
	}
	req, err := http.NewRequestWithContext(ctx, http.MethodPost, p.baseURL+"/send", bytes.NewReader(payload))
	if err != nil {
		return err
	}
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("X-Api-Key", p.key.Reveal())
	return do(req, "push provider")
}

func do(req *http.Request, name string) error {
	resp, err := httpClient.Do(req)
	if err != nil {
		return fmt.Errorf("%s unreachable", name)
	}
	defer resp.Body.Close()
	if resp.StatusCode/100 != 2 {
		return fmt.Errorf("%s answered %s", name, resp.Status)
	}
	return nil
}
