"""The reporting service of the zeta desk, as ostler loads it. It answers gRPC on port 50059 of the compose stack and
signs callers in through the stack's identity provider on 9000. Bring the stack up from the app's root with
`docker compose up -d`; the scheduler runs beside the API as `reporting-scheduler`."""

from __future__ import annotations

from ostler.book import App, Because, Diverges, Environment, Service, Unseen

from ..shared.places import stack
from . import fixtures
from .endpoints import ALL as ENDPOINTS, CreateScheduledReport, GetAgentWorkload, GetSlaReport, ListScheduledReports
from .health import TheDeskAnswers
from .journeys import ALL as JOURNEYS
from .model.cast import ADMIN, CAST
from .model.lifecycle import MATRICES
from .model.records import ReportResult, ScheduledReport
from .model.state import Reporting
from .surface import ReportingDesk

LOCAL = Environment("local", {"reporting": "localhost:50059", "oidc": "http://localhost:9000"})

AGENT_ROWS = ("agent_id", "agent_name", "open", "in_progress", "median_age_seconds")
TEAM_ROWS = ("team_id", "response_met", "response_breached", "resolution_met", "resolution_breached", "avg_response_minutes",
             "avg_resolution_minutes")

UNSEEN = (
    *(Unseen(GetAgentWorkload, f"OK: agents[].{name}", Because.OUTSIDE,
             "A row is an agent's active tickets in the ticket service, which every user of the shared environment fills; "
             "no cell can own an agent's whole load, so the rows stay out of the comparison and the list's entry rules "
             "judge their order and that each holds active work.") for name in AGENT_ROWS),
    *(Unseen(GetSlaReport, f"OK: teams[].{name}", Because.OUTSIDE,
             "A row is a team's stopped timers in the SLA service, which every user of the shared environment fills; the "
             "book asks windows no timer stopped in, and the list's entry rule judges that each team is listed once.")
      for name in TEAM_ROWS),
    Unseen(ListScheduledReports, "OK: reports[].last_run_at", Because.RUNTIME,
           "Only the scheduler fills it, on its once-a-minute tick after a minute the cron names has gone by, so a "
           "schedule fires up to two minutes after it is made; the run waits for an effect at most a thousand reads, "
           "about twenty seconds here. The book's schedules fire on New Year's morning and are listed unfired."),
    Unseen(CreateScheduledReport, "OK: last_run_at", Because.NEVER_FILLED,
           "A schedule just made has never fired, so the service answers it with no last run."),
)

service = Service[Reporting](
    name="reporting",
    environments={"local": LOCAL},
    default_environment="local",
    new_model=Reporting,
    cast=CAST,
    surface=ReportingDesk,
    journeys=JOURNEYS,
    health=(TheDeskAnswers,),
    stack=stack,
    endpoints=ENDPOINTS,
    matrices=MATRICES,
    records=(ScheduledReport, ReportResult),
    watch=(ListScheduledReports(by=ADMIN),),
    unseen=UNSEEN,
    diverges=(Diverges(GetSlaReport, "team_id unknown", why="The team is a filter: a team id that names no team lists no team."),),
    app=App(roots=("reporting",), verified="VERIFIED"),
    words={**{e.__name__: e for e in ENDPOINTS},
           **{name: getattr(fixtures, name) for name in fixtures.__all__}},
)
