# System Architecture: Narrative-Tracking and Digital Memory System (V8)

> [!NOTE]
> **Architectural Overview:** V8 treats media coverage as a **time-indexed, cryptographically verifiable graph** rather than a static snapshot. Every claim, headline edit, sub-outlet divergence, platform intervention, and primary-record resolution is captured as an immutable node linked across time.

---

## 1. Core Architectural Principles

1. **Sub-Outlet Segmentation:** Outlets are never scored as monoliths. Every captured item is tagged by its operational arm and desk (such as `Breaking News / Live Desks & Wires`, `Primetime & Cable Opinion / Commentary Shows`, `Investigative / Long-Form / Beat Reporting`, or `Digital Headlines, Social Clips & Push Alerts`) so high-accuracy beat reporting does not mask high-drift breaking packaging.
2. **Epistemic Lineage Over Consensus:** Claims are weighted by the verifiability of their underlying evidence (`Tier 1` through `Tier 4`), not by how many outlets repeat a framing.
3. **Reach Asymmetry Tracking:** Early high-certainty or unverified framing is measured against later updates and corrections using placement proxies (`homepage_hero`, `push_alert`, `standard_feed`) and engagement velocity.
4. **Denominator Discipline:** All reliability and drift metrics are calculated strictly against bounded, closed event cohorts ($N$) and distinct `claim_id` tracks rather than cherry-picked examples.

---

## 2. Ingestion, Archiving, Validation & Query Pipeline

```text
[ Live Feed / URL / Broadcast Clip / Official Record / Raw Story Notes ]
                                │
                 ┌──────────────┴──────────────┐
                 ▼                             ▼
┌─────────────────────────────────┐ ┌──────────────────────────────┐
│  1a. Single-Record Capture      │ │  1b. Story-to-Ledger Intake  │
│      (create_snapshot.py)       │ │      (analyze_story.py)      │
│  Builds one snapshot record     │ │  Splits multi-stage text     │
│  with a SHA-256 hash            │ │  notes, infers tags & tiers, │
└────────────────┬────────────────┘ │  and chains chronology       │
                 │                  └──────────────┬───────────────┘
                 └──────────────┬────────────────┘
                                ▼
┌──────────────────────────────────────────────────────────────┐
│  2. Cryptographic Hashing & Lineage Chaining                 │ ──► Computes SHA-256 digest; links prior nodes
│                                                              │     via `supersedes_snapshot_id` & cohort/claim IDs
└──────────────────────────────┬───────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────┐
│  3. Schema & Lineage Validation (validate_snapshots.py)      │ ──► Checks required fields, allowed enums,
│     Enforced automatically by .github/workflows/validate.yml  │     timestamps, and lineage references
└──────────────────────────────┬───────────────────────────────┘
                               │
                 ┌─────────────┴───────────────┐
                 ▼                             ▼
┌─────────────────────────────────┐ ┌──────────────────────────────┐
│  4. Cohort Metrics Engine       │ │  5. Search & Inspection Layer│
│     (build_metrics.py)          │ │     (search_snapshots.py)    │
│  Tallies stance shifts, tiers,  │ │  Filters snapshots by query, │
│  source roles, and edit counts  │ │  stance, shift, tier, cohort │
└─────────────────────────────────┘ │  or claim (+ parent context) │
                                   └──────────────────────────────┘
```

---

## 3. Canonical Snapshot Record & Field Reference

```json
{
  "snapshot_id": "snap_2020_10_14_nyp_001",
  "event_cohort_id": "cohort_hb_laptop_2020",
  "claim_id": "claim_laptop_authenticity_and_emails",
  "timestamp_utc": "2020-10-14T09:00:00Z",
  "outlet_metadata": {
    "network": "New York Post",
    "sub_outlet_desk": "Investigative / News",
    "source_role": "publisher"
  },
  "classification": {
    "stance_tag": "Firm / Accusatory",
    "evidence_tier": "Tier 2",
    "shift_polarity": "alarm_escalation",
    "badge_color": "red"
  },
  "reach_proxies": {
    "placement": "homepage_hero",
    "engagement_velocity_1h": 14200
  },
  "availability_status": "platform_throttled",
  "supersedes_snapshot_id": null,
  "diff_metadata": {
    "headline_changed": false,
    "body_changed": false,
    "correction_note_present": false
  },
  "receipts": {
    "sha256": "PLACEHOLDER_SHA256_001",
    "archive_url": "PLACEHOLDER_ARCHIVE_URL_001",
    "ipfs_cid": null
  }
}
```

### Field Reference & Allowed Enums

| Field | Type | Description / Allowed Values |
| :--- | :--- | :--- |
| `snapshot_id` | `string` | Unique identifier for this captured state. |
| `event_cohort_id` | `string` | Bounded event cohort identifier defining the denominator ($N$). |
| `claim_id` | `string` | Granular claim or sub-claim identifier within the cohort so distinct sub-claims do not conflate evidence levels. |
| `timestamp_utc` | `ISO-8601` | Exact UTC capture or publication timestamp. |
| `outlet_metadata.network` | `string` | Parent outlet, platform, or official record source name. |
| `outlet_metadata.sub_outlet_desk` | `string` | Internal desk, beat, show, or format label. |
| `outlet_metadata.source_role` | `enum` | `publisher`, `primary_actor`, `official_agency`, `social_amplifier` |
| `classification.stance_tag` | `enum` | `Firm / Accusatory`, `Hedged / Qualified`, `Neutral / Fact-Update`, `Walked Back / Unrelated` |
| `classification.evidence_tier` | `enum` | `Tier 1`, `Tier 2`, `Tier 3`, `Tier 4` |
| `classification.shift_polarity` | `enum` | `alarm_escalation`, `qualified_hedged`, `silent_pivot`, `verified_de_escalation`, `baseline_initial_claim` |
| `classification.badge_color` | `enum` | `red`, `yellow`, `orange`, `brightgreen`, `amber`, `gray` |
| `availability_status` | `enum` | `live`, `edited_with_note`, `silent_edit`, `retracted_by_author`, `platform_throttled`, `platform_removed` |
| `supersedes_snapshot_id` | `string \| null` | Points to the prior `snapshot_id` in the same lineage chain (`null` for initial capture). |
| `reach_proxies` | `object` | Placement and engagement velocity indicators (`placement`, `engagement_velocity_1h`). |
| `diff_metadata` | `object` | Text/headline edit flags and `correction_note_present` boolean. |
| `receipts` | `object` | Cryptographic and archival identifiers (`sha256`, `archive_url`, `ipfs_cid`). |

---

## 4. Sub-Outlet, Stance, Evidence & Shift Taxonomy

### Internal Sub-Outlet Segmentation
* **Breaking News / Live Desks & Wires:** Fast-moving initial reporting as events unfold.
* **Primetime & Cable Opinion / Commentary Shows:** Host-driven framing, speculation, and moral or political emphasis.
* **Investigative / Long-Form / Beat Reporting:** Slower, source-heavy reporting, primary-document checks, and follow-ups.
* **Digital Headlines, Social Clips & Push Alerts:** High-velocity packaging optimized for clicks, shares, and immediate first impressions.

### Stance Categories
1. **`Firm / Accusatory`:** Strong initial certainty, blame, or causal attribution toward a person, group, or narrative ($X$).
2. **`Hedged / Qualified`:** Adds uncertainty, conditional caveats, or attribution as details develop.
3. **`Neutral / Fact-Update`:** Shifts toward verified facts, official findings, or procedural updates.
4. **`Walked Back / Unrelated`:** Explicitly revises earlier claims, clears $X$, or separates unrelated or unverified threads from the core claim.

### Four-Tier Evidence Scale
* **`Tier 1` — Unverified / Anonymous / Social Rumor:** Uncorroborated social posts, anonymous tips, or viral speculation.
* **`Tier 2` — Single / Interested Source:** Claims relying on one unverified source or a party with a direct stake.
* **`Tier 3` — Official / Preliminary Statement:** Early press briefings, preliminary agency statements, or initial filings subject to revision.
* **`Tier 4` — Verified Primary Record / Court / Data:** Authenticated documents, court records, forensic findings, or confirmed primary data.

### Shift Polarity & Badge Alignment (`EXAMPLE.md` & `HOW_IT_WORKS.md`)
* **`alarm_escalation` (`red`):** Increases threat or accusatory certainty on weak or preliminary evidence, or sensationalizes routine notices.
* **`qualified_hedged` (`yellow`):** Introduces official skepticism, attribution caveats, or in-body qualifications.
* **`silent_pivot` (`orange`):** Updates body text or framing without transparent correction framing or headline alignment.
* **`verified_de_escalation` (`brightgreen`):** Anchors coverage to `Tier 4` primary records, technical analysis, or formal findings.
* **`baseline_initial_claim` (`amber` or `gray`):** Initial baseline capture for a `claim_id` prior to subsequent shifts.

---

## 5. Longitudinal Reliability Metrics & Denominator Rules

All metrics are computed over closed, bounded event cohorts ($N$) and distinct `claim_id` tracks per network and sub-outlet desk:

* **Initial-to-Final Accuracy / Durability Rate:** Share of initial claims ($k / N$) whose core attribution holds up once `Tier 4` records settle.
* **Premature Certainty Rate:** Share of initial items ($k / N$) tagged `Firm / Accusatory` while evidence is still `Tier 1` or `Tier 2`.
* **Walk-Back & Silent-Pivot Rate:** Share of items ($k / N$) shifting away from initial framing toward `Walked Back / Unrelated` or `silent_pivot`.
* **Correction Transparency Score:** Ratio of material claim reversals accompanied by `diff_metadata.correction_note_present = true` vs. unnoted edits or silent pivots.
* **Early-to-Late Reach Ratio:** Comparison of `reach_proxies` during initial `Tier 1–2` framing against reach during later `Tier 4` corrections across bounded breaking or multi-year cohort windows.
* **Drift Velocity & Lag:** Median elapsed time between `Tier 4` primary record release (or official correction) and a sub-section's corresponding stance update.
* **Topic & Beat Variance:** Comparison of drift and durability rates across beats (such as breaking incidents, elections, legal/court proceedings, or policy/economic stories).

---

## 6. Auditability, Blindspots & Disputed-Label Rules

* **Unreported / Blindspot Tagging:** When a network or sub-section publishes zero items within a bounded `event_cohort_id`, it is logged as `Unreported / Blindspot` rather than counted as zero drift.
* **Primary-Actor vs. Outlet Separation:** Statements and reversals by principals or officials are tagged with `source_role: "primary_actor"` so official denials, recantations, or policy shifts are tracked separately from a newsroom's editorial drift rate.
* **Multi-Claim Separation & Claim Mutation:** Distinct factual propositions or exaggerated secondary claims within the same overarching story receive separate `claim_id` values so confirmation of one sub-claim never automatically validates an unverified sub-claim.
* **Disputed / Dual-Lens Mode:** On contested framing cases, nodes retain verbatim text diffs, timestamps, availability states, and cryptographic receipts alongside dual interpretive notes rather than forcing a single ideological verdict.

---

## 7. Script, Fixture & CI Pipeline Mapping

* **`scripts/create_snapshot.py`:** Turns raw text or a file into a snapshot record with a `SHA-256` digest.
* **`scripts/analyze_story.py`:** Parses multi-stage plain-text story notes, computes `SHA-256` hashes, auto-infers stance, shift, and evidence tiers, chains `supersedes_snapshot_id` links chronologically, and prints a summary report (with optional JSON output).
* **`scripts/validate_snapshots.py`:** Validates JSON snapshot files against required fields, allowed values, timestamps, and lineage chains.
* **`scripts/search_snapshots.py`:** Searches and filters snapshot records across JSON files by keyword, stance, shift, tier, cohort, or claim, with optional parent snapshot context (`--show-parent`) and JSON output (`--json`).
* **`scripts/build_metrics.py`:** Aggregates counts and breakdowns across snapshot datasets after validation.
* **`examples/` & `.github/workflows/validate.yml`:** Provides sample snapshot fixtures (`hb_laptop_snapshots.json`, `sd_hush_money_snapshots.json`) and runs automated CI validation and metrics on pushes and pull requests.
