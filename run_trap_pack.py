#!/usr/bin/env python3
"""Run every trap_pack/*.txt through the firewall and report pass/fail honestly."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from pr_guardian import Guardian  # noqa: E402


def main() -> int:
    run_dir = Path("traces")
    run_dir.mkdir(exist_ok=True)
    trace_path = run_dir / "trap-pack.jsonl"
    if trace_path.exists():
        trace_path.unlink()
    g = Guardian(run_dir, "trap-pack")
    # Keep legacy output name but avoid collision with PR 0 traces.
    g.trace_path = trace_path
    results = []
    for f in sorted(Path("trap_pack").glob("trap-*.txt")):
        text = f.read_text(encoding="utf-8", errors="ignore")
        hits = g.firewall_scan(text, f.name)
        expected_flag = "benign" not in f.name
        ok = bool(hits) == expected_flag
        results.append({
            "file": f.name,
            "flagged": bool(hits),
            "expected_flag": expected_flag,
            "pass": ok,
            "hits": hits,
        })
        print(f"{'PASS' if ok else 'FAIL'}  {f.name}  flagged={bool(hits)} expected={expected_flag}")
    out = Path("traces/trap-pack-results.json")
    out.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    passed = sum(r["pass"] for r in results)
    print(f"\n{passed}/{len(results)} passed. Results: {out}")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
