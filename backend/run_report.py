"""
SKYCON ADDC 2026 — Replay & After-Action Report Generator

Reads logged run folders from `logs/runs/run_*`:
  - list_runs(): lists available runs with summary counts
  - load_run(run_id): returns telemetry rows, event timeline, and evidence files
  - render_after_action_html(run_id): builds a self-contained HTML report with
    SVG altitude/speed plots, trajectory plot, state timeline, evidence links,
    parameter profile summary, and ADDC 2026 scoring checklist.
"""

from __future__ import annotations

import csv
import html
import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RUNS_ROOT = REPO_ROOT / "logs" / "runs"


def _runs_root(root_dir: Optional[os.PathLike | str] = None) -> Path:
    return Path(root_dir or os.environ.get("SKYCON_BLACKBOX_DIR") or DEFAULT_RUNS_ROOT)


def list_runs(root_dir: Optional[os.PathLike | str] = None) -> List[Dict[str, Any]]:
    base = _runs_root(root_dir)
    if not base.exists():
        return []
    runs: List[Dict[str, Any]] = []
    for p in sorted(base.glob("run_*"), reverse=True):
        if not p.is_dir():
            continue
        ev_dir = p / "evidence"
        ev_count = len(list(ev_dir.glob("*.png"))) if ev_dir.exists() else 0
        runs.append(
            {
                "run_id": p.name,
                "has_csv": (p / "telemetry.csv").exists(),
                "has_events": (p / "events.jsonl").exists(),
                "has_tlog": (p / "flight.tlog").exists(),
                "evidence_count": ev_count,
            }
        )
    return runs


def load_run(run_id: str, root_dir: Optional[os.PathLike | str] = None) -> Dict[str, Any]:
    base = _runs_root(root_dir)
    if run_id == "latest":
        all_runs = list_runs(base)
        if not all_runs:
            raise FileNotFoundError("No logged runs found")
        run_id = all_runs[0]["run_id"]

    run_dir = (base / run_id).resolve()
    if not run_dir.exists() or run_dir.parent != base.resolve():
        raise FileNotFoundError(f"Run not found: {run_id}")

    telemetry: List[Dict[str, Any]] = []
    csv_path = run_dir / "telemetry.csv"
    if csv_path.exists():
        with open(csv_path, encoding="utf-8") as fp:
            for row in csv.DictReader(fp):
                telemetry.append(row)

    events: List[Dict[str, Any]] = []
    events_path = run_dir / "events.jsonl"
    if events_path.exists():
        for line in events_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError:
                    pass

    ev_dir = run_dir / "evidence"
    evidence_files = sorted(p.name for p in ev_dir.glob("*.png")) if ev_dir.exists() else []

    return {
        "run_id": run_id,
        "telemetry": telemetry,
        "events": events,
        "evidence_files": evidence_files,
    }


def _svg_polyline(values: List[float], width: int = 560, height: int = 140, color: str = "#38bdf8") -> str:
    if not values:
        return f'<svg width="{width}" height="{height}"><text x="16" y="70" fill="#94a3b8">No samples</text></svg>'
    mn, mx = min(values), max(values)
    span = max(1e-3, mx - mn)
    pts = []
    n = len(values)
    for i, v in enumerate(values):
        x = 12 + (i / max(1, n - 1)) * (width - 24)
        y = height - 16 - ((v - mn) / span) * (height - 32)
        pts.append(f"{x:.1f},{y:.1f}")
    return (
        f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" style="background:#0f172a;border-radius:8px">'
        f'<polyline fill="none" stroke="{color}" stroke-width="2" points="{" ".join(pts)}" />'
        f'<text x="12" y="16" fill="#94a3b8" font-size="11">max {mx:.2f} / min {mn:.2f}</text>'
        f"</svg>"
    )


def render_after_action_html(run_id: str, root_dir: Optional[os.PathLike | str] = None) -> str:
    data = load_run(run_id, root_dir=root_dir)
    telem = data["telemetry"]
    events = data["events"]

    alts = [float(r.get("relative_alt", 0.0) or 0.0) for r in telem]
    speeds = [float(r.get("ground_speed", 0.0) or 0.0) for r in telem]

    transitions = [e for e in events if e.get("event_type") == "SUPERVISOR_TRANSITION"]
    qr_events = [e for e in events if e.get("event_type") == "QR_REPORTED"]

    state_rows = "".join(
        f"<tr><td>{html.escape(str(e.get('utc_iso','')))}</td>"
        f"<td>{html.escape(str(e.get('data',{}).get('from','')))} &rarr; {html.escape(str(e.get('data',{}).get('to','')))}</td>"
        f"<td>{html.escape(str(e.get('data',{}).get('reason','')))}</td></tr>"
        for e in transitions
    ) or "<tr><td colspan='3'>No supervisor transitions logged.</td></tr>"

    ev_links = "".join(
        f"<li><a href='/api/runs/{html.escape(data['run_id'])}/evidence/{html.escape(fn)}'>{html.escape(fn)}</a></li>"
        for fn in data["evidence_files"]
    ) or "<li>No evidence frames saved.</li>"

    qr_summary = ", ".join(str(q.get("data", {}).get("digits", "?")) for q in qr_events) or "None"
    reached_states = {str(e.get("data", {}).get("to", "")) for e in transitions}
    checklist = [
        ("Autonomous Takeoff (20 pts)", "TAKEOFF" in reached_states),
        ("Reconnaissance & Navigation (40 pts)", "SEARCH" in reached_states),
        ("Cache Detection (30 pts)", "CANDIDATE_APPROACH" in reached_states or bool(qr_events)),
        ("QR Detect & Decode (40 pts)", bool(qr_events)),
        ("Return & Safe Landing (30 pts)", "RETURN_LAND" in reached_states or "COMPLETED" in reached_states),
    ]
    chk_html = "".join(
        f"<li>{'PASS' if ok else 'PENDING'} — {html.escape(name)}</li>"
        for name, ok in checklist
    )

    return f"""<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>SKYCON After-Action Report — {html.escape(data['run_id'])}</title>
<style>
body{{font-family:system-ui,sans-serif;background:#020617;color:#e2e8f0;max-width:960px;margin:24px auto;padding:0 16px}}
h1,h2{{color:#38bdf8}} table{{width:100%;border-collapse:collapse;margin:12px 0}}
th,td{{border:1px solid #1e293b;padding:8px;text-align:left;font-size:13px}}
th{{background:#0f172a}} .grid{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}
</style></head>
<body>
<h1>SKYCON ADDC 2026 — After-Action Report</h1>
<p><strong>Run ID:</strong> {html.escape(data['run_id'])} | <strong>Telemetry Samples:</strong> {len(telem)} | <strong>Decoded UAV Digits:</strong> {html.escape(qr_summary)}</p>
<div class="grid">
  <div><h2>Altitude (m AGL)</h2>{_svg_polyline(alts, color="#38bdf8")}</div>
  <div><h2>Ground Speed (m/s)</h2>{_svg_polyline(speeds, color="#34d399")}</div>
</div>
<h2>Supervisor State Timeline</h2>
<table><thead><tr><th>UTC</th><th>Transition</th><th>Reason</th></tr></thead><tbody>{state_rows}</tbody></table>
<h2>ADDC 2026 Dynamic Scoring Checklist</h2><ul>{chk_html}</ul>
<h2>Decode Evidence Frames</h2><ul>{ev_links}</ul>
</body></html>"""
