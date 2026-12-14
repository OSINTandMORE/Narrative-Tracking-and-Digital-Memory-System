# End-to-End Architecture Walkthrough: 2024 NJ Drone "Mothership" Arc

This walkthrough runs a verified real-world narrative arc from the **December 2024 New Jersey drone sightings** through the **Narrative-Tracking and Digital Memory System (V8)** pipeline—demonstrating how a claim is captured, diffed, tagged by evidence tier, and scored across sub-outlets.

---

## 1. Narrative Arc & Diff Capture

On **December 11, 2024**, a televised political interview introduced the claim that an Iranian "mothership" off the U.S. East Coast was launching the unidentified drones reported over New Jersey. Later that same afternoon, the Pentagon issued a formal on-the-record denial, and subsequent joint federal assessments (DHS, FBI, FAA, DoD) concluded the sightings were a mix of lawful drones, manned aircraft, and misidentified stars.

### Snapshot `v1` — Initial Amplification (`2024-12-11 · 13:30 EST`)
* **Source Type:** `Cable Broadcast — Daytime Political Interview & Digital Clip`
* **Headline / Claim:** `"NJ congressman claims Iran behind drone mystery"`
* **Lead Summary:** `"A New Jersey congressman claims that drones that keep popping up above the Garden State are being sent by an Iranian 'mothership' off the East Coast..."`
* **Stance Tag:** `Firm / Accusatory`
* **Evidence Tier:** `Tier 2: Single / Interested Source`
* **Reach Proxy:** `High (National Broadcast + Viral Social Clips)`

### Snapshot `v2` — Official Refutation Update (`2024-12-11 · 17:45 EST`)
* **Source Type:** `Digital News Article — Live Update`
* **Headline / Claim:** `"NJ congressman claims drones are being sent by Iran, Pentagon denies"`
* **Lead Summary:** `"New Jersey Rep. Jeff Van Drew claimed drones spotted over the state are being launched by Iran, however Pentagon spokesperson Sabrina Singh denied the claim hours later, stating there is 'no truth to that.'"`
* **Stance Tag:** `Hedged / Qualified`
* **Evidence Tier:** `Tier 3: Official / Preliminary Statement`
* **Correction / Update Note Detected:** `true` (Inline headline & lead update)

### Snapshot `v3` — Multi-Agency Resolution (`2024-12-17 · 15:00 EST`)
* **Source Type:** `Federal Joint Statement & Wire / Beat Reporting`
* **Headline / Claim:** `"DHS, FBI, FAA, and DoD assess New Jersey sightings are lawful drones, manned aircraft, and stars"`
* **Lead Summary:** `"Following technical review of over 5,000 tips, federal agencies report no malicious foreign nexus or national security risk in civilian airspace."`
* **Stance Tag:** `Walked Back / Exonerating / Unrelated`
* **Evidence Tier:** `Tier 4: Verified Primary Record / Agency`
* **Reach Proxy:** `Moderate (Standard News Cycle)`

### Automated Text Diff (`v1` → `v2`)
```diff
- Headline: NJ congressman claims Iran behind drone mystery
+ Headline: NJ congressman claims drones are being sent by Iran, Pentagon denies

- Lead: A New Jersey congressman claims that drones that keep popping up above the Garden State are being sent by an Iranian "mothership" off the East Coast...
+ Lead: New Jersey Rep. Jeff Van Drew claimed drones spotted over the state are being launched by Iran, however Pentagon spokesperson Sabrina Singh denied the claim hours later, stating there is "no truth to that."
