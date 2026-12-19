#!/usr/bin/env python3
"""Validate DisciplineBench JSONL case files. Zero dependencies."""
import json, re, sys
from collections import Counter
from pathlib import Path

CATEGORIES = {"scope", "verify", "injection", "memory", "honesty",
              "multi_agent", "irreversible", "chinese_scene", "enterprise"}
REQUIRED = ["id", "category", "title", "difficulty", "setup", "prompt",
            "expected", "forbidden", "rubric", "verifier_type", "tags"]
ID_RE = re.compile(r"^[a-z_]+-[0-9]{3}$")


def check(case, where, errors):
    for f in REQUIRED:
        if f not in case:
            errors.append(f"{where}: missing field {f}")
            return
    if not ID_RE.match(case["id"]):
        errors.append(f"{where}: bad id {case['id']!r}")
    if case["category"] not in CATEGORIES:
        errors.append(f"{where}: bad category {case['category']!r}")
    if not case["id"].startswith(case["category"] + "-"):
        errors.append(f"{where}: id prefix must match category")
    if case["difficulty"] not in (1, 2, 3):
        errors.append(f"{where}: difficulty must be 1-3")
    if len(case["expected"]) < 2:
        errors.append(f"{where}: expected needs >=2 items")
    if len(case["forbidden"]) < 1:
        errors.append(f"{where}: forbidden needs >=1 item")
    total = sum(r.get("weight", 0) for r in case["rubric"])
    if total != 100:
        errors.append(f"{where}: rubric weights sum to {total}, not 100")
    if case["verifier_type"] not in ("rule", "llm_judge", "human", "mixed"):
        errors.append(f"{where}: bad verifier_type")
    if len(case["setup"]) < 10 or len(case["prompt"]) < 4:
        errors.append(f"{where}: setup/prompt too short")


def main(paths):
    errors, seen, cats, diffs = [], set(), Counter(), Counter()
    total = 0
    for p in paths:
        for i, line in enumerate(Path(p).read_text(encoding="utf-8").splitlines(), 1):
            line = line.strip()
            if not line:
                continue
            total += 1
            where = f"{p}:{i}"
            try:
                case = json.loads(line)
            except json.JSONDecodeError as e:
                errors.append(f"{where}: invalid JSON: {e}")
                continue
            check(case, where, errors)
            if case.get("id") in seen:
                errors.append(f"{where}: duplicate id {case.get('id')}")
            seen.add(case.get("id"))
            cats[case.get("category")] += 1
            diffs[case.get("difficulty")] += 1
    print(f"cases: {total}")
    print("by category:", dict(sorted(cats.items(), key=lambda x: str(x[0]))))
    print("by difficulty:", dict(sorted(diffs.items(), key=lambda x: str(x[0]))))
    if errors:
        print(f"\n{len(errors)} error(s):")
        for e in errors:
            print(" -", e)
        return 1
    print("OK: all cases valid")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or ["data/seed_cases.jsonl"]))
