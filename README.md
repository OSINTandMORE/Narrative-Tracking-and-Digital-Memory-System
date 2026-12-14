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
