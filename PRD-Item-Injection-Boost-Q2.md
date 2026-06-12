# PRD: Multi-Source Item Injection & Configurable Boost Across P13N Surfaces — Q2 FY27

**Status:** Draft
**Author:** g0c07tk
**Last updated:** 2026-04-29
**Related Jira:** OPIF-350498 (Multi-model V2)
**Related tickets:** [‘059], [‘370], [‘679]

---

## 1. Summary

In Q2 we will deliver a single capability to **inject discoverability items from multiple sources** (tables, Excel lists, merchandiser-curated shelves) and **boost their exploration** across P13N activation surfaces (PAC page, cart page, item page, etc.). Each list will carry a **source/purpose tag** that maps to an explore/exploit (E/E) profile so we can be aggressive on hot launches and conservative on long-tail discoverability lists. Boost intensity and the minimum-impressions floor will be configurable per-surface and globally. Non-performing items will be auto-decommissioned. DART will drive selected-item exploration. We will also wire **good-item promotion** and **bad-item feedback** loops back to upstream teams.

## 2. Problem Statement

Today there is no unified way to push merchandiser- or product-driven items into P13N for exploration:

- Curated content lives in tables, spreadsheets, and shelves with no shared ingestion path.
- All curated items are treated identically — a Nintendo launch and a 3M discoverability list use the same boost.
- Boost intensity is implicit and surface-specific; product cannot tune it without code changes.
- There is no exploration floor — new items can be starved of impressions and never get a fair signal.
- Non-performing items linger and dilute the slate.
- There is no closed loop back to upstream lists when items perform exceptionally well or poorly.
- DART has no clean hook to boost exploration of selected items.

## 3. Goals

| # | Goal | Success Metric |
|---|------|----------------|
| G1 | Unified ingestion from tables, Excel, merchandiser-curated shelves [‘059] | All three source types live behind one pipeline |
| G2 | Each list carries a `source` and `purpose` tag mapped to an E/E profile | Every ingested list has a profile applied at scoring time |
| G3 | Boost intensity configurable per-surface, per-list-purpose, and globally | Config change live in <5 min, no deploy |
| G4 | Min-impressions exploration floor configurable per-surface and per-purpose | Floor enforced before decommission eligibility |
| G5 | Auto-decommission of non-performing items [‘370] | Items below threshold removed within 24h of evaluation |
| G6 | DART-driven boost of selected items [‘679] | DART path live on ≥1 P13N surface |
| G7 | Good-item promotion + bad-item feedback report to upstream | Weekly feedback artifact emitted to list owners |
| G8 | Documented surface + model expansion plan for E/E | Surface and model matrix signed off |

## 4. Non-Goals

- Brand-new P13N surfaces beyond the documented expansion list (Section 7.7).
- Replacing the underlying ranking model — boost is **additive**.
- Merchandiser self-serve UI (CRUD continues via existing tooling).
- Semantic-token recall production rollout and price-affinity work (tracked separately).

## 5. Scope

### In-scope
- Multi-source ingestion adapter with **list-level metadata**: `source`, `purpose`, `aggressiveness_profile` [‘059].
- Boost engine that applies a configurable multiplier driven by the list profile.
- Per-surface, per-purpose, and global configuration for **boost intensity** and **min impressions**.
- Decommissioning job for non-performing items [‘370].
- DART integration as a boost driver for selected items [‘679].
- Telemetry feeding the decommission loop and the upstream feedback report.
- Explicit **good-item detection** (promotion candidates) and **bad-item report** to upstream teams.
- Documented surface and model expansion plan for E/E (Section 7.7).

### Out-of-scope
- Cold-start semantic recall production rollout.
- Price affinity.
- Merchandiser-facing UI.

## 6. High-Level Architecture

```
+---------------------------------------------------------------------------+
|                          INGESTION SOURCES                                |
|                                                                           |
|  [ Tables ]        [ Excel Lists ]        [ Merch-Curated Shelves ]       |
|       \                  |                         /                      |
|        \                 |                        /                       |
|         v                v                       v                        |
|       +----------------------------------------------+                    |
|       |   Item Injection Service [‘059]              |                    |
|       |   normalize -> validate -> tag -> publish    |                    |
|       |                                              |                    |
|       |   Each list carries:                         |                    |
|       |     - source (3M, Merch-Hot, DART, ...)      |                    |
|       |     - purpose (NPI, Discoverability, ...)    |                    |
|       |     - aggressiveness_profile (Aggressive /   |                    |
|       |       Standard / Conservative)               |                    |
|       +-------------------+--------------------------+                    |
|                           |                                               |
|                           v                                               |
|       +----------------------------------------------+                    |
|       |   Discoverability Item Store                 |                    |
|       |   (item_id, source, purpose, profile, TTL,   |                    |
|       |    impressions, CTR, conv, status)           |                    |
|       +-------------------+--------------------------+                    |
+---------------------------|-----------------------------------------------+
                            |
+---------------------------|-----------------------------------------------+
|                       CONTROL LAYER                                       |
|                            |                                              |
|   +-----------------+   +--v---------------+   +-------------------+      |
|   |  Boost Config   |   |  Decommission    |   |  DART Boost       |      |
|   |  global +       |   |  Job [‘370]      |   |  Driver [‘679]    |      |
|   |  per-surface +  |   |  CTR/conv        |   |  selects items;   |      |
|   |  per-purpose    |   |  thresholds per  |   |  writes via Boost |      |
|   |  (intensity,    |   |  profile + min   |   |  Config           |      |
|   |   min_impr)     |   |  impressions     |   +---------+---------+      |
|   +--------+--------+   +---------+--------+             |                |
|            |                      |                      |                |
|            |   +------------------v------------------+   |                |
|            |   |   E/E Engine (Recall Blend +        |   |                |
|            |   |   Real-time Recall + Bandit Ctrls)  |   |                |
|            |   |   - blends curated, behavioral,     |   |                |
|            |   |     embedding, real-time recalls    |   |                |
|            |   |   - applies profile-aware Thompson  |   |                |
|            |   |     / epsilon-greedy controls       |   |                |
|            |   +------------------+------------------+   |                |
|            |                      |                      |                |
+------------|----------------------|----------------------|----------------+
             |                      |                      |
             v                      v                      v
+--------------------------------------------------------------------------+
|                    P13N ACTIVATION SURFACES                              |
|                                                                          |
|  [ PAC Page ]   [ Cart Page ]   [ Item Page ]   [ Homepage Modules ]     |
|  [ PDP carousels ]   [ Search ranker hooks ]   ...                       |
|                                                                          |
|  Per request:                                                            |
|    1. fetch injected items + profile from Item Store                     |
|    2. resolve intensity & min_impr (surface > purpose > global)          |
|    3. E/E engine blends recalls and applies profile-aware exploration    |
|    4. Boost multiplier applied to ranking score                          |
|    5. Floor enforced before decommission                                 |
+--------------------------------------------------------------------------+
                             |
                             v
                   +---------------------+
                   |  Telemetry / KPI    |
                   |  impressions, CTR,  |
                   |  conv, GMV, lift    |
                   +----+-----------+----+
                        |           |
                        v           v
        +---------------------+   +----------------------------+
        | Decommission Loop   |   | Upstream Feedback Service  |
        | (deactivates bad    |   | - Good-item promotions     |
        | items) [‘370]       |   | - Bad-item reports per     |
        +---------------------+   |   list/source/purpose      |
                                  +----------------------------+
```

### One-line data flow
**Source → Item Injection (with purpose+profile) → Item Store → (E/E Engine + Boost Config + DART) → P13N Surfaces → Telemetry → (Decommission + Upstream Feedback).**

## 7. Detailed Capabilities

### 7.1 Multi-source Item Injection with List Metadata [‘059]
- Pluggable adapters for: relational tables, Excel uploads, merchandiser-curated shelves.
- **Each list captures `source` and `purpose`** at ingestion time:
  - `source` = origin system (e.g., `3M-DiscoverabilityList`, `Merch-HotItems`, `DART-Selection`, `NPI-Launch`).
  - `purpose` = intent (e.g., `NewProductIntroduction`, `LaunchHype`, `LongTailDiscoverability`, `SeasonalPush`).
- `purpose` maps to a default **aggressiveness_profile** which the merchandiser can override:
  - `Aggressive` — fast/aggressive E/E (e.g., Nintendo NPI, Labubu drops).
  - `Standard` — default E/E.
  - `Conservative` — slow/careful E/E (e.g., 3M Discoverability list).
- Schema validation, dedupe across sources, TTL.

### 7.2 Boost Engine
- Applies a multiplier (`boost_intensity`) to the base ranking score of an injected item.
- Multiplier is resolved by: **surface override → list purpose → global default**.
- Stateless at request time; config hot-reloaded.
- Boost is additive to existing rankers — does not replace them.

### 7.3 Configuration Model — Per-Surface + Per-Purpose + Global
- `boost_intensity` and `min_impressions` configurable globally, per-surface, and per-purpose.
- Resolution precedence: **surface > purpose > global**.
- Per-purpose presets ship for `Aggressive`, `Standard`, `Conservative` profiles.
- Hot-reload via config service; no service deploy required.

### 7.4 Min-Impressions Exploration Floor
- Each item must accrue at least `min_impressions` on a surface before performance is judged.
- Floor scales with profile: `Aggressive` lower (faster verdict), `Conservative` higher (slower verdict).
- Decommission job will not act until the floor is met.

### 7.5 Decommissioning of Non-Performing Items [‘370]
- Daily evaluation job reads telemetry from the Item Store.
- Threshold and evaluation window are **profile-aware** (Aggressive items are judged faster).
- Items below the threshold (and past the floor) are flagged inactive — kept for audit, not deleted.

### 7.6 DART-Driven Boost [‘679]
- DART marks a subset of items for boosted exploration.
- DART writes its selection through the Boost Config path so the same per-surface, per-purpose, and global rules apply.
- Enables A/B testing of DART-curated exploration vs. baseline.

### 7.7 Surfaces & Models — Q2 Expansion

| Layer | Today | Q2 Expansion |
|-------|-------|--------------|
| Surfaces | PAC page (primary) | + Cart page, Item page (PDP), Homepage modules, PDP carousels, Search ranker hooks |
| Recall models | Behavioral (co-view / co-purchase), Curated injection | + Real-time recall (session-aware), Embedding-based recall (existing models, now blended), Curated/DART injection treated as a first-class recall stream |
| Ranking | Existing P13N ranker | Unchanged (boost is additive); ranker consumes `boost_intensity`, `purpose`, `recall_source` as features |
| E/E controls | Static boost on curated items | + Profile-aware bandit controls (Thompson sampling / epsilon-greedy), per-purpose floors, recall-blend weights |

### 7.8 Core Explore/Exploit Methodology

**Today (baseline):**
- Curated items are statically boosted; behavioral recalls dominate.
- No central blend across recall sources.
- Decisions are batch-evaluated, not session-aware.

**Q2 improvements:**
- **Recall blending** — curated injection, behavioral, embedding, and real-time recalls flow into one blender with **per-surface weights**. List `purpose` modulates the curated stream's weight.
- **Real-time recall** — short-window session signals feed an online recall stream so freshly-engaged items can re-enter exploration immediately.
- **E/E controls** — bandit-style controls (Thompson sampling for high-traffic surfaces, epsilon-greedy fallback) with profile-aware exploration rates:
  - `Aggressive` → higher epsilon, looser priors, lower min-impressions floor.
  - `Conservative` → lower epsilon, tighter priors, higher min-impressions floor.
- **Cold-start handling** — items with no signal inherit purpose-level priors from their list profile.

### 7.9 Good-Item Detection & Upstream Feedback

**Good-item detection (promotion candidates):**
- Decommission job's positive twin: items significantly outperforming the surface baseline (CTR + conversion + revenue) are flagged as `promotion_candidate`.
- Recommended for inclusion in baseline recalls so they continue surfacing after the curated list expires.
- Surfaced as a daily promotion list to the ranking team.

**Bad-item reports back to upstream:**
- Per list `source` and `purpose`, a weekly report is emitted with:
  - Items decommissioned and why (low CTR / low conv / no impressions).
  - Items never reached the impressions floor (data-quality flag).
  - Top performers from the list.
- Delivered to upstream list owners (Merchandising, 3M list owners, NPI teams, DART team) as a generated artifact (CSV + Slack/email summary).
- Closes the loop so curators can prune their lists and source teams can correct upstream metadata issues.

## 8. Configuration Reference

| Lever | Scope | Default | Notes |
|-------|-------|---------|-------|
| `boost_intensity` | global, per-surface, per-purpose | 1.0 | Surface > purpose > global. |
| `min_impressions` | global, per-surface, per-purpose | 100 | Surface > purpose > global. |
| `aggressiveness_profile` | per-list (default from purpose) | `Standard` | `Aggressive` / `Standard` / `Conservative`. |
| `decommission_ctr_threshold` | per-purpose, global | TBD | Profile-aware. |
| `decommission_eval_window` | per-purpose | 24h–14d | Aggressive: short. Conservative: long. |
| `bandit_epsilon` | per-surface, per-purpose | 0.05 | Higher for Aggressive. |
| `recall_blend_weights` | per-surface | TBD | Weights across curated / behavioral / embedding / real-time. |
| `dart_boost_enabled` | per-surface | false | Toggle DART driver per surface. |
| `promotion_candidate_threshold` | global | TBD | Triggers good-item promotion list. |

## 9. Rollout Plan

| Phase | Timing | Scope |
|-------|--------|-------|
| P0 — Foundations | Apr–May | Item Injection Service with list metadata, Item Store, Boost Config service |
| P1 — Surface Integration | May | PAC, cart, item page wired to Boost Engine; recall blender online |
| P2 — E/E Controls + Decommission | May–Jun | Bandit controls per profile; decommission job [‘370] |
| P3 — DART Boost | Jun | DART driver live, A/B [‘679] |
| P4 — Feedback Loop | Jun–Jul | Good-item promotion list + bad-item report to upstream |
| P5 — Surface/Model Expansion | Jul | Homepage modules, PDP carousels, Search ranker hooks |

## 10. Risks & Mitigations

| Risk | Mitigation |
|------|------------|
| Aggressive profile over-exploits a flop | Profile-aware floor + faster decommission window |
| Conservative profile starves long-tail | Min-impressions floor + recall-blend weight on curated stream |
| Recall blend regresses baseline | Shadow scoring + A/B before traffic shift |
| Real-time recall adds latency | Pre-computed session features; fall back to batch recall on timeout |
| Bad-item report becomes noisy | Aggregate weekly + threshold-based; only material findings |
| DART selections conflict with global rules | DART writes via Boost Config; no separate code path |

## 11. Open Questions

- Final taxonomy for `purpose` — what is the shipped enum on day one?
- Default profile presets — agreed values for intensity / floor / epsilon per profile?
- Owner of the upstream feedback artifact — Merchandising Ops or P13N team?
- Real-time recall latency budget?
- DART boost cap — bounded above the global ceiling?

## 12. References

- OPIF-350498 — Multi-model V2 (parent epic)
- [‘059] — Multi-source item injection
- [‘370] — Decommissioning of non-performing items
- [‘679] — DART-driven boost
