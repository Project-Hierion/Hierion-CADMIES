#!/usr/bin/env python3
"""
File: test_standards_layer.py
Tool: CADMIES Unit Tests - Standards Layer (Protocol v1.4.1)
Version: 1.0.0
Status: ACTIVE
License: AGPLv3 with Commons Clause

Machine-checks the World-Class Standards Layer:
- Zulu timestamp discipline in vault prose (ISO 8601, never local time)
- Release notes carry FAIR self-assessments
- Zenodo/ORCID discipline: corpus is DOI-ready
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
VAULT = os.path.join(HERE, "..", "..", "Scientific-Obsidian")

ZULU_RE = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}Z")
BAD_TS = re.compile(r"\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}(?!Z)(?!UTC)\b")


def iter_md(folder):
    for root, dirs, files in os.walk(os.path.join(VAULT, folder)):
        for fn in files:
            if fn.endswith(".md"):
                yield os.path.join(root, fn)


def test_zulu_timestamp_discipline():
    """Timestamp-bearing prose in polished notes uses full Zulu format."""
    offenders = []
    for path in iter_md("Polished-CADMIES"):
        with open(path, errors="ignore") as f:
            text = f.read()
        for m in BAD_TS.finditer(text):
            offenders.append((os.path.basename(path), m.group(0)))
    assert not offenders, f"Non-Zulu timestamps: {offenders[:5]}"


def test_release_notes_have_fair():
    """Polished notes mentioning a release/export carry a FAIR check."""
    release_words = re.compile(r"\b(release|published to zenodo|doi:10\.|exported for dissemination)\b", re.I)
    missing = []
    for path in iter_md("Polished-CADMIES"):
        with open(path, errors="ignore") as f:
            text = f.read()
        if release_words.search(text) and "FAIR" not in text:
            missing.append(os.path.basename(path))
    assert not missing, f"Release notes missing FAIR check: {missing[:5]}"


def test_orcid_only_one():
    """Exactly one ORCID appears across vault + specs (no alias soup)."""
    seen = set()
    for folder in ("Polished-CADMIES", "00-Meta"):
        for path in iter_md(folder):
            with open(path, errors="ignore") as f:
                text = f.read()
            seen |= set(re.findall(r"\b\d{4}-\d{4}-\d{4}-\d{3}[\dX]\b", text))
    specs = os.path.join(HERE, "..", "specs")
    for fn in os.listdir(specs):
        if fn.endswith(".md"):
            with open(os.path.join(specs, fn), errors="ignore") as f:
                seen |= set(re.findall(r"\b\d{4}-\d{4}-\d{4}-\d{3}[\dX]\b", f.read()))
    assert seen == {"0009-0000-8877-2731"}, f"ORCID drift detected: {seen}"
