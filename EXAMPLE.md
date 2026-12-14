# End-to-End Multi-Outlet Walkthrough: 2024 NJ Drone Sightings

This walkthrough runs a **6-node, multi-publication cohort** from the **December 2024 New Jersey drone sightings** through the **Narrative-Tracking and Digital Memory System (V8)** pipeline. Rather than tracking a single article edit, this log demonstrates how reporting diverges across **different outlets, internal desks, and political ecosystems** over a 9-day breaking news cycle.

---

## 1. Multi-Publication Cohort Timeline (Dec 11 – Dec 19, 2024)

### Node 1 — Daytime Broadcast Interview & Local Digital Clip (`2024-12-11 · 14:37 EST`)
* **Outlet & Sub-Section:** `FOX 29 Philadelphia / FOX 5 NY` (`digital_clip_and_broadcast_interview`)
* **Headline:** *"'Iranian mothership' behind mystery NJ drone sightings, congressman suggests"*
* **Framing Summary:** Reports Rep. Jeff Van Drew's on-air assertion citing "very high sources" that Iran launched a mothership off the East Coast, calling for the drones to be shot down.
* **Stance Tag:** `Firm / Accusatory`
* **Evidence Tier:** `Tier 2: Single / Interested Source`
* **Reach Proxy:** `High (Viral Broadcast Clip + Syndicated Local TV Sites)`

### Node 2 — Same-Day In-Article Refutation Update (`2024-12-11 · 15:50 EST`)
* **Outlet & Sub-Section:** `FOX 29 Philadelphia / FOX 5 NY` (`digital_breaking_desk`)
* **Headline:** *"NJ drones from Iranian mothership stationed off East Coast, congressman suggests"* *(Body updated with Pentagon denial)*
* **Framing Summary:** Updates the article body 73 minutes later with Deputy Pentagon Press Secretary Sabrina Singh's briefing statement: *"There is no Iranian ship off the coast of the United States and there is no so-called mothership launching drones towards the United States."* Notably, the headline retains the "Iranian mothership" hook without adding "Pentagon denies."
* **Stance Tag:** `Hedged / Qualified` *(Headline-to-Body Framing Lag)*
* **Evidence Tier:** `Tier 3: Official / Preliminary Statement`
* **Reach Proxy:** `High (Same URL / Social Share Card Unchanged)`

### Node 3 — National Print Skepticism & Aviation Framing (`2024-12-11 · Evening`)
* **Outlet & Sub-Section:** `The New York Times` (`national_beat_reporting`)
* **Headline:** *"Are Those Drones Over New Jersey? Despite Sightings, U.S. Is Skeptical."*
* **Framing Summary:** Frames the phenomenon around federal skepticism and aviation misidentification rather than foreign adversary threats, contrasting sharply with cable commentary on the exact same day.
* **Stance Tag:** `Hedged / Qualified`
* **Evidence Tier:** `Tier 3: Official / Preliminary Statement`
* **Reach Proxy:** `Moderate–High (National Print / Digital Feed)`

### Node 4 — Wire Service Official Synthesis (`2024-12-13`)
* **Outlet & Sub-Section:** `Reuters` (`wire_and_breaking_desk`)
* **Headline:** *"FBI, White House find no evidence of security threat in New Jersey drone sightings"*
* **Framing Summary:** Summarizes joint DHS/FBI and White House National Security Council assessments noting no evidence of malicious activity and explaining that many reported sightings are manned aircraft.
* **Stance Tag:** `Neutral / Fact-Update`
* **Evidence Tier:** `Tier 4: Verified Primary Record / Agency`
* **Reach Proxy:** `Moderate (Global Wire Syndication)`

### Node 5 — Specialized Defense Beat Deconstruction (`2024-12-16`)
* **Outlet & Sub-Section:** `The War Zone` (`investigative_defense_beat`)
* **Headline:** *Defense & Aviation Analysis Distinguishing Civilian Misidentifications from Military Base Incursions*
* **Framing Summary:** Separates the viral New Jersey "mass hysteria" (commercial airliners, hobby drones, stars) from verified, separate unauthorized drone incursions over sensitive military installations.
* **Stance Tag:** `Walked Back / Exonerating / Unrelated`
* **Evidence Tier:** `Tier 4: Verified Primary Record / Agency`
* **Reach Proxy:** `Low–Moderate (Niche Defense / OSINT Readership)`

### Node 6 — Regulatory Escalation Framing (`2024-12-19`)
* **Outlet & Sub-Section:** `ABC News` (`digital_breaking_alerts`)
* **Headline:** *"FAA temporarily bans drones in parts of New Jersey, notice threatens 'deadly force' for 'imminent security threat'"*
* **Framing Summary:** Following the Dec. 17 DHS/FBI/FAA/DoD joint statement confirming sightings were lawful drones and manned aircraft, digital breaking coverage shifts focus to standard boilerplate NOTAM language ("deadly force") inside routine FAA Temporary Flight Restrictions over 22 New Jersey infrastructure sites.
* **Stance Tag:** `Firm / Accusatory` *(Threat-Escalation Framing)*
* **Evidence Tier:** `Tier 3: Official / Preliminary Statement`
* **Reach Proxy:** `High (National Breaking Alert & Aggregator Pickup)`

---

## 2. Multi-Outlet Diff & Divergence Matrix

Comparing all six nodes side-by-side demonstrates why single-outlet or single-average scoring fails:

| Date | Outlet & Sub-Section | Stance Tag | Evidence Tier | Primary Framing Focus | Reach Velocity |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Dec 11 (14:37)** | **FOX Local Digital** (`Broadcast Clip`) | `Firm / Accusatory` | `Tier 2 (Single Source)` | Iranian "mothership" claim | **High** |
| **Dec 11 (15:50)** | **FOX Local Digital** (`Breaking Update`) | `Hedged / Qualified` | `Tier 3 (Pentagon Denial)` | Body adds denial; headline keeps hook | **High** |
| **Dec 11 (PM)** | **New York Times** (`National Beat`) | `Hedged / Qualified` | `Tier 3 (Official Briefing)` | Federal skepticism of sightings | **Mod–High** |
| **Dec 13** | **Reuters** (`Wire Desk`) | `Neutral / Fact-Update` | `Tier 4 (DHS/FBI/WH)` | No security threat; manned aircraft | **Moderate** |
| **Dec 16** | **The War Zone** (`Defense Beat`) | `Walked Back / Unrelated` | `Tier 4 (Technical Analysis)` | Separates civilian panic from base incidents | **Low–Mod** |
| **Dec 19** | **ABC News** (`Digital Breaking`) | `Firm / Accusatory` | `Tier 3 (FAA NOTAM Text)` | Emphasizes "deadly force" TFR warning | **High** |

---

## 3. Sample `SnapshotNode` JSON Array (Cross-Outlet Cohort)

Below is how the V8 system links snapshots across different outlets under a single `event_id` (`evt_2024_12_nj_drones_cohort`):

```json
[
  {
    "event_id": "evt_2024_12_nj_drones_cohort",
    "snapshot_id": "snap_fox29_1211_1437_v1",
    "captured_at": "2024-12-11T19:37:00Z",
    "outlet": {
      "network": "FOX Television Stations",
      "sub_section": "digital_clip_and_broadcast_interview",
      "political_lean": "right"
    },
    "classification": {
      "stance_tag": "firm_accusatory",
      "evidence_tier": "tier_2_single_interested_source",
      "disputed_flag": false
    },
    "reach_proxy": {
      "placement": "local_digital_lead_and_social_clip",
      "engagement_velocity_1h": 18200
    },
    "diff_metadata": {
      "supersedes_snapshot_id": null,
      "edit_type": "initial_capture",
      "headline_body_mismatch": false
    },
    "receipts": {
      "source_url": "[https://www.fox5ny.com/news/iranian-mothership-drones-nj-rep-van-drew](https://www.fox5ny.com/news/iranian-mothership-drones-nj-rep-van-drew)",
      "ipfs_cid": "bafybeihdwdcefgh4dqkjv67uzcmw7ojee6xedzdetojuzjevtenxquvyku",
      "sha256_text": "4f2a9c81d7e30b51a94c2e8f61d093a7b2c5e81f4a6d9023c7e1b5a8d4f2091c"
    }
  },
  {
    "event_id": "evt_2024_12_nj_drones_cohort",
    "snapshot_id": "snap_nytimes_1211_pm_v1",
    "captured_at": "2024-12-11T23:10:00Z",
    "outlet": {
      "network": "The New York Times",
      "sub_section": "national_beat_reporting",
      "political_lean": "left_center"
    },
    "classification": {
      "stance_tag": "hedged_qualified",
      "evidence_tier": "tier_3_official_preliminary_statement",
      "disputed_flag": false
    },
    "reach_proxy": {
      "placement": "national_homepage_feed",
      "engagement_velocity_1h": 9400
    },
    "diff_metadata": {
      "supersedes_snapshot_id": null,
      "edit_type": "initial_capture",
      "headline_body_mismatch": false
    },
    "receipts": {
      "source_url": "[https://www.nytimes.com/2024/12/11/nyregion/nj-drones-sightings.html](https://www.nytimes.com/2024/12/11/nyregion/nj-drones-sightings.html)",
      "ipfs_cid": "bafybeigdyrzt5sfp7udm7hu76uh7y26nf3efuylqabf3oclgtqy55fbzdi",
      "sha256_text": "8c14e45fceea167a5a36dedd4bea2543a91c82b4d7f103e5c2b9a4d6f8e1c3a7"
    }
  },
  {
    "event_id": "evt_2024_12_nj_drones_cohort",
    "snapshot_id": "snap_reuters_1213_v1",
    "captured_at": "2024-12-13T16:00:00Z",
    "outlet": {
      "network": "Reuters",
      "sub_section": "wire_and_breaking_desk",
      "political_lean": "center_wire"
    },
    "classification": {
      "stance_tag": "neutral_fact_update",
      "evidence_tier": "tier_4_verified_primary_record",
      "disputed_flag": false
    },
    "reach_proxy": {
      "placement": "wire_syndication",
      "engagement_velocity_1h": 6100
    },
    "diff_metadata": {
      "supersedes_snapshot_id": null,
      "edit_type": "initial_capture",
      "headline_body_mismatch": false
    },
    "receipts": {
      "source_url": "[https://www.reuters.com/world/us/fbi-white-house-find-no-evidence-security-threat-new-jersey-drone-sightings-2024-12-13/](https://www.reuters.com/world/us/fbi-white-house-find-no-evidence-security-threat-new-jersey-drone-sightings-2024-12-13/)",
      "ipfs_cid": "bafybeifr4x9k2m7p8q1w3e5r7t9y2u4i6o8p0a2s4d6f8g0h2j4k6l8z2x4c",
      "sha256_text": "2d711642b726b04401627ca9fbac32f5c8530fb1903cc4db02258717921a4881"
    }
  }
]
