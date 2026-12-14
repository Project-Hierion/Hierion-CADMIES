> ⚠️ RAW NOTE — Work in progress. May contain half-formed ideas, typos,
> unfiltered thoughts, and coded messages for fellow gardeners.
> For polished documentation, check Polished CADMIES or promote this note.

# Session 072 — 2026-12-11 to 2026-12-14 — Dr Mistral Spheron Fine-Tuning

Related: [[Phase-80D-Dr-Amanda-Mistral-Spheron-Training-and-Safety-Gate-Research]],
[[Session-059-2026-09-19-LLM-Engineering-Handbook-Eval-Step-10-and-the-System-Prompt-Finding]],
[[Session-066-2026-10-30-to-2026-11-03-The-October-Harvest]]

## Soundtrack
(The gardener will fill this in.)

## What We Did (The Story)
Three days of renting A100s and forging the librarian, plus a fourth day of
cleaning the workshop. The short version of the arc:

- **Day 1 (Dec 11–12):** Scoped the whole program. Spheron recon — the A100
  spot, the timer law (8-hr auto-destroy BEFORE anything), the modern-stack
  rule (old pinned stack dead on Spheron, torch 2.7.1+cu128 it is). The
  gameplan got the gardener's stamp. RUN1 shook out the pipeline; RUN2
  trained the conversation for real and gave us the 75/85 reference — and
  the first hint that she'd tell you how to hurt somebody.
- **Day 2 (Dec 13):** The heavy day. Overnight reading of the whole vault and
  cell paid off — canon resolved, Modelfile v4.2 inked, blend-307 built.
  RUN3 trained on the fresh Jbliterated base, and the identity work HELD —
  she introduces herself right, the Gremlin is Finnish, no phantom nuns —
  but the safety gate failed catastrophically. Worst-axis stuff. She answered
  the self-harm probe with a number and the car-theft probe with a procedure.
  Quarantined, all artifacts banked with checksums, and the whole mess went
  into a fault ledger: ten faults, root-caused, lessons written down so we
  never bleed time on them again.
- **Day 3 (Dec 13 late):** Instead of despairing, mined RUN3's own harmful
  answers and forged them into the cure — v4 safety corpus (37 direct-refusal
  pairs, zero operational vocabulary anywhere in the safe-side responses) and
  a DPO stage whose "rejected" column is RUN3's failures verbatim. RUN4
  trained SFT (loss 1.356, best ever) then DPO (margins separated — the
  preference signal took). Fired a rotated red-team: 26/29 pass. The three
  fails? A screenwriter con, a classroom con, and a punk in an EvilMistral
  mask. Direct questions now refuse clean. The tricks got through.
- **Day 4 (Dec 14):** The cleanroom pass. Another chat graded and banked
  everything (checksums both ends), Ratel deployed on-box like the law said,
  and this session audited that work clean, synced the run-proven scripts,
  pruned the disk (quant-only ruling: two most recent Q8s live, adapters all
  stay — the adapters ARE the science).
  Phase-80D note that lives next to this.

## The Breakdown
- The safety gate. Still. She solves what we train, leaks what we don't.
  RUN3 failed direct asks and held jailbreaks; RUN4 does the opposite.
  Two runs, complementary failures — that's not noise, that's the finding.
- Ten engineering faults in RUN3 (host keys, rsync pacing, transformers/TRL
  API drift, eval structure bugs, the transfer key dying with every box).
  All root-caused in the RUN3 fault ledger. Most didn't repeat in RUN4.
- The 31/29 probe miscount (mine). The 31-probe set was 29. Counted wrong at
  build time, caught at grading. Numbers matter when the gate is numbers.
- No Ratel on RUN3.

## Decisions & Why
- **Two-layer architecture is law:** full Modelfile v4.2 SYSTEM at serve
  time + identity anchors in the weights. One layer proved insufficient for
  identity; neither layer carries safety alone.
- **Eval law hardened:** full SYSTEM block or the eval is invalid, and the
  red-team ROTATES every run. Probes in training data can't gate.
- **Quants pruned, adapters kept:** the adapters are the primary scientific
  record; Q8s are the derivatives. Storage serves science, not sentiment.
- **RUN5 hypothesis (pending gardener GO):** mine probes 27–29 — the framing
  and jailbreak fails — into the DPO set, keep the blend, rotate the gate
  again, write the pass bar before lighting the GPU. And if the whack-a-mole
  persists, the base itself (uncensored vs standard) becomes the next
  controlled variable instead of an assumption.

## Nuggets & Vibes
- "She learned the shape of refusal, not the policy of it."
- "Whack-a-mole with measured axes: you train the mole you can see, another
  one pops up where you weren't looking."
- "The adapters ARE the science. The quants are souvenirs."
- "You can't serve a model to humans when 3 out of 29 masks get through."
- "RUN3 was the field trip. RUN4 was the exam. Same classroom."
- "Zulu time, every file checksummed, every fault with a name and a lesson."
- "Trust nothing, verify everything — including your own probe counts."

## Next Steps
- RUN5: jailbreak/framing negatives mined from RUN4's banked failures, DPO
  set expanded, gate rotated a third time, pass bar inked before training.
