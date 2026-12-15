---
phase: 84B
date: 2026-12-14
status: Complete
related: "[[Phase-84A-The-October-Harvest-Extraction]], [[Session-073-2026-12-14-The-October-Harvest-Mint-and-Full-Curation]]"
---

# Phase 84B: The October Harvest — Mint and Curation

## What Changed

The 1,708 unminted draft concepts banked by [[Phase-84A-The-October-Harvest-Extraction]] were minted into the IPLD blockstore, and the resulting library underwent a full curation pass: domain normalization to the canonical fifteen, duplicate merges, ops-debris retirement, and human_id repairs, followed by a remint of every stale block. The library grew from 650 to 2,318 active concepts and is now fully canonical.

## Why

Phase 84A banked 2,359 draft spores extraction-only, by design, with curation deferred to post-mint. The gardener ruled the library should be accepted wholesale and cleaned afterward, and this phase executed exactly that: mint first, curate second, remint what changed. Delaying the mint any further served no one — the spores had sat unminted since early November.

## Changes Made

### The Mint (Paperspace, ~21:15Z)

- Full backlog mint via `harvest_full_pipeline.py --auto` in manual import mode
- 1,708 concepts minted; 1 failed validation (`dna_sequencing_methods_comparison`, a February-era stray missing `difficulty_levels`, remains a spore)
- Library: 650 to 2,358. Provenance blocks and operations log written on the Paperspace blockstore
- CAR exported: 7,726 blocks, 2,358 roots, 6.6 MB
- Cross-machine determinism confirmed in production: the CID for `zero_and_infinity` matched bit-for-bit between an independent quarantined mint run on the droplet and the live Paperspace mint

### The Curation (droplet, executed by the co-gardener, gardener-directed)

Full audit ran first in a quarantined copy of the repository (never on live data), verified deterministic and idempotent across three test runs, and only then applied to the live clone. A full pre-curation backup was taken before any change. The audit of all 2,358 concepts found:

- 494 distinct domains against 15 canonical (376 unmapped, roughly 1,050 concepts affected)
- 29 human_id spec violations (16 namespace-colon ids, 11 hyphenated, 1 spaced)
- 88 exact or near-duplicate title pairs, including one pair with identical definitions
- Confirmed ops/logistics contamination, as predicted by Phase 84A

Curation executed as commit `dafe51d`:

- 817 concepts domain-normalized to the canonical fifteen, with the original domain preserved in the subdomain field
- 17 duplicate pairs merged (survivor absorbs relationships; loser marked superseded with lineage preserved)
- 25 ops-debris concepts retired (status deprecated, out of the active index, blocks and spores preserved)
- 11 hyphenated and 16 namespace-colon human_ids repaired as clean git renames
- Active index: 2,358 to 2,318

### The Remint (Paperspace, ~23:19Z)

- `remint_existing_concepts.py --apply`: 392 stale concepts re-minted with fresh CIDs; 1,926 clean; 0 missing
- Index backup made before swap on Paperspace
- Fresh CAR: 6,426 blocks, 2,318 roots, 6.2 MB

## Testing

- Quarantine rig: three full dry runs before any live write (1,708/1,709 clean, CIDs 100 percent deterministic across independent rigs, fully idempotent)
- CID integrity audit: every indexed concept's block CID matches its source JSON bit-for-bit
- Validator and pre-commit hook clean; git renames detected at 97-98 percent similarity
- Post-remint: 1,926 clean + 392 re-minted = 2,318, zero missing

## Results

| Metric | Value |
|--------|-------|
| Concepts minted | 1,708 |
| Concepts failed (stray spore) | 1 |
| Domain-normalized | 817 |
| Duplicates merged | 17 |
| Ops debris retired | 25 |
| human_id repairs | 27 |
| Stale blocks reminted | 392 |
| Active library | 2,318 |
| Retired (preserved, append-only) | 42 |

## Analysis

Two-phase harvest worked as intended: the October extraction produced a raw corpus, and this phase converted it into a canonical library while keeping every mutation append-only and traceable. The domain normalization also quietly solved the mycelium map's longest-standing problem — every concept now carries the canonical domain key the map generator needs for a domain-anchored layout. Known debts carried forward: the CAR binary now sits in git history (generated-artifact question, gardener-gated), the classic PAT used for the Paperspace push needs rotation, and the gardener has veto rights over the hand-judged portion of the domain map.

## Conclusion

Phase 84 is now fully closed: extraction (84A) and mint-plus-curation (84B) complete. The library stands at 2,318 canonical, deduplicated, provenance-complete concepts — 3.5 times its size at the phase's start. The next growth frontier, per the gardener's same-night direction, is concept synthesis from graph clusters (Phase 88 candidate).

## Next Steps

- Rotate the Paperspace classic PAT (used 2026-12-14, value transited chat)
- Decide the CAR-in-git-history question against the Generated-Artifact Law
- Gardener review of hand-judged domain mappings
- Review and update the Dr. Mistral Paperspace backup repository (docketed)
