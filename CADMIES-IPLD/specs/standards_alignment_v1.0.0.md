---
System: CADMIES
Document_ID: CA-2026-012-STD
Version: 1.0.0
Classification: PUBLIC
Author: Hierion-Gardener (Project Hierion)
Status: ACTIVE
Created: 2026-12-14
License: AGPLv3 with Commons Clause
---

# CADMIES Standards Alignment: OAIS & FAIR Vocabulary Map

> Project Hierion works to world-class standards. This document maps
> existing CADMIES practice onto recognized international standards
> vocabulary. We adopt the *language* and self-assess honestly; we hold no
> formal certifications.

## ISO 14721 (OAIS) — Open Archival Information System

| OAIS concept | CADMIES practice |
|---|---|
| Submission Information Package (SIP) | Raw conversation placed in tools/harvest/conversation.json |
| Ingest | The harvest pipeline (extract, parse, mint, enrich) |
| Archival Information Package (AIP) | Concept JSON + its IPLD block, CID-addressed in the store |
| Descriptive Information | Concept metadata block (title, definition, domain, difficulty tiers) |
| Provenance Information | proofs[] + metadata (created, creator, harvester_version) |
| Fixity | Content-addressed CIDs (DAG-CBOR, SHA-256) — tampering is detectable by construction |
| Dissemination Information Package (DIP) | CAR exports and the Zenodo release bundle |
| Access | The public gateway (project-hierion.org) and the GitHub repo |
| Reference Model | This repository: tools, schemas, specifications, validators |

## FAIR Principles — self-assessment (v1)

- **Findable:** CIDs as persistent identifiers; Zenodo DOI (pending, on
  docket); rich metadata on every concept. Strong.
- **Accessible:** open protocols (git, CAR/IPLD, HTTPS gateway); no
  proprietary barriers. Strong. (Raw source conversations intentionally
  withheld — disclosed in README.)
- **Interoperable:** JSON schema, DAG-CBOR, documented tools, per-concept
  licensing. Strong.
- **Reusable:** CC BY-SA 4.0 per concept, provenance captured, difficulty
  tiers for pedagogy. Strong. Provenance completeness limited by design
  (conversations consumed, not retained) — honestly scoped.

## Companion standards

- ISO 8601 timestamps: law in this project (Zulu, always).
- ISO 690: citation practice in COLLABORATIONS-CITATIONS-ACKNOWLEDGEMENTS.
- ISO/IEC 11179: concept schema operates as a metadata registry;
  field-level mapping is future work on the docket.
- ISO 16363: repository-trustworthiness rubric for self-assessment at
  release milestones; not yet scored.
