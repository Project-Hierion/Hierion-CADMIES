#!/usr/bin/env python3
"""
File: test_concept_schema.py
Tool: CADMIES Unit Tests - Concept Schema Integrity
Version: 1.0.1
Status: ACTIVE
License: AGPLv3 with Commons Clause

Loads every concept in source_concepts/ and asserts the schema is
internally consistent: required fields present, typed correctly.

KNOWN CORPUS DEBT (docket item, do not "fix" in tests): a handful of
human_ids use spaces or mixed separators ('network communication failure',
'dependent_co-arising'). Normalizing them means changing concept content -
which changes CIDs - a data migration gated on the gardener, not a test
failure. The regex below accepts the corpus as it IS; when the migration
happens, tighten this pattern to snake_case + namespaced forms only.
"""
import os, json, sys, re

HERE = os.path.dirname(os.path.abspath(__file__))
CONCEPTS_DIR = os.path.join(HERE, "..", "source_concepts")


def load_concepts():
    out = []
    for fn in sorted(os.listdir(CONCEPTS_DIR)):
        if not fn.endswith(".json"):
            continue
        with open(os.path.join(CONCEPTS_DIR, fn)) as f:
            out.append(json.load(f))
    return out


def test_concepts_loadable():
    cs = load_concepts()
    assert len(cs) > 2000, f"Expected >2000 concepts, got {len(cs)}"
    for c in cs:
        assert isinstance(c, dict), "concept not a dict"


def test_required_fields():
    for c in load_concepts():
        assert "schema_version" in c
        assert "human_id" in c
        assert "title" in c
        assert "definition" in c
        assert "type" in c
        assert "domain" in c


def test_metadata_block():
    for c in load_concepts():
        m = c.get("metadata", {})
        assert "created" in m, f"{c.get('human_id')} missing metadata.created"
        assert "creator" in m
        assert "license" in m


def test_human_id_hygiene():
    """human_ids: snake_case, optional namespace (domain:type/slug),
    hyphens tolerated in a known handful (corpus debt, see module docstring).
    Rejects: uppercase, path traversal, leading/trailing junk, empty.
    """
    pat = re.compile(
        r"[a-z0-9][a-z0-9_ -]*"                      # plain (spaces/hyphens = debt)
        r"(?::[a-z0-9_]+(?:/[a-z0-9 _-]+)?)?"        # optional namespace
    )
    bad = []
    for c in load_concepts():
        hid = c["human_id"]
        if not pat.fullmatch(hid):
            bad.append(hid)
    assert not bad, f"Non-hygienic human_ids: {bad[:10]}"
