#!/usr/bin/env python3
"""Validate V8 SnapshotNode JSON fixture files against ARCHITECTURE.md rules."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

ALLOWED_SOURCE_ROLES = {
    "publisher",
    "primary_actor",
    "official_agency",
    "social_amplifier",
}

ALLOWED_STANCE_TAGS = {
    "Firm / Accusatory",
    "Hedged / Qualified",
    "Neutral / Fact-Update",
    "Silent Edit / Quiet Pivot",
    "Walked Back / Exonerating / Unrelated",
}

ALLOWED_EVIDENCE_TIERS = {
    "Tier 1",
    "Tier 2",
    "Tier 3",
    "Tier 4",
}

ALLOWED_SHIFT_POLARITIES = {
    "baseline_initial_claim",
    "negative_alarm_escalation",
    "accountability_deficit",
    "neutral_qualified_hedged",
    "positive_verified_deescalation",
}

ALLOWED_BADGE_COLORS = {
    "red",
    "amber",
    "gray",
    "green",
}

ALLOWED_AVAILABILITY_STATUSES = {
    "live",
    "edited_with_note",
    "silent_edit",
    "retracted_by_author",
    "platform_throttled",
    "platform_removed",
}

SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


def is_non_empty_str(val: Any) -> bool:
    return isinstance(val, str) and bool(val.strip())


def is_valid_iso8601_utc(val: Any) -> bool:
    if not isinstance(val, str):
        return False
    # Require explicit timezone (Z or +/-HH:MM) so naive timestamps don't slip through
    if not (val.endswith("Z") or re.search(r"[+-]\d{2}:\d{2}$", val)):
        return False
    try:
        datetime.fromisoformat(val)
        return True
    except ValueError:
        return False


def validate_node(node: Any, index: int, known_ids: set[str], allow_placeholders: bool) -> list[str]:
    errors: list[str] = []
    prefix = f"item[{index}]"

    if not isinstance(node, dict):
        return [f"{prefix}: expected JSON object, got {type(node).__name__}"]

    snap_id = node.get("snapshot_id")
    if not is_non_empty_str(snap_id):
        errors.append(f"{prefix}.snapshot_id: must be a non-empty string")
    elif snap_id in known_ids:
        errors.append(f"{prefix}.snapshot_id: duplicate id '{snap_id}'")
    else:
        known_ids.add(snap_id)

    for req_field in ("event_cohort_id", "claim_id"):
        if not is_non_empty_str(node.get(req_field)):
            errors.append(f"{prefix}.{req_field}: must be a non-empty string")

    ts = node.get("timestamp_utc")
    if not is_valid_iso8601_utc(ts):
        errors.append(f"{prefix}.timestamp_utc: must be a valid ISO-8601 UTC/offset timestamp, got {ts!r}")

    # outlet_metadata
    meta = node.get("outlet_metadata")
    if not isinstance(meta, dict):
        errors.append(f"{prefix}.outlet_metadata: must be an object")
    else:
        for f in ("network", "sub_outlet_desk"):
            if not is_non_empty_str(meta.get(f)):
                errors.append(f"{prefix}.outlet_metadata.{f}: must be a non-empty string")
        role = meta.get("source_role")
        if role not in ALLOWED_SOURCE_ROLES:
            errors.append(f"{prefix}.outlet_metadata.source_role: invalid value {role!r}")

    # classification
    cls = node.get("classification")
    if not isinstance(cls, dict):
        errors.append(f"{prefix}.classification: must be an object")
    else:
        stance = cls.get("stance_tag")
        if stance not in ALLOWED_STANCE_TAGS:
            errors.append(f"{prefix}.classification.stance_tag: invalid value {stance!r}")
        tier = cls.get("evidence_tier")
        if tier not in ALLOWED_EVIDENCE_TIERS:
            errors.append(f"{prefix}.classification.evidence_tier: invalid value {tier!r}")
        polarity = cls.get("shift_polarity")
        if polarity not in ALLOWED_SHIFT_POLARITIES:
            errors.append(f"{prefix}.classification.shift_polarity: invalid value {polarity!r}")
        badge = cls.get("badge_color")
        if badge not in ALLOWED_BADGE_COLORS:
            errors.append(f"{prefix}.classification.badge_color: invalid value {badge!r}")

    # availability_status
    avail = node.get("availability_status")
    if avail not in ALLOWED_AVAILABILITY_STATUSES:
        errors.append(f"{prefix}.availability_status: invalid value {avail!r}")

    # supersedes_snapshot_id
    supersedes = node.get("supersedes_snapshot_id")
    if supersedes is not None and not is_non_empty_str(supersedes):
        errors.append(f"{prefix}.supersedes_snapshot_id: must be null or a non-empty string")

    # Optional reach_proxies
    if "reach_proxies" in node and node["reach_proxies"] is not None:
        reach = node["reach_proxies"]
        if not isinstance(reach, dict):
            errors.append(f"{prefix}.reach_proxies: must be an object")
        else:
            if "placement" in reach and reach["placement"] is not None and not is_non_empty_str(reach["placement"]):
                errors.append(f"{prefix}.reach_proxies.placement: must be a non-empty string")
            if "engagement_velocity_1h" in reach and reach["engagement_velocity_1h"] is not None:
                vel = reach["engagement_velocity_1h"]
                if isinstance(vel, bool) or not isinstance(vel, (int, float)) or vel < 0:
                    errors.append(f"{prefix}.reach_proxies.engagement_velocity_1h: must be a non-negative number")

    # Optional diff_metadata
    if "diff_metadata" in node and node["diff_metadata"] is not None:
        diff = node["diff_metadata"]
        if not isinstance(diff, dict):
            errors.append(f"{prefix}.diff_metadata: must be an object")
        else:
            for b_field in ("headline_changed", "body_changed", "correction_note_present"):
                if b_field in diff and not isinstance(diff[b_field], bool):
                    errors.append(f"{prefix}.diff_metadata.{b_field}: must be a boolean")

    # receipts
    receipts = node.get("receipts")
    if not isinstance(receipts, dict):
        errors.append(f"{prefix}.receipts: must be an object")
    else:
        sha = receipts.get("sha256")
        if not isinstance(sha, str) or not sha.strip():
            errors.append(f"{prefix}.receipts.sha256: must be a non-empty string")
        elif sha.startswith("PLACEHOLDER_"):
            if not allow_placeholders:
                errors.append(f"{prefix}.receipts.sha256: placeholder value '{sha}' not allowed")
        elif not SHA256_RE.match(sha.lower()):
            errors.append(f"{prefix}.receipts.sha256: must be a 64-character hex string or PLACEHOLDER_*")

        arch_url = receipts.get("archive_url")
        if not is_non_empty_str(arch_url):
            errors.append(f"{prefix}.receipts.archive_url: must be a non-empty string")
        elif arch_url.startswith("PLACEHOLDER_") and not allow_placeholders:
            errors.append(f"{prefix}.receipts.archive_url: placeholder value '{arch_url}' not allowed")

        if "ipfs_cid" in receipts and receipts["ipfs_cid"] is not None and not is_non_empty_str(receipts["ipfs_cid"]):
            errors.append(f"{prefix}.receipts.ipfs_cid: must be null or a non-empty string")

    return errors


def validate_file(path: Path, allow_placeholders: bool) -> list[str]:
    try:
        raw_text = path.read_text(encoding="utf-8")
        data = json.loads(raw_text)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return [f"{path}: failed to parse JSON ({exc})"]

    if not isinstance(data, list) or len(data) == 0:
        return [f"{path}: top-level value must be a non-empty JSON array of SnapshotNode objects"]

    known_ids: set[str] = set()
    file_errors: list[str] = []
    for idx, item in enumerate(data):
        for err in validate_node(item, idx, known_ids, allow_placeholders):
            file_errors.append(f"{path}: {err}")

    # Verify supersedes_snapshot_id references point to an earlier snapshot in the file
    for idx, item in enumerate(data):
        if isinstance(item, dict):
            prev_id = item.get("supersedes_snapshot_id")
            if isinstance(prev_id, str) and prev_id not in known_ids:
                file_errors.append(
                    f"{path}: item[{idx}].supersedes_snapshot_id '{prev_id}' not found in file"
                )

    return file_errors


def discover_targets(inputs: list[str]) -> list[Path]:
    targets: list[Path] = []
    for raw in inputs:
        p = Path(raw)
        if p.is_dir():
            targets.extend(sorted(p.rglob("*.json")))
        else:
            targets.append(p)
    return targets


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate V8 SnapshotNode JSON files against ARCHITECTURE.md schema rules."
    )
    parser.add_argument(
        "paths",
        nargs="*",
        default=["examples"],
        help="JSON files or directories to validate (default: examples)",
    )
    parser.add_argument(
        "--strict-receipts",
        action="store_true",
        help="Reject PLACEHOLDER_* values in receipts.sha256 and receipts.archive_url",
    )
    args = parser.parse_args(argv)

    targets = discover_targets(args.paths)
    if not targets:
        print("No JSON files found to validate.", file=sys.stderr)
        return 1

    allow_placeholders = not args.strict_receipts
    total_errors = 0

    for target in targets:
        if not target.exists():
            print(f"ERROR: {target}: file does not exist", file=sys.stderr)
            total_errors += 1
            continue

        errs = validate_file(target, allow_placeholders=allow_placeholders)
        if errs:
            for e in errs:
                print(f"ERROR: {e}", file=sys.stderr)
            total_errors += len(errs)
        else:
            print(f"OK: {target}")

    if total_errors:
        print(f"\nValidation failed with {total_errors} error(s).", file=sys.stderr)
        return 1

    print(f"\nValidated {len(targets)} file(s) successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
