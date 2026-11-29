#!/usr/bin/env python3
"""Validate both the owner-signed core and the APK-bundled v1.1 extension."""
import collections
import json
import math
from pathlib import Path

assets = Path("app/src/main/assets")
paths = [assets / "problem_bank.json", assets / "expanded_problems.json"]
problems = []
for path in paths:
    assert path.stat().st_size <= 256 * 1024, path
    bank = json.loads(path.read_text(encoding="utf-8"))
    assert bank["schema_version"] == 1
    assert isinstance(bank["revision"], int) and bank["revision"] >= 1
    entries = bank["problems"]
    assert 12 <= len(entries) <= 500, path
    for p in entries:
        assert p["level"] in ("foundation", "standard", "advanced"), p
        assert 3 <= len(p["id"]) <= 80
        assert 5 <= len(p["prompt"]) <= 1000
        assert 3 <= len(p["latex"]) <= 1500
        assert p["latex"].count("{") == p["latex"].count("}"), p["id"]
        assert p["latex"].count("\\left") == p["latex"].count("\\right"), p["id"]
        assert math.isfinite(float(p["answer"]))
        assert math.isfinite(float(p["tolerance"])) and 0 < float(p["tolerance"]) <= 1
        assert 3 <= len(p["hint"]) <= 500
    problems.extend(entries)

ids = [p["id"] for p in problems]
assert len(ids) == len(set(ids)), "Duplicate exercise IDs across banks"
levels = collections.Counter(p["level"] for p in problems)
assert len(problems) == 540, f"Expected 540 exercises, received {len(problems)}"
assert all(levels[level] == 180 for level in ("foundation", "standard", "advanced")), levels
print(f"MathGate v1.1 bank verified: {len(problems)} exercises; {dict(levels)}")
