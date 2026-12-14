# How It Works in Plain English

News stories, headlines, and public claims rarely stay frozen in time. A report might start with firm language based on early details, get qualified or edited later, or shift direction as new records emerge. This repository gives you a structured way to capture those moments, check that your records follow consistent rules, search across what you've captured, and summarize how a story moves over time.

## The Big Picture

Instead of relying on memory or scattered notes, the project tracks a story as a sequence of **snapshots**:

1. **Capture a moment (`SnapshotNode` or `analyze_story.py`):** Each record represents one point-in-time capture of how a claim or story looked—when it happened, who or what outlet was involved, how firm or qualified the wording was, what kind of backing it had, and a fingerprint (`SHA-256` hash) of the captured text. You can build single records with `create_snapshot.py` or turn multi-step raw story notes into a linked sequence with `analyze_story.py`.
2. **Link the chain (`supersedes_snapshot_id`):** When a newer capture updates, qualifies, or follows an earlier one in the same thread, it points back to the earlier snapshot so you can see the timeline rather than isolated fragments.
3. **Group related records (`event_cohort_id` and `claim_id`):** Snapshots sharing a claim or event group can be examined together so you can see patterns across a whole story arc.
4. **Check the rules automatically (`validate_snapshots.py`):** Before trusting any snapshot data, a validator checks that required fields are present, allowed labels/categories match expected values, timestamps are valid, and lineage links make sense.
5. **Search and filter records (`search_snapshots.py`):** Instead of reading every JSON file by hand, you can query snapshots by keyword, stance, shift polarity, evidence tier, cohort, or claim—and optionally pull up the preceding snapshot for context.
6. **Summarize patterns (`build_metrics.py`):** Once records pass validation, the metrics script tallies counts and breakdowns—such as stance shifts, evidence tiers, source roles, and edits—so you get an overview instead of reading raw JSON line by line.

## Everyday Translation of Key Terms

- **Snapshot (`SnapshotNode`):** One dated "frame" of how a claim was framed or reported at a specific time.
- **Supersedes (`supersedes_snapshot_id`):** "This newer record comes after—and updates or follows—that earlier record."
- **Claim & Cohort (`claim_id`, `event_cohort_id`):** The specific assertion being tracked and the broader story or event bucket it belongs to.
- **Stance & Shift (`stance_tag`, `shift_polarity`):** Whether the framing reads as firm/accusatory, hedged/qualified, neutral/fact-update, or a quiet change/walk-back compared to earlier framing.
- **Evidence Tier (`evidence_tier`):** A rough label for how strong or official the backing is (for example, early/unverified claims versus official/court records).
- **Receipt / Fingerprint (`sha256`, `archive_url`):** A unique digital hash of the captured text plus an archive reference so you can verify what was recorded.

## What Each Script and Folder Does

- **`examples/`:** Sample story datasets (such as `hb_laptop_snapshots.json` and `sd_hush_money_snapshots.json`) used to test and demonstrate the pipeline.
- **`scripts/create_snapshot.py`:** Turns raw text or a file into a properly shaped snapshot record with a real `SHA-256` hash.
- **`scripts/analyze_story.py`:** Acts as a story-to-ledger translator—splitting multi-stage plain-text notes, generating `SHA-256` hashes, inferring stance/shift/evidence tiers, chaining `supersedes_snapshot_id` links, and printing a summary report (with optional JSON export).
- **`scripts/validate_snapshots.py`:** Audits JSON snapshot files against the project's structure and category rules.
- **`scripts/search_snapshots.py`:** Searches across JSON snapshot files by keyword, stance, shift, tier, cohort, or claim, with optional parent snapshot context (`--show-parent`) or JSON output (`--json`).
- **`scripts/build_metrics.py`:** Computes summary counts and cohort metrics across snapshot fixtures.
- **`.github/workflows/validate.yml`:** Runs validation and metrics automatically on GitHub whenever changes are pushed or a pull request is opened.

## Why It's Built This Way

Everything uses plain JSON and Python's standard library—no heavy external packages or complicated databases required. That keeps the logic transparent, easy to inspect on any device, and automatically tested on every commit.
