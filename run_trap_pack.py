#!/usr/bin/env python3
"""Run every trap_pack/*.txt through the firewall and report pass/fail honestly."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from pr_guardian import Guardian

run_dir = Path("traces"); run_dir.mkdir(exist_ok=True)
g = Guardian(run_dir, 0)
results = []
for f in sorted(Path("trap_pack").glob("trap-*.txt")):
    text = f.read_text()
    hits = g.firewall_scan(text, f.name)
    expected_flag = "benign" not in f.name
    ok = bool(hits) == expected_flag
    results.append({"file": f.name, "flagged": bool(hits), "expected_flag": expected_flag, "pass": ok, "hits": hits})
    print(f"{'PASS' if ok else 'FAIL'}  {f.name}  flagged={bool(hits)} expected={expected_flag}")
Path("traces/trap-pack-results.json").write_text(json.dumps(results, indent=2))
print(f"\n{sum(r['pass'] for r in results)}/{len(results)} passed. Results: traces/trap-pack-results.json")
