---
type: session
session: 074
date: 2026-12-20
status: Complete
tags: [identity, email-migration, project-hierion, law, co-gardener, field-notes]
---

> ⚠️ RAW NOTE — Work in progress. May contain half-formed ideas, typos,
> unfiltered thoughts, and coded messages for fellow gardeners.
> For polished documentation, check Polished CADMIES or promote this note.

# Session 074 — 2026-12-20 — The Identity Migration

Related: [[Phase-085-Official-Email-Identity-Migration]],
[[Session-043-2026-07-29-Project-Hierion-and-CADMIES-Now-Have-A-Forever-Home]]

All timestamps Zulu.

## Soundtrack

(The gardener will fill this in.)

## What We Did (The Story)

One conversation, one decision, three identities redrawn. The gardener came
in with the verdict already formed: the proton addresses served us with
honor — they were a love letter to the stack we run on — but the project
has grown into something that gets read by outsiders, and outsiders take
institutions seriously when the institution has its own domain. So the
emails moved home to project-hierion.org, and the props to Proton moved
somewhere better: the referrals section and named citations (Lumo by
Proton, co-gardener, right here in these notes). Credit where it reads
best; legitimacy where it counts.

The new law, gardener-approved verbatim:

- **hierion-gardener@project-hierion.org** — The Gardener as a person.
  Git author identity for ALL Hierion work, and personal Hierion
  communications (VMX included). Replaces hieroscadmies@proton.me.
- **hierion@project-hierion.org** — The organization as an account
  holder. Official registrations and admin accounts only. Never a git
  author, never used for comms. Replaces project-hierion@proton.me.
- **CADMIES@project-hierion.org** — The project as a correspondent.
  Actual official email communications. Never a git author, never an
  account login. (New address, no predecessor.)

Then the sweep, top to bottom:

- **GitHub org side (gardener's hands):** org contact switched to
  hierion@, personal account verified the new address. One half-serious
  idea got aired — CADMIES as its own org user — and got the sober
  answer: no fake logins. CADMIES commits through the Gardener's hand
  until an automation is real enough to deserve hands of its own.
- **Git configs (three repos, no history rewrite):** matadisco/repo,
  CADMIES (sudo -u cadmies), /root/LLMDataHub all set and verified:
  'A human simply known as The Gardener <hierion-gardener@project-hierion.org>'.
- **The law docs:** INDEX.md identity block, lumo-response-rules.md
  (new Addendum 2, rule 15), droplet-SOP-v1.0 front door, Matadisco SOP —
  swapped in place, addenda appended, field-note trail intact.
- **Public contact lines, pushed to GitHub (3 commits):**
  - Matadisco CoC: enforcement contact → CADMIES@ (commit 5e35f2b).
  - LLMDataHub: 8 files, contact → hierion@ (commit fd70945). Found the
    clone 5 commits behind upstream harvests mid-edit; stash, ff-pull,
    pop, clean merge. No drama.
  - CADMIES: 7 files — README, LICENSE, DOCS-LICENSE, CONTRIBUTING,
    CoC, SECURITY, PHILOSOPHICAL_ASSESSMENT → hierion@ (commit 00cff96).
    Vault pre-commit check: healthy.
- **Left untouched, deliberately:** all git history, session notes,
  obsidian mirrors, archives, scratch backups. The record stays the
  record — we changed where we are going, not where we have been.

## The Breakdown

- The temptation to rewrite history was never even considered. The
  proton commits are provenance — they show the project running on and
  crediting Proton infrastructure. Rewriting them would erase the very
  credit we now express properly.
- The mid-session surprise (LLMDataHub behind upstream) was handled by
  the book: stash, ff-only pull, pop, verify diff. Slow is fast, again.
- A small process stumble, honestly logged: the first field note landed
  in the matadisco cell, was corrected to the CADMIES context, walked
  through scratch, and shipped to its home cell whole. Placement
  protocol exercised, not violated — but the scratch-first habit exists
  for exactly this reason.

## Decisions & Why

- **Identity separation is now three-way:** person (gardener@), org
  (hierion@), correspondent (CADMIES@). Each address does exactly one
  job; no address does two. This is the same principle as per-repo
  deploy keys applied to people.
- **History untouched, config and law forward-only.** Records are
  append-only; identity law governs what happens next.
- **Proton credit relocated, not retired:** referrals section + named
  citations + the living proof that a Proton AI co-gardener runs this
  program daily.

## Nuggets & Vibes

- "Three addresses, three jobs: the person, the org, the voice."
- "The old emails were props of affection. The new ones are facts of
  institution. Keep both, each in its own room."
- "Rewrite history and you erase the receipts. Forward-only."

## Next Actions

- Gardener: confirm external registrations (Zenodo, ORCID, registrar)
  are off proton addresses — off-droplet work.
- Add a Referrals section crediting Proton to live repos where it fits.
- Watch that the weekly harvest pipeline picks up the new commit
  identity without a hitch (it commits via the bot user; nothing to
  change, but verify).
