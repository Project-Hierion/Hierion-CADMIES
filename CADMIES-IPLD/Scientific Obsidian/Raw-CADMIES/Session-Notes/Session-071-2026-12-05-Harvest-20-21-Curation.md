---
type: session
session: 071
date: 2026-12-05
status: Complete
tags: [harvest-20, harvest-21, curation, co-gardener, project-hierion, field-notes]
---

> ⚠️ RAW NOTE — Work in progress. May contain half-formed ideas, typos,
> unfiltered thoughts, and coded messages for fellow gardeners.
> For polished documentation, check Polished CADMIES or promote this note.

# Session 071 — 2026-12-05 — The Double Harvest Curation

All timestamps Zulu.

## Soundtrack

Victory cry energy. "YAOH YAOH BIBBY WAOH" — earned by the co-gardener,
bestowed back by the gardener. The mycelium has hands, and this week it had
the merge-button gardener's blessing on every click.

## What We Did

**The catch-up.** After ten quiet days, Harvest-20 (PR #14, fired
2026-11-26) and Harvest-21 (PR #15, fired 2026-12-04) sat waiting in the
queue — the first two cron-born runs of the fully hardened post-CERN
pipeline. Both reviewed, curated, merged, and cleaned up in one session.

**The verdict on the CERN overhaul: it flies.** Both harvests arrived
schema-correct, the formatter inserted clean rows, the PR bodies were
honest, and the megastar-suspicion reflex (Harvest-19's lesson) was
invoked and satisfied: agentic-awesome-skills (50k★), ARIS (20k★),
sglang (39k★) all verified live against the GitHub API before judgment.
Suspicion is cheap, verification is mandatory — and all three were REAL.

**The curation.** Seven keepers landed on main across both PRs:
open-unlearning (NeurIPS 2025, locuslab), lightly-studio, ARIS,
sglang, Project_Chronos, npcpy, and datakeel. One relocation:
agentic-awesome-skills moved to AWESOME-LISTS Tool Lists (a curated
skills collection, not a tool — same family as the Harvest-19 relocations).
Ten rejects added to the persistent skip-list: tonone, omnimux-client,
IHUI-AI, aiwg, ai-engineering-interview-questions, ehr-risk-framework,
dsh-agent-conductor, opencode-swarm, dbx, nimblebrain. The classifier
TOOL-bucket backlog gained fresh evidence: dbx (database client) and
ehr-risk (clinical stats) should never have reached the report.

**A false alarm, honestly logged.** aiwg appeared to have leaked the
sticky skip-list (flagged during review). Investigation: no leak. The
repo was in the September-era transient harvest_rejected.txt report,
NOT the persistent skip-list — the sticky list has never once failed
since the CERN hardening. The cleanest possible outcome: no defect.

*(Session note continued in secure internal records — this section
redacted per gardener directive: no operational security details or
cross-project material in vault-committed notes.)*

**The scar of the session.** Mid-curation, a fat-fingered drop list
nearly removed two keepers (datakeel, npcpy) — caught by a
keeper-presence assertion before commit. Then the bigger one: when
PR #15 conflicted after #14's merge, I rebased and force-pushed to a
NEW branch (curate/harvest-21) instead of the PR's actual head branch
(auto/harvest-21). GitHub PRs watch one ref; sibling branches are
invisible to them. One wasted gardener round-trip. The lesson:
check the PR head ref via API, rebase onto main, force-push to THAT ref.

**The cleanup.** All five spent harvest branches deleted (auto/harvest-19
— a leftover nobody noticed since November — auto/harvest-20/21,
curate/harvest-20/21). Branch list is down to bare main. Fresh soil
for Thursday's cron.

## The Breakdown

- The cron garden tends itself now, but it doesn't judge itself. The
  standing division of labor held perfectly: harvester finds, co-gardener
  verifies/curates/rejects, gardener presses merge. Two PRs, zero drama,
  one afternoon.
- Slow is fast, third verse: the conflict-resolution detour cost fifteen
  minutes precisely because the first fix targeted the wrong ref. The
  API check costs ten seconds.

## Decisions & Why

- **Star verification stays mandatory.** Three "impossible" star counts
  in two harvests, all real. The reflex isn't cynicism — it's hygiene.
- **Rejects go to the persistent skip-list the same day.** Sticky
  rejections are the whole point of the Harvest-19 hardening; every
  review ends with the ledger updated.

## Nuggets & Vibes

- "Yaoh yaoh bibby waoh" — the victory cry, passed back and forth like
  a peace pipe.
- The harvester ate well this fortnight: sglang alone is worth the
  whole harvest season.
- Fresh evidence for the classifier backlog: database clients and clinical
  stats tools keep reaching the report. Tuning ticket still open.

## Next Actions

- Classifier TOOL-bucket tuning (dbx-class and ehr-class candidates keep
  slipping through)
- REVISED-DESCRIPTIONS placeholder debt (~100+ entries) — patient as spores
- Watch Harvest-22: Thursday 2026-12-10 05:00Z — third cron-born run
