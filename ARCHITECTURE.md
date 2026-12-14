# System Architecture: Narrative-Tracking and Digital Memory System (V8)

> [!NOTE]
> **Architectural Overview:** V8 treats media coverage as a **time-indexed, cryptographically verifiable graph** rather than a static snapshot. Every claim, headline edit, sub-outlet divergence, and primary-record resolution is captured as an immutable node linked across time.

---

## 1. Core Architectural Principles

1. **Sub-Outlet Segmentation:** Outlets are never scored as monoliths. Every captured item is tagged by its specific operational desk (e.g., `digital_push_alerts`, `wire_and_breaking_desk`, `primetime_opinion`, `investigative_defense_beat`) to prevent high-accuracy beat reporting from masking low-accuracy breaking alerts.
2. **Epistemic Lineage Over Consensus:** Claims are weighted by the verifiability of their underlying evidence (`Tier 1` through `Tier 4`), not by how many outlets repeat the claim.
3. **Reach Asymmetry Tracking:** Initial unverified framing is measured against later corrections using hourly engagement velocity and placement proxies (`homepage_hero`, `push_alert`, `standard_feed`).
4. **Denominator Discipline:** All reliability metrics (Premature Certainty Rate, Walk-Back Rate, Correction Transparency) are calculated strictly against bounded, closed event cohorts ($N$) rather than cherry-picked examples.

---

## 2. Ingestion & Cryptographic Archiving Pipeline

```text
[ Live Feed / URL / Broadcast Clip ]
               │
               ▼
┌──────────────────────────────┐
│  1. Capture & Normalization  │ ──► Extracts headline, lead, body, metadata, timestamp (UTC)
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────┐
│  2. Cryptographic Hashing    │ ──► Generates SHA-256 text hash + IPFS CID / Wayback receipt
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────┐
│  3. Diff & Lineage Engine    │ ──► Links edits via `supersedes_snapshot_id`; flags silent pivots
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────┐
│  4. Classification & Scoring │ ──► Assigns Stance Tag, Evidence Tier, Shift Polarity & Reach
└──────────────────────────────┘
