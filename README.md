# Narrative-Tracking and Digital Memory System (V8)

A lightweight, standard-library Python toolkit and GitHub Actions workflow for capturing, linking, validating, searching, and summarizing narrative snapshots over time using plain JSON and `SHA-256` hashes.

---

## Key Features

* **Time-Indexed Snapshot Chains:** Track claims and story updates as linked records (`supersedes_snapshot_id`) grouped by `event_cohort_id` and `claim_id`.
* **Cryptographic & Archival Receipts:** Hash captured text with `SHA-256` alongside archive references and availability states.
* **Single-Record & Story-to-Ledger Intake:** Create individual snapshot records (`create_snapshot.py`) or parse multi-stage raw story notes into linked entries with auto-inferred stance, shift, and evidence tags (`analyze_story.py`).
* **Schema & Lineage Validation:** Check required fields, allowed values, timestamps, and lineage links (`validate_snapshots.py`) automatically on pushes and pull requests via `.github/workflows/validate.yml`.
* **Search & Cohort Metrics:** Filter snapshots across JSON files (`search_snapshots.py`) and compute summary counts and breakdowns (`build_metrics.py`).

---

## Repository Structure

* **`examples/`:** Sample snapshot fixtures (`hb_laptop_snapshots.json`, `sd_hush_money_snapshots.json`, and cohort outputs such as `nj_drones_snapshots.json`).
* **`scripts/create_snapshot.py`:** Builds a snapshot record with a `SHA-256` hash from raw text or a file.
* **`scripts/analyze_story.py`:** Splits multi-stage story notes, calculates `SHA-256` hashes, infers stance, shift, and evidence tiers, chains `supersedes_snapshot_id` links chronologically, and prints a summary report (with optional JSON export).
* **`scripts/validate_snapshots.py`:** Validates JSON snapshot files against structure rules, allowed categories, timestamps, and lineage references.
* **`scripts/search_snapshots.py`:** Searches snapshot JSON files by keyword, stance, shift, tier, cohort, or claim, with optional parent snapshot context (`--show-parent`) and JSON output (`--json`).
* **`scripts/build_metrics.py`:** Computes cohort counts and breakdowns across snapshot datasets after validation.
* **`.github/workflows/validate.yml`:** Runs automated CI validation and metrics checks on pushes and pull requests.
* **`ARCHITECTURE.md`:** System principles, pipeline stages, snapshot schema, taxonomies, metrics, and script mapping.
* **`HOW_IT_WORKS.md`:** Plain-English walkthrough of the snapshot model, key terms, and scripts.
* **`EXAMPLE.md`:** Multi-outlet walkthrough tracking the 2024 New Jersey drone sightings with a divergence matrix, shift badges, and text diff.

---

## Quick Start

### 1. Capture or Analyze Story Notes
```bash
python scripts/create_snapshot.py --help
python scripts/analyze_story.py nj_drones_notes.txt --cohort-id nj_drones_2024 --output examples/nj_drones_snapshots.json
```

### 2. Validate & Build Metrics
```bash
python scripts/validate_snapshots.py
python scripts/build_metrics.py
```

### 3. Search Snapshots
```bash
python scripts/search_snapshots.py --query "mothership" --show-parent
```

---

## Documentation Guide

* **Start here for plain-English concepts:** [`HOW_IT_WORKS.md`](HOW_IT_WORKS.md)
* **See a full multi-outlet example:** [`EXAMPLE.md`](EXAMPLE.md)
* **Inspect the full system design & schema:** [`ARCHITECTURE.md`](ARCHITECTURE.md)
