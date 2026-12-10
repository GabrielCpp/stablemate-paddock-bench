package domain

import (
	"testing"
	"time"

	"github.com/stretchr/testify/require"
)

func calendar(t *testing.T) Calendar {
	t.Helper()
	loc, err := time.LoadLocation("Europe/Paris")
	require.NoError(t, err)
	c, err := NewCalendar(loc, "08:00-18:00")
	require.NoError(t, err)
	return c
}

func paris(t *testing.T, value string) time.Time {
	t.Helper()
	loc, err := time.LoadLocation("Europe/Paris")
	require.NoError(t, err)
	parsed, err := time.ParseInLocation("2006-01-02 15:04", value, loc)
	require.NoError(t, err)
	return parsed
}

func TestAddBusinessMinutes(t *testing.T) {
	c := calendar(t)
	cases := []struct {
		name    string
		from    string
		minutes int
		want    string
	}{
		{"inside the day", "2026-03-04 09:00", 120, "2026-03-04 11:00"},
		{"exactly to closing", "2026-03-04 16:00", 120, "2026-03-04 18:00"},
		{"rolls to the next morning", "2026-03-04 17:00", 120, "2026-03-05 09:00"},
		{"starts before opening", "2026-03-04 06:30", 30, "2026-03-04 08:30"},
		{"starts after closing", "2026-03-04 19:00", 30, "2026-03-05 08:30"},
		{"friday evening into monday", "2026-03-06 17:30", 60, "2026-03-09 08:30"},
		{"saturday start", "2026-03-07 10:00", 15, "2026-03-09 08:15"},
		{"several days", "2026-03-04 09:00", 2400, "2026-03-10 09:00"},
		{"zero minutes waits for opening", "2026-03-07 10:00", 0, "2026-03-09 08:00"},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			got := c.AddBusinessMinutes(paris(t, tc.from), tc.minutes)
			require.True(t, paris(t, tc.want).Equal(got), "want %s got %s", tc.want, got.In(paris(t, tc.from).Location()))
		})
	}
}

func TestBusinessMinutesBetween(t *testing.T) {
	c := calendar(t)
	cases := []struct {
		name string
		from string
		to   string
		want int
	}{
		{"same day", "2026-03-04 09:00", "2026-03-04 11:30", 150},
		{"overnight", "2026-03-04 17:00", "2026-03-05 09:00", 120},
		{"across a weekend", "2026-03-06 17:00", "2026-03-09 09:00", 120},
		{"only the weekend", "2026-03-07 09:00", "2026-03-08 20:00", 0},
		{"before opening to after closing", "2026-03-04 06:00", "2026-03-04 22:00", 600},
		{"reversed", "2026-03-04 11:00", "2026-03-04 09:00", 0},
		{"full week", "2026-03-02 00:00", "2026-03-09 00:00", 3000},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			require.Equal(t, tc.want, c.BusinessMinutesBetween(paris(t, tc.from), paris(t, tc.to)))
		})
	}
}

func TestAddAndBetweenAgree(t *testing.T) {
	c := calendar(t)
	from := paris(t, "2026-03-05 15:20")
	for _, minutes := range []int{1, 59, 600, 601, 1500} {
		end := c.AddBusinessMinutes(from, minutes)
		require.Equal(t, minutes, c.BusinessMinutesBetween(from, end))
	}
}

func TestNewCalendarRejectsBadHours(t *testing.T) {
	for _, spec := range []string{"", "8-18", "18:00-08:00", "08:00", "aa:00-10:00"} {
		_, err := NewCalendar(time.UTC, spec)
		require.Error(t, err, spec)
	}
}
