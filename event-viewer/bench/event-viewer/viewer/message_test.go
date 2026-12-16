package main

import (
	"context"
	"errors"
	"testing"
	"time"
)

type memStore struct {
	ids  map[string]Event
	fail error
}

func (m *memStore) Put(_ context.Context, e Event, _ time.Time) error {
	if m.fail != nil {
		return m.fail
	}
	if _, ok := m.ids[e.ID]; ok {
		return ErrDuplicate
	}
	m.ids[e.ID] = e
	return nil
}

const valid = `{"version":"0","id":"e1","source":"x.y","detail-type":"T","detail":{"a":1}}`

func TestParseValid(t *testing.T) {
	e, err := Parse(valid)
	if err != nil {
		t.Fatal(err)
	}
	if e.ID != "e1" || e.Source != "x.y" || e.Type != "T" || string(e.Detail) != `{"a":1}` {
		t.Fatalf("parsed %+v", e)
	}
}

func TestParseRejects(t *testing.T) {
	cases := map[string]string{
		"not json":       `hello`,
		"no id":          `{"source":"s","detail-type":"T","detail":{}}`,
		"no source":      `{"id":"e","detail-type":"T","detail":{}}`,
		"no detail-type": `{"id":"e","source":"s","detail":{}}`,
		"no detail":      `{"id":"e","source":"s","detail-type":"T"}`,
		"null detail":    `{"id":"e","source":"s","detail-type":"T","detail":null}`,
		"scalar detail":  `{"id":"e","source":"s","detail-type":"T","detail":"x"}`,
		"empty object":   `{}`,
		"json array":     `[1]`,
	}
	for name, body := range cases {
		t.Run(name, func(t *testing.T) {
			if _, err := Parse(body); err == nil {
				t.Fatal("want an error")
			}
		})
	}
}

func TestProcessStoresAndDeletes(t *testing.T) {
	st := &memStore{ids: map[string]Event{}}
	if !Process(context.Background(), st, valid, time.Now()) {
		t.Fatal("a stored message must be deleted")
	}
	if len(st.ids) != 1 {
		t.Fatalf("%d stored", len(st.ids))
	}
}

func TestProcessDuplicateStoresOnceAndDeletes(t *testing.T) {
	st := &memStore{ids: map[string]Event{}}
	Process(context.Background(), st, valid, time.Now())
	if !Process(context.Background(), st, valid, time.Now()) {
		t.Fatal("a duplicate must be deleted")
	}
	if len(st.ids) != 1 {
		t.Fatalf("%d stored, want 1", len(st.ids))
	}
}

func TestProcessMalformedIsKept(t *testing.T) {
	st := &memStore{ids: map[string]Event{}}
	if Process(context.Background(), st, `{"id":"e"}`, time.Now()) {
		t.Fatal("a malformed message must not be deleted")
	}
	if len(st.ids) != 0 {
		t.Fatal("a malformed message must not be stored")
	}
}

func TestProcessStoreErrorIsKept(t *testing.T) {
	st := &memStore{ids: map[string]Event{}, fail: errors.New("down")}
	if Process(context.Background(), st, valid, time.Now()) {
		t.Fatal("a failed store must not delete the message")
	}
}
