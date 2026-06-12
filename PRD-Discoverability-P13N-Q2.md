# PRD: Discoverability & Exploration Across P13N Surfaces — Q2 FY27

**Status:** Draft
**Author:** g0c07tk
**Last updated:** 2026-04-29
**Related Jira:** OPIF-350498 (Multi-model V2)
**Related tickets:** [‘059], [‘370], [‘679]

---

## 1. Summary

In Q2 we will build a configurable item-injection and exploration-boosting capability across all major P13N (personalization) surfaces — PAC page, cart, item page, thank-you page, and Search. The capability ingests discoverability items from multiple sources (tables, Excel lists, merchandiser-curated shelves), boosts their exposure with configurable intensity, decommissions non-performing items, and adds a price-affinity signal as a new ranking input.

## 2. Problem Statement

Today, surfacing new, premium, or strategically important items across P13N surfaces is fragmented:

- No single ingestion path for merchandiser-curated content.
- Boost intensity is hard-coded per surface; no global lever.
- Cold-start items have no recall path — semantically similar items can't be retrieved.
- No automated decommissioning of underperforming items.
- Price affinity is not a first-class signal in Search or P13N.

## 3. Goals

| # | Goal | Success Metric |
|---|------|----------------|
| G1 | Unified item-injection from tables, Excel, merchandiser shelves | 100% of approved sources ingestible via one pipeline |
| G2 | Configurable boost intensity & min-impression floor (per-surface + global) | Config change live in <5 min, no deploy |
| G3 | Auto-decommission non-performing items | Items with CTR below threshold removed within 24h |
| G4 | Cold-start recall via semantic token representations | Tech discovery complete; design doc signed off |
| G5 | DART-driven boosted exploration | A/B test live on ≥1 surface |
| G6 | Price-affinity signal validated on Search + P13N | A/B test live; lift measured |
| G7 | Expose premium items on cart + thank-you pages | Surfaces shipped to prod |

## 4. Non-Goals

- Net-new surfaces beyond cart/thank-you in Q2.
- Replacing existing ranking models (boost is additive).
- Merchandiser-facing UI (CRUD via existing tooling).

## 5. Scope

### In-scope (Q2)
- Multi-source ingestion adapter (table / Excel / curated shelf).
- Boost engine with per-surface + global config.
- Decommissioning job [‘370].
- DART boost integration [‘679].
- Semantic-token recall — **technical discovery only** [‘059].
- Price-affinity signal rollout to Search + existing P13N touchpoints.
- Cart-page and thank-you-page surface integration (exploration phase).

### Out-of-scope
- Production rollout of semantic-token recall (deferred to Q3).
- Merchandiser self-serve UI.

## 6. High-Level Architecture

```
+-----------------------------------------------------------------------+
|                          INGESTION SOURCES                            |
|                                                                       |
|   [ Tables ]      [ Excel Lists ]      [ Merch-Curated Shelves ]      |
|        \                |                       /                     |
|         \               |                      /                      |
|          v              v                     v                       |
|        +------------------------------------------+                   |
|        |        Item Injection Service [‘059]     |                   |
|        |   (normalize -> validate -> publish)     |                   |
|        +-------------------+----------------------+                   |
|                            |                                          |
|                            v                                          |
|        +------------------------------------------+                   |
|        |     Discoverability Item Store           |                   |
|        |     (boost flag, source, TTL, metrics)   |                   |
|        +-------------------+----------------------+                   |
|                            |                                          |
+----------------------------|------------------------------------------+
                             |
+----------------------------|------------------------------------------+
|                  CONTROL & SIGNAL LAYER                               |
|                            |                                          |
|   +----------------+  +----v-----------+  +----------------------+    |
|   | Boost Config   |  | Decommission   |  |  Price-Affinity       |   |
|   | (per-surface + |  | Job [‘370]     |  |  Signal               |   |
|   |  global)       |  | (CTR/impr      |  |  (Search + P13N)      |   |
|   +-------+--------+  |  threshold)    |  +----------+------------+   |
|           |           +-------+--------+             |                |
|           |                   |                      |                |
|           |       +-----------v------+               |                |
|           |       | DART Boost [‘679]|               |                |
|           |       +-----------+------+               |                |
|           |                   |                      |                |
|           |   +---------------v-----+                |                |
|           |   | Semantic-Token      |                |                |
|           |   | Recall (discovery)  |                |                |
|           |   | [‘059]              |                |                |
|           |   +---------------------+                |                |
|           |                                          |                |
+-----------|------------------------------------------|----------------+
            |                                          |
            v                                          v
+----------------------------------------------------------------------+
|                        P13N ACTIVATION SURFACES                      |
|                                                                      |
|   [ PAC Page ]   [ Cart Page ]   [ Item Page ]                       |
|   [ Thank-You ]  [ Search ]                                          |
|                                                                      |
|   Each surface reads:                                                |
|     - injected items                                                 |
|     - boost intensity (surface-level OR global override)             |
|     - min impressions floor                                          |
|     - price-affinity score                                           |
+----------------------------------------------------------------------+
                             |
                             v
                   +-------------------+
                   |  Telemetry / KPI  |
                   |   (CTR, impr,     |
                   |    GMV, lift)     |
                   +---------+---------+
                             |
                             v
                  feeds back into Decommission Job
```

### Data flow (one-line summary)
**Source → Item Injection Service → Item Store → (Boost Config + DART + Price Affinity) → P13N Surfaces → Telemetry → Decommissioning loop.**

## 7. Detailed Capabilities

### 7.1 Item Injection [‘059]
- Adapters for table, Excel, merchandiser shelf.
- Schema validation, dedupe, TTL.
- Publishes to a single **Discoverability Item Store**.

### 7.2 Configurable Boost
- Two levers: **boost intensity** (multiplier on ranking score), **min impressions** (exploration floor).
- Configurable per-surface AND globally; surface-level overrides global.
- Hot-reload via config service (no deploy).

### 7.3 Decommissioning [‘370]
- Daily job evaluates CTR / impression performance.
- Items below threshold are flagged inactive in the Item Store.
- Operates safely after the min-impressions floor is satisfied (no premature kills).

### 7.4 DART-driven Boost [‘679]
- DART selects target items; boost engine applies surface-level intensity.
- Enables A/B testing of exploration strategies.

### 7.5 Semantic-Token Recall (Discovery only) [‘059]
- Q2: technical discovery — design doc, feasibility, latency budget.
- Goal: cold-start items recoverable via semantic similarity, not just collaborative filtering.
- Production rollout deferred.

### 7.6 Price-Affinity Signal
- New signal joining ranking inputs.
- Test on Search and existing P13N touchpoints.
- Measured against existing baselines via A/B.

### 7.7 New Surfaces
- Cart page and thank-you page integration for premium-item exposure.

## 8. Configuration Model

| Lever | Scope | Default | Notes |
|-------|-------|---------|-------|
| `boost_intensity` | global, per-surface | 1.0 | Multiplier; surface > global |
| `min_impressions` | global, per-surface | 100 | Floor before decommission eligible |
| `decommission_ctr_threshold` | global | TBD | Below = remove |
| `dart_boost_enabled` | per-surface | false | Toggles DART path |
| `price_affinity_weight` | per-surface | 0.0 | 0.0 disables signal |

## 9. Rollout Plan

| Phase | Timing | Scope |
|-------|--------|-------|
| P0 — Foundations | Apr–May | Item Injection Service, Item Store, Boost Config |
| P1 — Decommission + DART | May–Jun | Decom job, DART boost, telemetry |
| P2 — Price Affinity | Jun | A/B on Search + P13N |
| P3 — New Surfaces | Jun–Jul | Cart, thank-you-page integration |
| P4 — Semantic Discovery | Jul | Tech discovery doc, design sign-off |

## 10. Risks & Mitigations

| Risk | Mitigation |
|------|------------|
| Boost over-exposure tanks GMV | Min-impression floor + per-surface caps + auto-decommission |
| Config drift between surfaces | Single config service, audited |
| Semantic-token recall slips Q2 | Scoped to discovery-only; rollout in Q3 |
| Price-affinity adds latency | Pre-computed signal; cache at scoring layer |

## 11. Open Questions

- Final CTR / impression thresholds for decommissioning?
- Owner for merchandiser shelf adapter?
- Latency budget for semantic recall path?

## 12. References

- OPIF-350498 — Multi-model V2 (parent epic)
- [‘059] — Multi-source injection + semantic recall discovery
- [‘370] — Decommissioning of non-performing items
- [‘679] — DART-driven boost
- PRD source: Multi-model SIG V-2 (Confluence)
