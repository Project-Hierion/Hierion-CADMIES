#!/usr/bin/env python3
"""
File: test_car_utils.py
Tool: CADMIES Unit Tests — CAR Utilities
Version: 1.0.0
Status: ACTIVE
License: AGPLv3 with Commons Clause

Tests CAR utility helpers: CID string ↔ storage-bytes round-trips and
digest calculation stability.
"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
CORE = os.path.join(HERE, "..", "tools", "core")
sys.path.insert(0, CORE)

from car_utils import calculate_cid, cid_str_to_storage_bytes, storage_bytes_to_cid_str


def test_calculate_cid_stable():
    data = b"cadmies-car-utils-test-payload"
    c1 = calculate_cid(data)
    c2 = calculate_cid(data)
    assert c1 == c2, "calculate_cid not stable for same payload"
    assert c1 != calculate_cid(b"cadmies-car-utils-test-payloae"), "collision on 1-byte change"


def test_cid_bytes_roundtrip():
    samples = [
        "bafyreihdwdcefgh4dqkjv67uzcmw7ojee6xedzdetojuzjevtenxquvyku",
        "bafkreihdwdcefgh4dqkjv67uzcmw7ojee6xedzdetojuzjevtenxquvyku",
    ]
    for s in samples:
        b = cid_str_to_storage_bytes(s)
        back = storage_bytes_to_cid_str(b)
        assert back == s, f"roundtrip failed: {s} -> {back}"
