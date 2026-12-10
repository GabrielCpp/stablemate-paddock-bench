package domain

import (
	"testing"

	"github.com/stretchr/testify/require"
)

func TestNewTimerSchedulesWarningAndDue(t *testing.T) {
	c := calendar(t)
	start := paris(t, "2026-03-04 09:00")
	timer := NewTimer(c, "TD-1", KindResponse, 120, start)
	require.True(t, paris(t, "2026-03-04 11:00").Equal(timer.Due))
	require.True(t, paris(t, "2026-03-04 10:36").Equal(timer.WarnAt))
	require.True(t, timer.Active())
}

func TestPauseAndResumeShiftTheDeadline(t *testing.T) {
	c := calendar(t)
	timer := NewTimer(c, "TD-1", KindResolution, 240, paris(t, "2026-03-04 09:00"))
	require.True(t, timer.Pause(c, paris(t, "2026-03-04 10:00")))
	require.Equal(t, 60, timer.ConsumedMinutes)
	require.False(t, timer.Active())
	require.False(t, timer.Pause(c, paris(t, "2026-03-04 10:30")))
	require.True(t, timer.Resume(c, paris(t, "2026-03-05 14:00")))
	require.True(t, paris(t, "2026-03-05 17:00").Equal(timer.Due))
	require.Equal(t, 180, timer.Remaining(c, paris(t, "2026-03-05 14:00")))
	require.Equal(t, 120, timer.Remaining(c, paris(t, "2026-03-05 15:00")))
}

func TestStopFreezesConsumption(t *testing.T) {
	c := calendar(t)
	timer := NewTimer(c, "TD-1", KindResponse, 120, paris(t, "2026-03-04 16:30"))
	require.True(t, timer.Stop(c, paris(t, "2026-03-05 08:30")))
	require.Equal(t, 120, timer.ConsumedMinutes)
	require.NotNil(t, timer.StoppedAt)
	require.False(t, timer.Stop(c, paris(t, "2026-03-05 09:30")))
	require.False(t, timer.Resume(c, paris(t, "2026-03-05 09:30")))
	require.Equal(t, 120, timer.Consumed(c, paris(t, "2026-03-06 09:30")))
	require.False(t, timer.Missed())
}

func TestCheckReportsWarningThenBreachOnce(t *testing.T) {
	c := calendar(t)
	timer := NewTimer(c, "TD-1", KindResponse, 100, paris(t, "2026-03-04 09:00"))
	warn, breach := timer.Check(paris(t, "2026-03-04 10:00"))
	require.False(t, warn)
	require.False(t, breach)
	warn, breach = timer.Check(paris(t, "2026-03-04 10:25"))
	require.True(t, warn)
	require.False(t, breach)
	timer.Warned = true
	warn, breach = timer.Check(paris(t, "2026-03-04 10:25"))
	require.False(t, warn)
	require.False(t, breach)
	warn, breach = timer.Check(paris(t, "2026-03-04 10:40"))
	require.False(t, warn)
	require.True(t, breach)
	timer.Breached = true
	_, breach = timer.Check(paris(t, "2026-03-04 12:00"))
	require.False(t, breach)
	require.True(t, timer.Missed())
}

func TestPausedTimerNeverBreaches(t *testing.T) {
	c := calendar(t)
	timer := NewTimer(c, "TD-1", KindResolution, 60, paris(t, "2026-03-04 09:00"))
	timer.Pause(c, paris(t, "2026-03-04 09:10"))
	warn, breach := timer.Check(paris(t, "2026-03-09 09:00"))
	require.False(t, warn)
	require.False(t, breach)
}

func TestRetargetKeepsConsumedTime(t *testing.T) {
	c := calendar(t)
	timer := NewTimer(c, "TD-1", KindResolution, 960, paris(t, "2026-03-04 09:00"))
	require.True(t, timer.Retarget(c, paris(t, "2026-03-04 11:00"), 240))
	require.Equal(t, 120, timer.ConsumedMinutes)
	require.True(t, paris(t, "2026-03-04 13:00").Equal(timer.Due))
	require.False(t, timer.Retarget(c, paris(t, "2026-03-04 11:00"), 240))
}

func TestRestartAfterStop(t *testing.T) {
	c := calendar(t)
	timer := NewTimer(c, "TD-1", KindResolution, 240, paris(t, "2026-03-04 09:00"))
	timer.Stop(c, paris(t, "2026-03-04 10:00"))
	require.True(t, timer.Restart(c, paris(t, "2026-03-04 14:00")))
	require.True(t, timer.Active())
	require.Nil(t, timer.StoppedAt)
	require.True(t, paris(t, "2026-03-04 17:00").Equal(timer.Due))
}

func TestResolveFallsBackByPriorityThenDefault(t *testing.T) {
	policies := []Policy{
		NewPolicy("network", "critical", 15, 120, true, true),
		NewPolicy("access", "high", 30, 240, true, false),
		NewPolicy("hardware", "high", 45, 300, true, false),
	}
	require.Equal(t, 15, Resolve(policies, "network", "critical").FirstResponseMinutes)
	require.Equal(t, 30, Resolve(policies, "access", "high").FirstResponseMinutes)
	require.Equal(t, 30, Resolve(policies, "other", "high").FirstResponseMinutes)
	fallback := Resolve(policies, "other", "low")
	require.Equal(t, DefaultFirst, fallback.FirstResponseMinutes)
	require.Equal(t, DefaultSolve, fallback.ResolutionMinutes)
}

func TestStopsResponse(t *testing.T) {
	require.False(t, StopsResponse("open"))
	require.False(t, StopsResponse("triaged"))
	require.True(t, StopsResponse("in_progress"))
	require.True(t, StopsResponse("resolved"))
}
