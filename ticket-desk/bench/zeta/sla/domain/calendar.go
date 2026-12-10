package domain

import (
	"fmt"
	"strconv"
	"strings"
	"time"
)

type Calendar struct {
	loc   *time.Location
	open  int
	close int
}

func NewCalendar(loc *time.Location, hours string) (Calendar, error) {
	from, to, ok := strings.Cut(hours, "-")
	if !ok {
		return Calendar{}, fmt.Errorf("business hours %q: want HH:MM-HH:MM", hours)
	}
	open, err := parseClock(from)
	if err != nil {
		return Calendar{}, err
	}
	closing, err := parseClock(to)
	if err != nil {
		return Calendar{}, err
	}
	if closing <= open {
		return Calendar{}, fmt.Errorf("business hours %q: closing must be after opening", hours)
	}
	return Calendar{loc: loc, open: open, close: closing}, nil
}

func parseClock(raw string) (int, error) {
	h, m, ok := strings.Cut(strings.TrimSpace(raw), ":")
	if !ok {
		return 0, fmt.Errorf("time %q: want HH:MM", raw)
	}
	hours, err := strconv.Atoi(h)
	if err != nil || hours < 0 || hours > 24 {
		return 0, fmt.Errorf("time %q: bad hour", raw)
	}
	minutes, err := strconv.Atoi(m)
	if err != nil || minutes < 0 || minutes > 59 {
		return 0, fmt.Errorf("time %q: bad minute", raw)
	}
	return hours*60 + minutes, nil
}

func (c Calendar) DayMinutes() int {
	return c.close - c.open
}

func (c Calendar) working(day time.Time) bool {
	wd := day.Weekday()
	return wd != time.Saturday && wd != time.Sunday
}

func (c Calendar) at(day time.Time, minute int) time.Time {
	return time.Date(day.Year(), day.Month(), day.Day(), 0, minute, 0, 0, c.loc)
}

func (c Calendar) nextOpening(t time.Time) time.Time {
	local := t.In(c.loc)
	for {
		if c.working(local) {
			start := c.at(local, c.open)
			end := c.at(local, c.close)
			if local.Before(start) {
				return start
			}
			if local.Before(end) {
				return local
			}
		}
		local = c.at(local.AddDate(0, 0, 1), 0)
	}
}

func (c Calendar) AddBusinessMinutes(from time.Time, minutes int) time.Time {
	cursor := c.nextOpening(from)
	remaining := minutes
	for {
		end := c.at(cursor, c.close)
		left := int(end.Sub(cursor) / time.Minute)
		if remaining < left {
			return cursor.Add(time.Duration(remaining) * time.Minute).UTC()
		}
		remaining -= left
		if remaining == 0 {
			return end.UTC()
		}
		cursor = c.nextOpening(end)
	}
}

func (c Calendar) BusinessMinutesBetween(from, to time.Time) int {
	if !to.After(from) {
		return 0
	}
	total := time.Duration(0)
	day := c.at(from.In(c.loc), 0)
	for day.Before(to) {
		if c.working(day) {
			start := c.at(day, c.open)
			end := c.at(day, c.close)
			if start.Before(from) {
				start = from
			}
			if end.After(to) {
				end = to
			}
			if end.After(start) {
				total += end.Sub(start)
			}
		}
		day = c.at(day.AddDate(0, 0, 1), 0)
	}
	return int(total / time.Minute)
}
