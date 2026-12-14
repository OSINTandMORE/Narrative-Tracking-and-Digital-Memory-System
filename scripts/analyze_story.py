#!/usr/bin/env python3
"""Turn plain-text story notes into chained snapshot records and a summary report."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def split_entries(raw_text: str) -> list[str]:
    """Split input text on '---' separators or blank lines."""
    normalized = raw_text.replace("\r\n", "\n").strip()
    if not normalized:
        return []

    if re.search(r"(?m)^---\s*$", normalized):
        chunks = re.split(r"(?m)^---\s*$", normalized)
    else:
        chunks = re.split(r"\n\s*\n+", normalized)

    return [chunk.strip() for chunk in chunks if chunk.strip()]


def infer_stance(text: str) -> str:
    lowered = text.lower()
    if any(word in lowered for word in ("alleged", "unconfirmed", "rumor", "claim", "unnamed")):
        return "Firm / Accusatory"
    if any(word in lowered for word in ("walk back", "retracted", "corrected", "walked back", "revised")):
        return "Walk-Back / Correction"
    if any(word in lowered for word in ("reportedly", "may", "might", "unclear", "qualified", "disputed")):
        return "Hedged / Qualified"
    return "Neutral / Fact Update"


def infer_shift_polarity(index: int, text: str) -> str:
    if index == 0:
        return "baseline_initial_claim"
    lowered = text.lower()
    if any(word in lowered for word in ("walk back", "retracted", "corrected", "walked back", "reversed")):
        return "walk_back"
    if any(word in lowered for word in ("may", "might", "unclear", "less certain", "qualified")):
        return "softened_or_qualified"
    if any(word in lowered for word in ("confirmed", "court", "official", "document", "filing")):
        return "hardened_or_verified"
    return "continued_coverage"


def infer_evidence_tier(text: str) -> str:
    lowered = text.lower()
    if any(word in lowered for word in ("court", "filing", "indictment", "official", "record", "transcript")):
        return "Tier 3"
    if any(word in lowered for word in ("confirmed", "statement", "corroborated", "document")):
        return "Tier 2"
    return "Tier 1"


def build_snapshots(
    entries: list[str],
    cohort_id: str,
    claim_id: str,
    network: str,
    sub_outlet_desk: str,
    source_role: str,
    archive_url: str,
) -> list[dict[str, Any]]:
    snapshots: list[dict[str, Any]] = []
    previous_id: str | None = None
    now_iso = datetime.now(timezone.utc).isoformat()

    for idx, entry in enumerate(entries, start=1):
        snap_id = f"snap_{cohort_id}_{idx:03d}"
        stance = infer_stance(entry)
        shift = infer_shift_polarity(idx - 1, entry)
        tier = infer_evidence_tier(entry)
        digest = sha256_text(entry)

        record: dict[str, Any] = {
            "snapshot_id": snap_id,
            "event_cohort_id": cohort_id,
            "claim_id": claim_id,
            "captured_at": now_iso,
            "network": network,
            "sub_outlet_desk": sub_outlet_desk,
            "source_role": source_role,
            "stance_tag": stance,
            "evidence_tier": tier,
            "shift_polarity": shift,
            "supersedes_snapshot_id": previous_id,
            "archive_url": archive_url,
            "text_sha256": digest,
            "text": entry,
        }
        snapshots.append(record)
        previous_id = snap_id

    return snapshots


def format_report(snapshots: list[dict[str, Any]]) -> str:
    if not snapshots:
        return "No story entries found."

    stance_counts = Counter(s["stance_tag"] for s in snapshots)
    shift_counts = Counter(s["shift_polarity"] for s in snapshots)
    tier_counts = Counter(s["evidence_tier"] for s in snapshots)

    lines: list[str] = []
    lines.append(f"Cohort: {snapshots[0]['event_cohort_id']} | Claim: {snapshots[0]['claim_id']}")
    lines.append(f"Total Snapshots: {len(snapshots)}")
    lines.append("")
    lines.append("Timeline:")
    for snap in snapshots:
        parent = snap["supersedes_snapshot_id"] or "NONE (initial)"
        preview = " ".join(snap["text"].split())
        if len(preview) > 90:
            preview = preview[:87] + "..."
        lines.append(
            f"  - [{snap['snapshot_id']}] {snap['stance_tag']} | {snap['shift_polarity']} | "
            f"{snap['evidence_tier']} | supersedes={parent} | sha256={snap['text_sha256'][:12]}..."
        )
        lines.append(f"    \"{preview}\"")

    lines.append("")
    lines.append("Metrics Breakdown:")
    lines.append(f"  Stances: {dict(stance_counts)}")
    lines.append(f"  Shifts:  {dict(shift_counts)}")
    lines.append(f"  Tiers:   {dict(tier_counts)}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Analyze plain-text story entries into linked snapshot records and a report."
    )
    parser.add_argument(
        "input_file",
        nargs="?",
        help="Path to a plain-text story file (reads stdin if omitted).",
    )
    parser.add_argument("--cohort-id", default="cohort_story_001", help="Event cohort identifier.")
    parser.add_argument("--claim-id", default="claim_story_001", help="Claim identifier.")
    parser.add_argument("--network", default="Story Intake", help="Outlet or network label.")
    parser.add_argument("--sub-outlet-desk", default="General Desk", help="Sub-outlet or desk label.")
    parser.add_argument("--source-role", default="publisher", help="Source role label.")
    parser.add_argument("--archive-url", default="https://example.org/story", help="Archive reference URL.")
    parser.add_argument("--output", help="Optional path to write generated snapshot JSON.")
    args = parser.parse_args(argv)

    if args.input_file:
        raw_text = Path(args.input_file).read_text(encoding="utf-8")
    else:
        if sys.stdin.isatty():
            print("Provide a story file path or pipe story text via stdin.", file=sys.stderr)
            return 1
        raw_text = sys.stdin.read()

    entries = split_entries(raw_text)
    if not entries:
        print("No non-empty story entries found in input.", file=sys.stderr)
        return 1

    snapshots = build_snapshots(
        entries=entries,
        cohort_id=args.cohort_id,
        claim_id=args.claim_id,
        network=args.network,
        sub_outlet_desk=args.sub_outlet_desk,
        source_role=args.source_role,
        archive_url=args.archive_url,
    )

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(snapshots, indent=2) + "\n", encoding="utf-8")

    print(format_report(snapshots))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
