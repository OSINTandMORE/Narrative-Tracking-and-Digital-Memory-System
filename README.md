# Narrative-Tracking and Digital Memory System (V8)

> **A historical memory layer for the internet.** An OSINT & media-accountability framework for tracking breaking narratives, measuring sub-outlet framing drift, and preserving tamper-resistant digital archives with cryptographic receipts.

![Status](https://img.shields.io/badge/Status-Architecture_%26_Taxonomy_Spec-blue)
![Version](https://img.shields.io/badge/Version-V8.0-green)
![Focus](https://img.shields.io/badge/Focus-OSINT_%7C_Media_Accountability_%7C_Digital_Preservation-orange)

## Project Status & Roadmap

> [!NOTE]
> **Current Status — V8 Specification & Walkthrough:** The core architecture (`ARCHITECTURE.md`) and multi-outlet case study (`EXAMPLE.md`) are defined, including the `SnapshotNode` schema, stance/evidence scales, and epistemic shift indicators.

* **Phase 1 (Current):** Core V8 specification, sub-outlet desk taxonomy, color-coded shift indicators, and the December 2024 New Jersey drone sightings walkthrough.
* **Phase 2 (Planned):** Local ingestion and snapshot capture scripts, `SHA-256` + archive receipt generation, automated headline/body diffing, and JSON schema validation.
* **Phase 3 (Future):** Cohort scorecard aggregation (`k / N` metrics) and queryable local storage for multi-event historical comparisons.

---

## Table of Contents
- [Purpose & Mission](#purpose--mission)
- [Elevator Pitch](#elevator-pitch)
- [System Architecture Pipeline](#system-architecture-pipeline)
- [Core Capabilities](#core-capabilities)
- [Sub-Outlet Drift & Stance Taxonomy](#sub-outlet-drift--stance-taxonomy)
- [Long-Term Network & Sub-Section Reliability](#long-term-network--sub-section-reliability)
- [Methodology, Auditability & Anti-Bias Safeguards](#methodology-auditability--anti-bias-safeguards)
- [High-Leverage Analytical Modes](#high-leverage-analytical-modes)
- [Data Schema (`SnapshotNode`)](#data-schema-snapshotnode)
- [Sample Output 1: Mock Event & Sub-Outlet Drift Log](#sample-output-1-mock-event--sub-outlet-drift-log)
- [Sample Output 2: Real-World Event Test (2024 New Jersey Drone Sightings)](#sample-output-2-real-world-event-test-2024-new-jersey-drone-sightings)
- [Extended Use Cases & Target Users](#extended-use-cases--target-users)
- [Limitations & Edge Cases](#limitations--edge-cases)
- [Technical & Legal Guardrails](#technical--legal-guardrails)

---

## Purpose & Mission

Online discourse moves at high speed, and digital records frequently disappear through post edits, deletions, link rot, algorithm churn, or platform moderation. At the same time, initial headlines, viral claims, and early framing often carry disproportionate psychological and political weight—even when later facts, corrections, or context narrow, complicate, or overturn what was first presented.

The **Narrative-Tracking and Digital Memory System** captures what is said across social media platforms (X, Facebook, Instagram), video platforms (YouTube), discussion boards (Reddit, 4chan), news outlets, and web archives (Internet Archive / Wayback Machine, Archive.today, Library of Congress Web Archive, IPFS, and Arweave). It reconstructs how stories, events, and claims are framed at the moment they break, tracks how framing and public sentiment shift over time, and preserves verifiable records so readers, researchers, and investigators can inspect the full trajectory rather than relying on memory or later rewrites.

---

## Elevator Pitch

When breaking stories unfold online, early headlines, viral clips, and unverified claims spread fast while later updates, corrections, or silent headline edits happen quietly behind the scenes. This system reconstructs chronological claim timelines with timestamped archive links and side-by-side text diffs so investigators can trace **who said what first**, **how framing shifted**, and **what changed later** without relying on memory or deleted posts. By separating internal outlet sub-sections and early viral reach from later walk-backs, it turns messy narrative evolution into an auditable record backed by receipts.

---

## System Architecture Pipeline

```text
[1. Multi-Source Ingestion & Archiving]
   Social APIs, RSS/Wires, Broadcast Transcripts, Web Scrapers
   └── Generates WARC snapshots + SHA-256 hashes + IPFS/Arweave CIDs
          │
          ▼
[2. Entity, Cohort & Sub-Outlet Tagging]
   Groups items into bounded event cohorts; tags network + internal desk/format
          │
          ▼
[3. AI Classification & Diff Engine + Human-in-the-Loop Audit]
   Extracts quotes, headline/body deltas, Stance Tags, Evidence Tiers & Reach Proxies
          │
          ▼
[4. Longitudinal Scoring & Audit Interface]
   Calculates Sub-Outlet Drift, Blindspot Indexes & Receipt-Backed Timelines
```


---

## Core Capabilities

* **Multi-Source Ingestion & Archiving:** Captures social posts, news articles, wire dispatches, broadcast transcripts, and discussion threads alongside `SHA-256` content hashes and external archive receipts.
* **Entity, Cohort & Sub-Outlet Tagging:** Groups coverage into bounded event cohorts and separates outlet sub-sections so fast-moving alerts are not conflated with beat or investigative desks.
* **Diff & Lineage Tracking:** Links sequential snapshots via `supersedes_snapshot_id` to highlight headline-body mismatches, silent edits, retractions, and framing shifts.
* **Longitudinal Cohort Scoring:** Computes transparent `k / N` reliability and framing metrics across closed events rather than isolated examples.

---

## Sub-Outlet Drift & Stance Taxonomy

Full specifications and color-coded shift indicators are maintained in [ARCHITECTURE.md](ARCHITECTURE.md), covering:

* **Five-Point Stance Scale:** `Firm / Accusatory`, `Hedged / Qualified`, `Neutral / Fact-Update`, `Silent Edit / Quiet Pivot`, and `Walked Back / Exonerating / Unrelated`.
* **Four-Tier Evidence Scale:** `Tier 1` (Unverified / Social Rumor) through `Tier 4` (Verified Primary Record / Agency).
* **Shift Polarity Indicators:** Color-coded badges and shift classifications (`negative_alarm_escalation`, `accountability_deficit`, `neutral_qualified_hedged`, and `positive_verified_deescalation`).

---

## Long-Term Network & Sub-Section Reliability

Outlets are evaluated by desk and format over bounded event cohorts (`k / N` denominators) to track Premature Certainty Rate, Walk-Back / Pivot Rate, Correction Transparency Score, and Early-to-Late Reach Ratio. See [ARCHITECTURE.md](ARCHITECTURE.md) for metric definitions and scoring rules.

---

## Methodology, Auditability & Anti-Bias Safeguards

* **Bounded Event Cohorts:** Events are scoped with clear start/end windows and explicit sample sizes (`N`).
* **Evidence Over Repetition:** Corroboration across multiple unverified posts does not promote a claim from `Tier 1–2` to `Tier 4`.
* **Human-in-the-Loop Adjudication:** Automated classification flags candidate shifts and diffs for human verification before finalization.

---

## High-Leverage Analytical Modes

* **Headline-vs.-Body Audit:** Detects articles where headlines escalate certainty or alarm beyond what the body text or official records support.
* **Silent Edit Detection:** Flags text changes or claim removals that occur without an explicit editor's note or correction banner.
* **Reach Asymmetry Comparison:** Contrasts early high-velocity framing against lower-visibility later updates or walk-backs.

---

## Data Schema (`SnapshotNode`)

Every captured state is represented as a timestamped `SnapshotNode` JSON record linking outlet desk metadata, classification tags, reach proxies, diff lineage, and cryptographic/archive receipts. Full schema definitions are documented in [ARCHITECTURE.md](ARCHITECTURE.md).

---

## Sample Output 1: Mock Event & Sub-Outlet Drift Log

Illustrative multi-stage snapshot sequence showing how an initial unverified claim can shift across desks from alarm escalation to qualified reporting and verified resolution.

---

## Sample Output 2: Real-World Event Test (2024 New Jersey Drone Sightings)

A detailed multi-outlet walkthrough and JSON snapshot sequence tracking coverage of the December 2024 New Jersey drone sightings is provided in [EXAMPLE.md](EXAMPLE.md).

---

## Extended Use Cases & Target Users

Designed for OSINT researchers, investigative journalists, digital archivists, policy analysts, and civic observers building verifiable historical timelines of fast-moving public narratives.

---

## Limitations & Edge Cases

* **Paywalls, Geoblocks & Dynamic Rendering:** Subscription walls, regional IP restrictions, login gates, and client-side JavaScript rendering can block full-text capture or return different views depending on location and session state.
* **Engagement & Reach Proxies:** Metrics like `engagement_velocity_1h` or front-page placement are **proxies**, not exact platform telemetry—public reaction counts can lag, fluctuate, or be restricted by API/platform limits.
* **A/B Headlines & Social Card Caching:** Outlets frequently test multiple headlines simultaneously or update article text while social platforms still serve cached OpenGraph titles and preview images.
* **Archive & Receipt Availability:** External archive snapshots (such as Wayback Machine or IPFS/Arweave receipts) can fail, rate-limit, or lag behind live publication if not captured immediately at ingestion time.
* **Human & Classifier Judgment:** Stance tags and shift polarities rely on defined rubrics and human-in-the-loop review; nuanced satire, ambiguity, or borderline wording can still require careful audit adjudication.

---

## Technical & Legal Guardrails

* Respect platform terms, rate limits, and applicable privacy or legal boundaries when collecting public records.
* Distinguish clearly between raw captured text, derived classifications, and illustrative placeholder identifiers in documentation and test fixtures.

## Automated Validation & Metrics

- **Fixtures (`examples/`):** `hb_laptop_snapshots.json` and `sd_hush_money_snapshots.json`
- **Schema Validator:** `python scripts/validate_snapshots.py`
- **Cohort Metrics Engine:** `python scripts/build_metrics.py`
- **Snapshot Builder (SHA-256):** `python scripts/create_snapshot.py`
- **CI Workflow:** `.github/workflows/validate.yml` runs validation and metrics automatically on pushes and pull requests.
