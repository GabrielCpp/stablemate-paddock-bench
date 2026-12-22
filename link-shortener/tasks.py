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

FIXTURE = gf.Fixture(
    milestone="product/milestones/share-short-links",
    decision_records="product",
    packs="stablemate,infra",
    surfaces=(
        gf.Surface(
            service="api",
            repo="link-shortener",
            service_root="api",
            packs="go",
            scaffolds="go-service:api",
            init_cmd="go mod init example.com/link-shortener/api",
            marker="go.mod",
        ),
    ),
    checks=(
        gf.Check(name="build", cmd="cd link-shortener/api && go build ./...", timeout_s=300.0),
        gf.Check(name="test", cmd="cd link-shortener/api && go test ./...", timeout_s=600.0),
    ),
    judge_cli="claude",
    judge_model="claude-sonnet-5-5",
    judge_effort="medium",
    budget_s={"genesis": 3600.0, "author": 14400.0, "coder": 10800.0},
)


def pin_config(run: Run) -> None:
    sm.pin_config(run)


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


for name, cli in (("link-shortener", "opencode"), ("link-shortener-claude", "claude"), ("link-shortener-codex", "codex")):
    task(name=name, config={"default_cli": cli})
    step()(pin_config)
    step()(build)
    score()(grade)
