#!/usr/bin/env python3
"""
File: test_cid_generator.py
Tool: CADMIES Unit Tests - CID Generator
Version: 1.0.0
Status: ACTIVE
License: AGPLv3 with Commons Clause

Tests the reproducibility and content-addressing guarantees of the CADMIES
CID generator: same concept yields same CID every run (determinism), any
change to the concept yields a different CID (avalanche/sensitivity).
"""
import sys, os, json, copy
HERE = os.path.dirname(os.path.abspath(__file__))
CORE = os.path.join(HERE, "..", "tools", "core")
sys.path.insert(0, CORE)

from cid_generator import CIDGenerator


SAMPLE = {
    "schema_version": "1.0.0",
    "human_id": "test_concept_for_cid",
    "title": "Test Concept For Cid",
    "definition": "A synthetic concept used only to exercise the CID generator.",
    "type": "Concept",
    "domain": "Testing & Validation",
    "metadata": {
        "created": "2026-12-14T00:00:00Z",
        "creator": "unit-test",
        "certainty_score": 0.5,
        "version": 1,
        "license": "CC BY-SA 4.0",
    },
}


def _gen():
    g = CIDGenerator()
    return g.generate_cid(copy.deepcopy(SAMPLE))["cid"]


def test_cid_determinism():
    """Same bytes in, same CID out - every time."""
    c1, c2, c3 = _gen(), _gen(), _gen()
    assert c1 == c2 == c3, f"CID not deterministic: {c1} vs {c2} vs {c3}"
    assert c1.startswith("bafy"), f"Unexpected CID prefix: {c1[:8]}"


def test_cid_sensitivity():
    """One character change - different CID."""
    mutated = copy.deepcopy(SAMPLE)
    mutated["definition"] = mutated["definition"] + "."
    g = CIDGenerator()
    cid_mut = g.generate_cid(mutated)["cid"]
    assert cid_mut != _gen(), "CID failed avalanche: mutation produced same CID"


def test_cid_unique_across_concepts():
    """Different human_id - different CID."""
    g = CIDGenerator()
    other = copy.deepcopy(SAMPLE)
    other["human_id"] = "different_concept"
    cid_other = g.generate_cid(other)["cid"]
    assert cid_other != _gen(), "Distinct concepts produced identical CID"
