"""link-shortener — the smoke task: one Go surface, three journeys, half an hour.

link-shortener-claude and link-shortener-codex run the same round on Claude and Codex under the same Claude judge.
"""

from __future__ import annotations

import dataclasses
from typing import Any

from paddock import Run, Score, score, step, task
from paddock.tasks import forensics as fx
from paddock.tasks import greenfield as gf
from paddock.tasks import stablemate as sm

OPENCODE = {
    "default_cli": "opencode",
    "profiles": {
        "opencode": {
            "powers": {
                "high": {
                    "model": "openai/gpt-5.6-terra",
                },
                "max": {
                    "model": "openai/gpt-5.6-sol",
                },
                "ultra": {
                    "model": "openai/gpt-5.6-sol",
                },
                "medium": {
                    "model": "openai/gpt-5.6-terra",
                },
                "low": {
                    "model": "openai/gpt-5.6-terra",
                },
            },
            "default": {
                "model": "openai/gpt-5.6-terra",
            },
        },
    },
    "qa_tools": {
        "jq": {
            "command": "jq",
            "description": "the jq CLI, for reading a durable store file as evidence that a write persisted",
        },
        "make": {
            "command": "make",
            "description": "the make CLI, for driving a repo's own documented build and plan targets",
        },
    },
}

CLAUDE = {
    "default_cli": "claude",
    "profiles": {
        "claude": {
            "powers": {
                "low": {"model": "claude-haiku-5-5", "effort": "medium"},
                "medium": {"model": "claude-sonnet-5-5", "effort": "medium"},
                "high": {"model": "claude-sonnet-5-5", "effort": "high"},
                "max": {"model": "claude-opus-5-5", "effort": "high"},
                "ultra": {"model": "claude-opus-5-5", "effort": "high"},
            },
            "default": {"model": "claude-sonnet-5-5", "effort": "medium"},
        },
    },
    "qa_tools": OPENCODE["qa_tools"],
}

CODEX = {
    "default_cli": "codex",
    "profiles": {
        "codex": {
            "powers": {
                "low": {"model": "@gpt-6.1-terra", "effort": "medium"},
                "medium": {"model": "@gpt-6.2-sol", "effort": "medium"},
                "high": {"model": "@gpt-6.2-sol", "effort": "high"},
                "max": {"model": "@gpt-6.2-astra", "effort": "high"},
                "ultra": {"model": "@gpt-6.2-astra", "effort": "high"},
            },
            "default": {"model": "@gpt-6.2-sol", "effort": "medium"},
        },
    },
    "qa_tools": OPENCODE["qa_tools"],
}

task(
    name="link-shortener",
    config=OPENCODE,
)


FIXTURE = gf.Fixture(
    milestone="milestones/share-short-links",
    decision_records="decisions",
    packs="stablemate,infra",
    docs_scaffold="shared-docs:docs",
    surfaces=(
        gf.Surface(
            service="api",
            service_root="api",
            packs="go",
            scaffolds="go-service:api",
            init_cmd="go mod init example.com/link-shortener/api",
            marker="go.mod",
        ),
    ),
    checks=(
        gf.Check(name="build", cmd="cd api && go build ./...", timeout_s=300.0),
        gf.Check(name="test", cmd="cd api && go test ./...", timeout_s=600.0),
    ),
    judge_cli="claude",
    judge_model="claude-sonnet-5-5",
    judge_effort="medium",
    budget_s={"genesis": 3600.0, "author": 14400.0, "coder": 25200.0},
)


@step()
def pin_config(run: Run) -> None:
    sm.pin_config(run)


@step()
def build(run: Run) -> None:
    gf.run_round(run, FIXTURE)


def merged_quota(shares: list[dict[str, Any]]) -> dict[str, Any] | None:
    if not shares:
        return None
    windows: dict[str, dict[str, Any]] = {}
    for share in shares:
        for name, w in (share.get("windows") or {}).items():
            seen = windows.get(name)
            if seen is None:
                windows[name] = dict(w)
                continue
            seen["start_pct"] = min(seen["start_pct"], w["start_pct"])
            seen["end_pct"] = w["end_pct"]
            seen["used_pct"] += w["used_pct"]
            seen["resets_crossed"] += w["resets_crossed"]
    plan = next((s["plan_type"] for s in shares if s.get("plan_type") is not None), None)
    return {"plan_type": plan, "windows": windows}


@score()
def grade(run: Run) -> Score:
    base = gf.score_round(run, FIXTURE)
    flows: list[dict[str, Any]] = []
    shares: list[dict[str, Any]] = []
    for entry in gf.phases_of(run):
        if not entry.get("run_dir"):
            continue
        run_dir = gf.runs_dir(run) / entry["run_dir"]
        flows.extend(fx.flow_costs(run_dir))
        share = fx.quota_share(run_dir)
        if share is not None:
            shares.append(share)
    usd = sum(row["usd"] for row in flows)
    share = merged_quota(shares)
    wall = sum(p.get("wall_s", 0.0) for p in gf.phases_of(run))
    cap_wait = sum(fx.cap_wait_by_node(run.workspace / "artifacts" / "build").values())
    active = wall - cap_wait
    return dataclasses.replace(
        base,
        headline=f"{base.headline}  ${usd:.2f}  active {active / 60:.0f} min",
        detail=(*base.detail, *fx.flow_cost_lines(flows),
                *([fx.quota_line(share)] if share is not None else [])),
        data={**base.data, "usd": usd, "flows": flows, "quota": share,
              "active_wall_s": active, "cap_wait_s": cap_wait},
    )


task(
    name="link-shortener-claude",
    config=CLAUDE,
)

for phase in (pin_config, build):
    step()(phase)
score()(grade)

task(
    name="link-shortener-codex",
    config=CODEX,
)

for phase in (pin_config, build):
    step()(phase)
score()(grade)
