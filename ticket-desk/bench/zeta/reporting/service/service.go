package service

import (
	"context"
	"encoding/json"
	"sort"
	"time"

	"example.com/zeta/internal/apperr"
	"example.com/zeta/internal/bus"
	"example.com/zeta/internal/clock"
	"example.com/zeta/internal/userdir"
	"example.com/zeta/reporting/domain"
	"example.com/zeta/reporting/store"
)

const defaultWindow = 30 * 24 * time.Hour

type Directory interface {
	Caller(ctx context.Context) (userdir.Caller, error)
}

type Source interface {
	Created(ctx context.Context, from, to time.Time) ([]domain.Row, error)
	Active(ctx context.Context) ([]domain.Row, error)
	AgentNames(ctx context.Context) (map[string]string, error)
	Attainment(ctx context.Context, team string, from, to time.Time) ([]domain.TeamSla, error)
}

type Service struct {
	repo      *store.Store
	directory Directory
	source    Source
	bus       bus.Publisher
	clock     clock.Clock
}

func New(repo *store.Store, directory Directory, source Source, publisher bus.Publisher, clk clock.Clock) *Service {
	return &Service{repo: repo, directory: directory, source: source, bus: publisher, clock: clk}
}

func (s *Service) caller(ctx context.Context, admin bool) (userdir.Caller, error) {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return caller, err
	}
	if admin && !caller.IsAdmin() {
		return caller, apperr.Forbidden("only an admin manages reports")
	}
	if !caller.IsStaff() {
		return caller, apperr.Forbidden("reports are for IT staff")
	}
	return caller, nil
}

func (s *Service) period(from, to time.Time) domain.Period {
	if to.IsZero() {
		to = s.clock.Now()
	}
	if from.IsZero() {
		from = to.Add(-defaultWindow)
	}
	return domain.Period{From: from, To: to}
}

func (s *Service) Queue(ctx context.Context, from, to time.Time) (domain.Queue, error) {
	if _, err := s.caller(ctx, false); err != nil {
		return domain.Queue{}, err
	}
	return s.queue(ctx, s.period(from, to))
}

func (s *Service) queue(ctx context.Context, period domain.Period) (domain.Queue, error) {
	rows, err := s.source.Created(ctx, period.From, period.To)
	if err != nil {
		return domain.Queue{}, err
	}
	return domain.BuildQueue(period, rows), nil
}

func (s *Service) Workload(ctx context.Context) ([]domain.AgentLoad, error) {
	if _, err := s.caller(ctx, false); err != nil {
		return nil, err
	}
	return s.workload(ctx)
}

func (s *Service) workload(ctx context.Context) ([]domain.AgentLoad, error) {
	rows, err := s.source.Active(ctx)
	if err != nil {
		return nil, err
	}
	names, err := s.source.AgentNames(ctx)
	if err != nil {
		return nil, err
	}
	return domain.BuildWorkload(rows, names, s.clock.Now()), nil
}

func (s *Service) Sla(ctx context.Context, team string, from, to time.Time) (domain.SlaReport, error) {
	if _, err := s.caller(ctx, false); err != nil {
		return domain.SlaReport{}, err
	}
	return s.sla(ctx, team, s.period(from, to))
}

func (s *Service) sla(ctx context.Context, team string, period domain.Period) (domain.SlaReport, error) {
	teams, err := s.source.Attainment(ctx, team, period.From, period.To)
	if err != nil {
		return domain.SlaReport{}, err
	}
	return domain.SlaReport{Period: period, Teams: teams}, nil
}

func (s *Service) Schedules(ctx context.Context) ([]domain.Schedule, error) {
	if _, err := s.caller(ctx, true); err != nil {
		return nil, err
	}
	rows, err := s.repo.Schedules(ctx)
	sort.Slice(rows, func(i, j int) bool { return rows[i].CreatedAt.Before(rows[j].CreatedAt) })
	return rows, err
}

func (s *Service) CreateSchedule(ctx context.Context, kind, cron string, recipients []string) (domain.Schedule, error) {
	caller, err := s.caller(ctx, true)
	if err != nil {
		return domain.Schedule{}, err
	}
	if !domain.ValidKind(kind) {
		return domain.Schedule{}, apperr.Invalid("kind must be queue, workload or sla")
	}
	if !domain.ValidCron(cron) {
		return domain.Schedule{}, apperr.Invalid("cron must be five fields: minute hour day month weekday")
	}
	id, err := s.repo.NextID(ctx, "schedule", "SC-")
	if err != nil {
		return domain.Schedule{}, err
	}
	sc := domain.Schedule{ID: id, Kind: kind, Cron: cron, Recipients: recipients, CreatedBy: caller.Sub, LastActor: caller.Sub, CreatedAt: s.clock.Now()}
	if err := s.repo.CreateSchedule(ctx, sc); err != nil {
		return domain.Schedule{}, err
	}
	return s.repo.Schedule(ctx, id)
}

func (s *Service) DeleteSchedule(ctx context.Context, id string) error {
	if _, err := s.caller(ctx, true); err != nil {
		return err
	}
	if _, err := s.repo.Schedule(ctx, id); err != nil {
		return err
	}
	return s.repo.DeleteSchedule(ctx, id)
}

func (s *Service) payload(ctx context.Context, kind string) (string, error) {
	var value any
	var err error
	switch kind {
	case domain.KindQueue:
		value, err = s.queue(ctx, s.period(time.Time{}, time.Time{}))
	case domain.KindWorkload:
		value, err = s.workload(ctx)
	case domain.KindSla:
		value, err = s.sla(ctx, "", s.period(time.Time{}, time.Time{}))
	default:
		return "", apperr.Invalid("kind must be queue, workload or sla")
	}
	if err != nil {
		return "", err
	}
	body, err := json.Marshal(value)
	return string(body), err
}

func (s *Service) produce(ctx context.Context, scheduleID, kind string, recipients []string, actor string) (domain.Result, error) {
	body, err := s.payload(ctx, kind)
	if err != nil {
		return domain.Result{}, err
	}
	id, err := s.repo.NextID(ctx, "result", "RR-")
	if err != nil {
		return domain.Result{}, err
	}
	result := domain.Result{ID: id, ScheduleID: scheduleID, Kind: kind, PayloadJSON: body, LastActor: actor, CreatedAt: s.clock.Now()}
	if err := s.repo.PutResult(ctx, result); err != nil {
		return domain.Result{}, err
	}
	if _, err := s.bus.Publish(ctx, bus.SourceReporting, bus.DetailReportReady, bus.ReportReady{ReportID: id, Kind: kind, Recipients: recipients}); err != nil {
		return domain.Result{}, err
	}
	return result, nil
}

func (s *Service) Run(ctx context.Context, kind string, recipients []string) (domain.Result, error) {
	caller, err := s.caller(ctx, true)
	if err != nil {
		return domain.Result{}, err
	}
	if len(recipients) == 0 {
		recipients = []string{caller.Sub}
	}
	return s.produce(ctx, domain.AdhocID, kind, recipients, caller.Sub)
}

func (s *Service) RunDue(ctx context.Context, actor string) (int, error) {
	schedules, err := s.repo.Schedules(ctx)
	if err != nil {
		return 0, err
	}
	now := s.clock.Now()
	ran := 0
	for _, sc := range schedules {
		after := sc.CreatedAt
		if sc.LastRunAt != nil {
			after = *sc.LastRunAt
		}
		if !domain.Due(sc.Cron, after, now) {
			continue
		}
		if err := s.repo.MarkRun(ctx, sc.ID, now); err != nil {
			return ran, err
		}
		if _, err := s.produce(ctx, sc.ID, sc.Kind, sc.Recipients, actor); err != nil {
			return ran, err
		}
		ran++
	}
	return ran, nil
}
