#!/usr/bin/env python3
"""Compute V8 longitudinal narrative and reliability metrics from SnapshotNode JSON files."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


def pct(numerator: int, denominator: int) -> str:
    if denominator == 0:
        return "0.0% (0/0)"
    return f"{(numerator / denominator) * 100:.1f}% ({numerator}/{denominator})"


def load_snapshots(path: Path) -> list[dict[str, Any]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise ValueError(f"{path}: top-level JSON must be a list of SnapshotNode objects")
    return [item for item in raw if isinstance(item, dict)]


def analyze_snapshots(nodes: list[dict[str, Any]]) -> dict[str, Any]:
    total = len(nodes)
    cohorts = sorted({n.get("event_cohort_id", "") for n in nodes if n.get("event_cohort_id")})
    claims = sorted({n.get("claim_id", "") for n in nodes if n.get("claim_id")})

    premature_certainty = 0
    walk_backs_and_pivots = 0
    revisions_with_note = 0
    revisions_total = 0
    chained_nodes = 0
    total_velocity_1h = 0.0
    velocity_samples = 0

    by_desk: Counter[str] = Counter()
    by_role: Counter[str] = Counter()
    by_availability: Counter[str] = Counter()
    by_stance: Counter[str] = Counter()
    by_tier: Counter[str] = Counter()
    by_claim: defaultdict[str, int] = defaultdict(int)

    for node in nodes:
        meta = node.get("outlet_metadata") or {}
        cls = node.get("classification") or {}
        diff = node.get("diff_metadata") or {}
        reach = node.get("reach_proxies") or {}

        claim_id = node.get("claim_id") or "unassigned"
        by_claim[claim_id] += 1

        network = meta.get("network") or "Unknown Network"
        desk = meta.get("sub_outlet_desk") or "Unspecified Desk"
        by_desk[f"{network} — {desk}"] += 1

        role = meta.get("source_role") or "unknown"
        by_role[role] += 1

        avail = node.get("availability_status") or "unknown"
        by_availability[avail] += 1

        stance = cls.get("stance_tag") or "unknown"
        tier = cls.get("evidence_tier") or "unknown"
        by_stance[stance] += 1
        by_tier[tier] += 1

        if node.get("supersedes_snapshot_id"):
            chained_nodes += 1

        if stance == "Firm / Accusatory" and tier in {"Tier 1", "Tier 2"}:
            premature_certainty += 1

        if stance in {"Walked Back / Exonerating / Unrelated", "Silent Edit / Quiet Pivot"}:
            walk_backs_and_pivots += 1

        if stance in {"Walked Back / Exonerating / Unrelated", "Silent Edit / Quiet Pivot", "Hedged / Qualified"} or diff.get("headline_changed") or diff.get("body_changed"):
            revisions_total += 1
            if diff.get("correction_note_present") is True:
                revisions_with_note += 1

        vel = reach.get("engagement_velocity_1h")
        if isinstance(vel, (int, float)) and not isinstance(vel, bool):
            total_velocity_1h += float(vel)
            velocity_samples += 1

    avg_velocity = f"{total_velocity_1h / velocity_samples:.1f}" if velocity_samples else "N/A"

    return {
        "total_snapshots": total,
        "cohorts": cohorts,
        "claims": claims,
        "chained_nodes": chained_nodes,
        "premature_certainty_rate": pct(premature_certainty, total),
        "walk_back_and_pivot_rate": pct(walk_backs_and_pivots, total),
        "correction_transparency_rate": pct(revisions_with_note, revisions_total),
        "avg_engagement_velocity_1h": avg_velocity,
        "by_claim": dict(by_claim),
        "by_desk": dict(by_desk),
        "by_role": dict(by_role),
        "by_availability": dict(by_availability),
        "by_stance": dict(by_stance),
        "by_tier": dict(by_tier),
    }


def format_report(source_label: str, stats: dict[str, Any]) -> str:
    lines = [
        f"=== V8 Cohort Metrics: {source_label} ===",
        f"Snapshots (N):              {stats['total_snapshots']}",
        f"Event Cohorts:              {', '.join(stats['cohorts']) or 'None'}",
        f"Distinct Claims:            {len(stats['claims'])}",
        f"Supersedes Links:           {stats['chained_nodes']}",
        f"Premature Certainty Rate:   {stats['premature_certainty_rate']}",
        f"Walk-Back & Pivot Rate:     {stats['walk_back_and_pivot_rate']}",
        f"Correction Note Share:      {stats['correction_transparency_rate']}",
        f"Avg 1h Velocity (samples):  {stats['avg_engagement_velocity_1h']}",
        "",
        "By Claim ID:",
    ]
    for k, v in sorted(stats["by_claim"].items()):
        lines.append(f"  - {k}: {v}")

    lines.append("\nBy Network & Sub-Outlet Desk:")
    for k, v in sorted(stats["by_desk"].items()):
        lines.append(f"  - {k}: {v}")

    lines.append("\nBy Evidence Tier:")
    for k, v in sorted(stats["by_tier"].items()):
        lines.append(f"  - {k}: {v}")

    lines.append("\nBy Stance Tag:")
    for k, v in sorted(stats["by_stance"].items()):
        lines.append(f"  - {k}: {v}")

    lines.append("\nBy Availability Status:")
    for k, v in sorted(stats["by_availability"].items()):
        lines.append(f"  - {k}: {v}")

    return "\n".join(lines)


def discover_json_files(paths: list[str]) -> list[Path]:
    files: list[Path] = []
    for raw in paths:
        p = Path(raw)
        if p.is_dir():
            files.extend(sorted(p.rglob("*.json")))
        else:
            files.append(p)
    return files


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build V8 longitudinal metrics from SnapshotNode JSON files."
    )
    parser.add_argument(
        "paths",
        nargs="*",
        default=["examples"],
        help="JSON files or directories to analyze (default: examples)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output machine-readable JSON instead of a text report",
    )
    args = parser.parse_args(argv)

    files = discover_json_files(args.paths)
    if not files:
        print("No JSON files found.", file=sys.stderr)
        return 1

    all_nodes: list[dict[str, Any]] = []
    per_file: dict[str, Any] = {}

    for f in files:
        if not f.exists():
            print(f"ERROR: {f} does not exist.", file=sys.stderr)
            return 1
        nodes = load_snapshots(f)
        all_nodes.extend(nodes)
        per_file[str(f)] = analyze_snapshots(nodes)

    combined = analyze_snapshots(all_nodes)

    if args.json:
        print(json.dumps({"per_file": per_file, "combined": combined}, indent=2))
        return 0

    for label, stats in per_file.items():
        print(format_report(label, stats))
        print()

    if len(per_file) > 1:
        print(format_report("COMBINED ALL FIXTURES", combined))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
