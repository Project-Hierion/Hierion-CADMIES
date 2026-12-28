#!/usr/bin/env python3
"""
File: build_stats.py
Tool: CADMIES Gateway Stats Builder
Version: 1.0.0
System: CADMIES / tools
Status: ACTIVE
License: AGPLv3 with Commons Clause

Purpose: Builds docs/stats.json from docs/concepts.json — the live numbers
         read by the README shields.io badge and by any other consumer.

         Single source of truth is docs/concepts.json, the JSON-LD feed the
         public gateway already serves. This tool performs no network access,
         needs no blockstore, and writes exactly one file.

         Output (docs/stats.json):
           schema         "cadmies-stats/1.0"
           generated      UTC timestamp, ISO 8601 (YYYY-MM-DDTHH:MM:SSZ)
           concepts       number of @graph entries
           relationships  number of relationship edges across all entries
           domains        number of the 15 canonical domains present

Usage:
    python tools/build_stats.py
    python tools/build_stats.py --check      (exit 1 if out of date; no write)

Version History:
  v1.0.0 (2026-12-28): Initial release.
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

VERSION = "1.0.0"

# Canonical 15-domain taxonomy (mirrors CANONICAL_DOMAINS in
# generate_public_gateway.py; duplicated deliberately so this tool has no
# import-time dependency on the gateway generator).
CANONICAL_DOMAINS = [
    "Physics",
    "Philosophy",
    "Biology",
    "Mathematics",
    "Consciousness",
    "Chemistry",
    "Ethics",
    "Computer Science",
    "Psychology",
    "Spirituality",
    "Neuroscience",
    "Sociology",
    "Economics",
    "Ecology",
    "Medicine",
]

# Paths resolved from this file: tools/ -> CADMIES-IPLD/ -> repo root -> docs/
PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = PROJECT_ROOT.parent
CONCEPTS_JSON = REPO_ROOT / "docs" / "concepts.json"
STATS_JSON = REPO_ROOT / "docs" / "stats.json"


def load_concepts(path=CONCEPTS_JSON):
    """Load the JSON-LD feed. Returns the list of concept entries."""
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    graph = data.get("@graph")
    if not isinstance(graph, list):
        raise ValueError(f"{path}: missing or non-list '@graph'")
    return graph


def build_stats(concepts):
    """Compute the stats dict from the concept entries."""
    relationships = 0
    for c in concepts:
        rels = c.get("relationships") or {}
        if isinstance(rels, dict):
            for targets in rels.values():
                if isinstance(targets, list):
                    relationships += len(targets)

    present = {
        c.get("canonical_domain")
        for c in concepts
        if c.get("canonical_domain") in CANONICAL_DOMAINS
    }

    return {
        "schema": "cadmies-stats/1.0",
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "concepts": len(concepts),
        "relationships": relationships,
        "domains": len(present),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build docs/stats.json from docs/concepts.json")
    ap.add_argument("--check", action="store_true",
                    help="verify stats.json is current; do not write")
    args = ap.parse_args(argv)

    if not CONCEPTS_JSON.exists():
        print(f"ERROR: {CONCEPTS_JSON} not found", file=sys.stderr)
        return 1

    concepts = load_concepts()
    stats = build_stats(concepts)

    if args.check:
        if not STATS_JSON.exists():
            print("stats.json missing (out of date)")
            return 1
        with open(STATS_JSON, "r", encoding="utf-8") as f:
            current = json.load(f)
        same = all(current.get(k) == stats[k]
                   for k in ("concepts", "relationships", "domains"))
        if not same:
            print("stats.json out of date")
            print(f"  current: {current.get('concepts')}/{current.get('relationships')}/{current.get('domains')}")
            print(f"  built:   {stats['concepts']}/{stats['relationships']}/{stats['domains']}")
            return 1
        print("stats.json is current")
        return 0

    with open(STATS_JSON, "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)
        f.write("\n")

    print(f"Wrote {STATS_JSON}")
    print(f"  concepts={stats['concepts']} relationships={stats['relationships']} domains={stats['domains']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
