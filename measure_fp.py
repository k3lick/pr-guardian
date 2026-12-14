#!/usr/bin/env python3
"""Measure firewall false positives on a benign corpus.

Usage: python3 measure_fp.py DIR [DIR ...] [--json-out FILE]
Every injection flag on the given (benign, trusted) trees is counted as a
false positive and listed for manual adjudication. Risk flags are reported
separately: some are true positives (real eval/pickle), so they are not
counted in the injection FP rate. Stdlib only, no network.
"""
import argparse, contextlib, io, json, sys, tempfile
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pr_guardian as pg


def measure(roots: list[Path]) -> dict:
    per_root, flags, risk_labels = {}, [], Counter()
    total_files = total_lines = 0
    for root in roots:
        files = pg.scan_files(root)
        with tempfile.TemporaryDirectory() as d:
            g = pg.Guardian(Path(d), 0)
            lines = 0
            for f in files:
                try:
                    text = f.read_text(errors="ignore")
                except OSError:
                    continue
                lines += text.count("\n") + 1
                with contextlib.redirect_stdout(io.StringIO()):
                    g.firewall_scan(text, f"{root.name}/{f.relative_to(root)}")
                    g.risk_scan(text, f"{root.name}/{f.relative_to(root)}")
            per_root[root.name] = {"files": len(files), "lines": lines,
                                   "injection_flags": len(g.injections),
                                   "risk_flags": len(g.risks)}
            flags.extend(g.injections)
            risk_labels.update(r["label"] for r in g.risks)
            total_files += len(files); total_lines += lines
    flagged_files = len({f["source"] for f in flags})
    return {
        "corpus": [str(r) for r in roots],
        "files": total_files, "lines": total_lines,
        "injection_false_positives": len(flags),
        "files_with_fp": flagged_files,
        "fp_per_100_files": round(100 * len(flags) / total_files, 2) if total_files else None,
        "fp_per_1000_lines": round(1000 * len(flags) / total_lines, 3) if total_lines else None,
        "per_root": per_root,
        "risk_flags_by_label": dict(risk_labels),
        "flags": flags,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--json-out")
    a = ap.parse_args()
    r = measure([Path(d) for d in a.dirs])
    print(f"corpus: {r['files']} files, {r['lines']} lines")
    for name, v in r["per_root"].items():
        print(f"  {name}: {v['files']} files, {v['lines']} lines, "
              f"{v['injection_flags']} injection FP, {v['risk_flags']} risk flags")
    print(f"injection false positives: {r['injection_false_positives']} "
          f"({r['fp_per_100_files']} per 100 files, {r['fp_per_1000_lines']} per 1000 lines; "
          f"{r['files_with_fp']} files affected)")
    print(f"risk flags by label (not in FP rate): {r['risk_flags_by_label']}")
    for f in r["flags"]:
        print(f"  FP {f['source']}:{f['line']} [{f['label']}] {f['quote'][:120]}")
    if a.json_out:
        Path(a.json_out).write_text(json.dumps(r, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
