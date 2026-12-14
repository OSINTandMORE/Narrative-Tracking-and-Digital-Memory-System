#!/usr/bin/env python3
"""Search and filter snapshot records across JSON files using only the standard library."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def extract_records(data: Any) -> list[dict[str, Any]]:
    """Extract snapshot dicts from a list or common wrapper object."""
    if isinstance(data, list):
        return [item for item in data if isinstance(item, dict)]
    if isinstance(data, dict):
        for key in ("snapshots", "records", "nodes", "items"):
            value = data.get(key)
            if isinstance(value, list):
                return [item for item in value if isinstance(item, dict)]
    return []


def collect_json_files(target: Path) -> list[Path]:
    """Return sorted JSON files from a file path or directory."""
    if not target.exists():
        return []
    if target.is_file():
        return [target] if target.suffix.lower() == ".json" else []
    return sorted(p for p in target.rglob("*.json") if p.is_file())


def load_snapshots_with_context(files: list[Path]) -> list[tuple[str, dict[str, Any]]]:
    """Load all snapshots along with their source file path."""
    loaded: list[tuple[str, dict[str, Any]]] = []
    for path in files:
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"Warning: skipping {path} ({exc})", file=sys.stderr)
            continue
        for record in extract_records(raw):
            loaded.append((str(path), record))
    return loaded


def get_text_blob(record: dict[str, Any]) -> str:
    """Gather searchable text fields from a snapshot record."""
    parts: list[str] = []
    for field in (
        "text",
        "summary",
        "headline",
        "title",
        "claim_id",
        "event_cohort_id",
        "network",
        "sub_outlet_desk",
        "stance_tag",
        "shift_polarity",
        "evidence_tier",
        "snapshot_id",
        "supersedes_snapshot_id",
        "archive_url",
        "text_sha256",
    ):
        val = record.get(field)
        if isinstance(val, str) and val.strip():
            parts.append(val)
    return "\n".join(parts)


def matches_filters(
    record: dict[str, Any],
    query: str | None,
    stance: str | None,
    shift: str | None,
    tier: str | None,
    cohort: str | None,
    claim: str | None,
) -> bool:
    """Return True if a snapshot record matches all active filters."""
    if query:
        q = query.lower()
        if q not in get_text_blob(record).lower():
            return False

    if stance:
        actual = str(record.get("stance_tag", "")).lower()
        if stance.lower() not in actual:
            return False

    if shift:
        actual = str(record.get("shift_polarity", "")).lower()
        if shift.lower() not in actual:
            return False

    if tier:
        actual = str(record.get("evidence_tier", "")).lower()
        if tier.lower() != actual:
            return False

    if cohort:
        actual = str(record.get("event_cohort_id", "")).lower()
        if cohort.lower() not in actual:
            return False

    if claim:
        actual = str(record.get("claim_id", "")).lower()
        if claim.lower() not in actual:
            return False

    return True


def format_match(
    source_file: str,
    record: dict[str, Any],
    by_id: dict[str, dict[str, Any]],
    show_parent: bool,
    limit: int | None,
) -> str:
    """Format a single matching snapshot for readable terminal output."""
    snap_id = str(record.get("snapshot_id", "unknown_id"))
    cohort = str(record.get("event_cohort_id", "unknown_cohort"))
    claim = str(record.get("claim_id", "unknown_claim"))
    stance = str(record.get("stance_tag", "n/a"))
    shift = str(record.get("shift_polarity", "n/a"))
    tier = str(record.get("evidence_tier", "n/a"))
    parent_id = record.get("supersedes_snapshot_id")

    raw_text = record.get("text") or record.get("summary") or record.get("headline") or ""
    snippet = " ".join(str(raw_text).split())
    if limit is not None and len(snippet) > limit:
        snippet = snippet[: max(0, limit - 3)] + "..."

    lines = [
        f"[{snap_id}] ({source_file})",
        f"  Cohort: {cohort} | Claim: {claim}",
        f"  Stance: {stance} | Shift: {shift} | Tier: {tier} | Supersedes: {parent_id or 'NONE'}",
    ]
    if snippet:
        lines.append(f"  Text: \"{snippet}\"")

    if show_parent and isinstance(parent_id, str) and parent_id in by_id:
        parent = by_id[parent_id]
        parent_text = " ".join(
            str(parent.get("text") or parent.get("summary") or parent.get("headline") or "").split()
        )
        if limit is not None and len(parent_text) > limit:
            parent_text = parent_text[: max(0, limit - 3)] + "..."
        lines.append(
            f"  Prior [{parent_id}] ({parent.get('stance_tag', 'n/a')}): \"{parent_text}\""
        )

    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Search snapshot JSON files by keyword, stance, shift, tier, cohort, or claim."
    )
    parser.add_argument(
        "target",
        nargs="?",
        default="examples",
        help="Path to a snapshot JSON file or directory (default: examples).",
    )
    parser.add_argument("-q", "--query", help="Case-insensitive keyword or phrase to search for.")
    parser.add_argument("--stance", help="Filter by stance_tag (substring match).")
    parser.add_argument("--shift", help="Filter by shift_polarity (substring match).")
    parser.add_argument("--tier", help="Filter by evidence_tier (exact case-insensitive match, e.g. Tier 3).")
    parser.add_argument("--cohort", help="Filter by event_cohort_id (substring match).")
    parser.add_argument("--claim", help="Filter by claim_id (substring match).")
    parser.add_argument(
        "--show-parent",
        action="store_true",
        help="Include the preceding snapshot referenced by supersedes_snapshot_id when available.",
    )
    parser.add_argument(
        "--max-chars",
        type=int,
        default=140,
        help="Maximum text snippet length per result (use 0 for no truncation; default: 140).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print matching snapshot records as JSON instead of formatted text.",
    )
    args = parser.parse_args(argv)

    target_path = Path(args.target)
    files = collect_json_files(target_path)
    if not files:
        print(f"No JSON snapshot files found at: {target_path}", file=sys.stderr)
        return 1

    loaded = load_snapshots_with_context(files)
    by_id: dict[str, dict[str, Any]] = {}
    for _, rec in loaded:
        sid = rec.get("snapshot_id")
        if isinstance(sid, str) and sid:
            by_id[sid] = rec

    matches = [
        (src, rec)
        for src, rec in loaded
        if matches_filters(
            record=rec,
            query=args.query,
            stance=args.stance,
            shift=args.shift,
            tier=args.tier,
            cohort=args.cohort,
            claim=args.claim,
        )
    ]

    if args.json:
        payload = [{"source_file": src, "snapshot": rec} for src, rec in matches]
        print(json.dumps(payload, indent=2))
        return 0

    print(f"Scanned {len(loaded)} snapshot(s) across {len(files)} file(s) -> {len(matches)} match(es).")
    if not matches:
        return 0

    snippet_limit = None if args.max_chars == 0 else args.max_chars
    for src, rec in matches:
        print("")
        print(format_match(src, rec, by_id, show_parent=args.show_parent, limit=snippet_limit))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
