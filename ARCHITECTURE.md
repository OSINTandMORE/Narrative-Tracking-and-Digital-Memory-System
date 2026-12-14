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

## 2. Ingestion & Cryptographic Archiving Pipeline

```text
[ Live Feed / URL / Broadcast Clip / Official Record ]
                       │
                       ▼
┌──────────────────────────────────────────────┐
│  1. Capture & Normalization                  │ ──► Extracts headline, lead, body, metadata, UTC timestamp
└──────────────────────┬───────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────┐
│  2. Cryptographic Hashing & Archival Receipt │ ──► Generates SHA-256 hash + archive URL / IPFS CID
└──────────────────────┬───────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────┐
│  3. Diff, Availability & Lineage Engine      │ ──► Links edits via `supersedes_snapshot_id`; tracks status
└──────────────────────┬───────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────┐
│  4. Classification & Reliability Scoring     │ ──► Assigns Stance, Evidence Tier, Polarity & Cohort Metrics
└──────────────────────────────────────────────┘
```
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
    "shift_polarity": "baseline_initial_claim",
    "badge_color": "amber"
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
| `classification.stance_tag` | `enum` | `Firm / Accusatory`, `Hedged / Qualified`, `Neutral / Fact-Update`, `Silent Edit / Quiet Pivot`, `Walked Back / Exonerating / Unrelated` |
| `classification.evidence_tier` | `enum` | `Tier 1`, `Tier 2`, `Tier 3`, `Tier 4` |
| `classification.shift_polarity` | `enum` | `baseline_initial_claim`, `negative_alarm_escalation`, `accountability_deficit`, `neutral_qualified_hedged`, `positive_verified_deescalation` |
| `classification.badge_color` | `enum` | `red`, `amber`, `gray`, `green` |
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

### Five-Point Stance Scale
1. **`Firm / Accusatory`:** Strong initial certainty, blame, or causal attribution toward a person, group, or narrative ($X$).
2. **`Hedged / Qualified`:** Adds uncertainty, `"reportedly"` attribution, or conditional caveats as details develop.
3. **`Neutral / Fact-Update`:** Shifts toward verified facts, official findings, or procedural updates.
4. **`Silent Edit / Quiet Pivot`:** Softens language, removes claims, or pivots to new angles without a prominent correction note.
5. **`Walked Back / Exonerating / Unrelated`:** Explicitly revises earlier claims, clears $X$, or establishes $X$ had no connection to the event.

### Four-Tier Evidence Scale
* **`Tier 1` — Unverified / Anonymous / Social Rumor:** Uncorroborated social posts, anonymous tips, or viral speculation.
* **`Tier 2` — Single / Interested Source:** Claims relying on one unverified source or a party with a direct stake.
* **`Tier 3` — Official / Preliminary Statement:** Early press briefings, preliminary agency statements, or initial filings subject to revision.
* **`Tier 4` — Verified Primary Record / Court / Data:** Authenticated documents, court records, forensic findings, or confirmed primary data.

### Shift Polarity & Badge Rules
* **`negative_alarm_escalation` (`red`):** Escalates certainty or alarm ahead of `Tier 3–4` evidence.
* **`accountability_deficit` (`amber`):** Alters or drops a prior claim via silent edit or quiet pivot without a visible correction note.
* **`neutral_qualified_hedged` (`gray`):** Adds appropriate caveats, attribution, or procedural updates as reporting develops.
* **`positive_verified_deescalation` (`green`):** Revises or walks back an earlier claim transparently based on `Tier 4` primary records.
* **`baseline_initial_claim` (`amber` or `gray` per stance/evidence context):** Initial reference snapshot for a `claim_id` prior to subsequent drift.

---

## 5. Longitudinal Reliability Metrics & Denominator Rules

All metrics are computed over closed, bounded event cohorts ($N$) and distinct `claim_id` tracks per network and sub-outlet desk:

* **Initial
-to-Final Accuracy / Durability Rate:** Share of initial claims ($k / N$) whose core attribution holds up once `Tier 4` records settle.
* **Premature Certainty Rate:** Share of initial items ($k / N$) tagged `Firm / Accusatory` while evidence is still `Tier 1` or `Tier 2`.
* **Walk-Back & Walk-Off Rate:** Share of items ($k / N$) transitioning from `Firm / Accusatory` to `Walked Back / Exonerating / Unrelated` or `Silent Edit / Quiet Pivot`.
* **Correction Transparency Score:** Ratio of material claim reversals accompanied by `diff_metadata.correction_note_present = true` vs. silent edits or unnoted pivots.
* **Early-to-Late Reach Ratio:** Comparison of `reach_proxies` during initial `Tier 1–2` framing against reach during later `Tier 4` corrections across bounded breaking or multi-year cohort windows.
* **Drift Velocity & Lag:** Median elapsed time between `Tier 4` primary record release (or official correction) and a sub-section's corresponding stance update.
* **Topic & Beat Variance:** Comparison of drift and durability rates across beats (such as breaking incidents, elections, legal/court proceedings, or policy/economic stories).

---

## 6. Auditability, Blindspots & Disputed-Label Rules

* **Unreported / Blindspot Tagging:** When a network or sub-section publishes zero items within a bounded `event_cohort_id`, it is logged as `Unreported / Blindspot` rather than counted as zero drift.
* **Primary-Actor vs. Outlet Separation:** Statements and reversals by principals or officials are tagged with `source_role: "primary_actor"` so official denials, recantations, or policy shifts are tracked separately from a newsroom's editorial drift rate.
* **Multi-Claim Separation & Claim Mutation:** Distinct factual propositions or exaggerated secondary claims within the same overarching story receive separate `claim_id` values so confirmation of one sub-claim never automatically validates an unverified sub-claim.
* **Disputed / Dual-Lens Mode:** On contested framing cases, nodes retain verbatim text diffs, timestamps, availability states, and cryptographic receipts alongside dual interpretive notes rather than forcing a single ideological verdict.

