package main

import (
	"context"
	"encoding/json"
	"errors"
	"log"
	"time"
)

// ErrDuplicate means the event id is already stored.
var ErrDuplicate = errors.New("duplicate event")

// Writer stores an event once per id.
type Writer interface {
	Put(ctx context.Context, e Event, storedAt time.Time) error
}

type message struct {
	ID         string          `json:"id"`
	Source     string          `json:"source"`
	DetailType string          `json:"detail-type"`
	Detail     json.RawMessage `json:"detail"`
}

// validate reports the first thing that keeps a message from being a bus event.
func (m message) validate() error {
	if m.ID == "" || m.Source == "" || m.DetailType == "" {
		return errors.New("id, source and detail-type are required")
	}
	var detail map[string]any
	if err := json.Unmarshal(m.Detail, &detail); err != nil || detail == nil {
		return errors.New("detail must be a JSON object")
	}
	return nil
}

// Parse validates a queue message body as a bus event.
func Parse(body string) (Event, error) {
	var m message
	if err := json.Unmarshal([]byte(body), &m); err != nil {
		return Event{}, err
	}
	if err := m.validate(); err != nil {
		return Event{}, err
	}
	return Event{ID: m.ID, Type: m.DetailType, Source: m.Source, Detail: m.Detail}, nil
}

// Process stores one message body and reports whether the message may be deleted.
func Process(ctx context.Context, store Writer, body string, now time.Time) bool {
	e, err := Parse(body)
	if err != nil {
		log.Printf("rejected message, left for the dead-letter queue: %v", err)
		return false
	}
	err = store.Put(ctx, e, now)
	switch {
	case err == nil:
		log.Printf("stored event %s", e.ID)
		return true
	case errors.Is(err, ErrDuplicate):
		log.Printf("event %s already stored", e.ID)
		return true
	default:
		log.Printf("store event %s: %v", e.ID, err)
		return false
	}
}
