#!/usr/bin/env python3
"""Create a V8 SnapshotNode JSON record with a real SHA-256 hash of source text."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ALLOWED_SOURCE_ROLES = [
    "publisher",
    "primary_actor",
    "official_agency",
    "social_amplifier",
]

ALLOWED_STANCE_TAGS = [
    "Firm / Accusatory",
    "Hedged / Qualified",
    "Neutral / Fact-Update",
    "Silent Edit / Quiet Pivot",
    "Walked Back / Exonerating / Unrelated",
]

ALLOWED_EVIDENCE_TIERS = [
    "Tier 1",
    "Tier 2",
    "Tier 3",
    "Tier 4",
]

ALLOWED_SHIFT_POLARITIES = [
    "baseline_initial_claim",
    "negative_alarm_escalation",
    "accountability_deficit",
    "neutral_qualified_hedged",
    "positive_verified_deescalation",
]

ALLOWED_BADGE_COLORS = [
    "red",
    "amber",
    "gray",
    "green",
]

ALLOWED_AVAILABILITY_STATUSES = [
    "live",
    "edited_with_note",
    "silent_edit",
    "retracted_by_author",
    "platform_throttled",
    "platform_removed",
]


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_payload(text_arg: str | None, file_arg: str | None) -> bytes:
    if text_arg is not None:
        return text_arg.encode("utf-8")
    if file_arg is not None:
        return Path(file_arg).read_bytes()
    if not sys.stdin.isatty():
        data = sys.stdin.buffer.read()
        if data:
            return data
    raise ValueError("Provide --text, --file, or pipe content via stdin to hash.")


def build_snapshot_node(args: argparse.Namespace, sha256_hex: str) -> dict[str, Any]:
    timestamp = args.timestamp_utc or utc_now_iso()

    reach_proxies: dict[str, Any] = {}
    if args.placement:
        reach_proxies["placement"] = args.placement
    if args.engagement_velocity_1h is not None:
        reach_proxies["engagement_velocity_1h"] = args.engagement_velocity_1h

    node: dict[str, Any] = {
        "snapshot_id": args.snapshot_id,
        "event_cohort_id": args.event_cohort_id,
        "claim_id": args.claim_id,
        "timestamp_utc": timestamp,
        "outlet_metadata": {
            "network": args.network,
            "sub_outlet_desk": args.sub_outlet_desk,
            "source_role": args.source_role,
        },
        "classification": {
            "stance_tag": args.stance_tag,
            "evidence_tier": args.evidence_tier,
            "shift_polarity": args.shift_polarity,
            "badge_color": args.badge_color,
        },
        "availability_status": args.availability_status,
        "supersedes_snapshot_id": args.supersedes_snapshot_id or None,
        "diff_metadata": {
            "headline_changed": args.headline_changed,
            "body_changed": args.body_changed,
            "correction_note_present": args.correction_note_present,
        },
        "receipts": {
            "sha256": sha256_hex,
            "archive_url": args.archive_url,
            "ipfs_cid": args.ipfs_cid or None,
        },
    }

    if reach_proxies:
        node["reach_proxies"] = reach_proxies

    return node


def save_node_to_json(node: dict[str, Any], out_path: Path, append: bool) -> None:
    if append and out_path.exists():
        existing = json.loads(out_path.read_text(encoding="utf-8"))
        if not isinstance(existing, list):
            raise ValueError(f"{out_path}: existing JSON must be a list to append")
        existing.append(node)
        out_path.write_text(json.dumps(existing, indent=2) + "\n", encoding="utf-8")
    else:
        out_path.write_text(json.dumps([node], indent=2) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate a V8 SnapshotNode JSON object with a SHA-256 digest."
    )
    parser.add_argument("--text", help="Raw text or excerpt to hash with SHA-256")
    parser.add_argument("--file", help="Path to a local file whose bytes will be hashed")
    parser.add_argument("--snapshot-id", required=True, help="Unique snapshot identifier")
    parser.add_argument("--event-cohort-id", required=True, help="Event cohort identifier")
    parser.add_argument("--claim-id", required=True, help="Claim identifier")
    parser.add_argument("--timestamp-utc", help="ISO-8601 UTC timestamp (defaults to now)")
    parser.add_argument("--network", required=True, help="Outlet or source network name")
    parser.add_argument("--sub-outlet-desk", required=True, help="Sub-outlet or desk label")
    parser.add_argument("--source-role", required=True, choices=ALLOWED_SOURCE_ROLES)
    parser.add_argument("--stance-tag", required=True, choices=ALLOWED_STANCE_TAGS)
    parser.add_argument("--evidence-tier", required=True, choices=ALLOWED_EVIDENCE_TIERS)
    parser.add_argument("--shift-polarity", required=True, choices=ALLOWED_SHIFT_POLARITIES)
    parser.add_argument("--badge-color", required=True, choices=ALLOWED_BADGE_COLORS)
    parser.add_argument(
        "--availability-status",
        default="live",
        choices=ALLOWED_AVAILABILITY_STATUSES,
    )
    parser.add_argument("--supersedes-snapshot-id", help="Prior snapshot_id superseded by this node")
    parser.add_argument("--placement", help="Optional reach_proxies.placement label")
    parser.add_argument(
        "--engagement-velocity-1h",
        type=float,
        help="Optional reach_proxies.engagement_velocity_1h value",
    )
    parser.add_argument("--headline-changed", action="store_true")
    parser.add_argument("--body-changed", action="store_true")
    parser.add_argument("--correction-note-present", action="store_true")
    parser.add_argument("--archive-url", required=True, help="Archive URL or PLACEHOLDER_* tag")
    parser.add_argument("--ipfs-cid", help="Optional IPFS CID")
    parser.add_argument("--output", help="Optional JSON file path to write or append")
    parser.add_argument(
        "--append",
        action="store_true",
        help="Append node to existing JSON array at --output",
    )

    args = parser.parse_args(argv)

    try:
        payload = read_payload(args.text, args.file)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    sha256_hex = hashlib.sha256(payload).hexdigest()
    node = build_snapshot_node(args, sha256_hex)

    if args.output:
        out_path = Path(args.output)
        try:
            save_node_to_json(node, out_path, append=args.append)
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            print(f"ERROR writing {out_path}: {exc}", file=sys.stderr)
            return 1
        print(f"Wrote snapshot '{node['snapshot_id']}' (sha256={sha256_hex[:12]}...) to {out_path}")
    else:
        print(json.dumps([node], indent=2))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
