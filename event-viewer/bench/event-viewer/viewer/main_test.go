package main

import (
	"bytes"
	"strings"
	"testing"
)

func run(t *testing.T, args ...string) (string, error) {
	t.Helper()
	root := rootCommand()
	var out bytes.Buffer
	root.SetOut(&out)
	root.SetErr(&out)
	root.SetArgs(args)
	err := root.ExecuteContext(t.Context())
	return out.String(), err
}

func TestHelpNamesBothEntryPoints(t *testing.T) {
	out, err := run(t, "--help")
	if err != nil || !strings.Contains(out, "\n  serve ") || !strings.Contains(out, "\n  handle ") {
		t.Fatalf("help: %v\n%s", err, out)
	}
}

func TestACommandNamesTheSettingItMisses(t *testing.T) {
	cases := []struct{ command, table, missing string }{
		{"serve", "", "EVENTS_TABLE"},
		{"serve", "t", "AUTH0_DOMAIN"},
		{"handle", "", "EVENTS_TABLE"},
		{"handle", "t", "EVENTS_QUEUE_URL"},
	}
	for _, c := range cases {
		t.Run(c.command+" "+c.missing, func(t *testing.T) {
			t.Setenv("EVENTS_TABLE", c.table)
			t.Setenv("AUTH0_DOMAIN", "")
			t.Setenv("EVENTS_QUEUE_URL", "")
			if out, err := run(t, c.command); err == nil || !strings.Contains(out, c.missing+" is required") {
				t.Fatalf("got %v\n%s", err, out)
			}
		})
	}
}
