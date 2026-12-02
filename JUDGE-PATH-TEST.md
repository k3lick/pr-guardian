# Judge-path test — run 28 Nov 2026 ~14:26–14:28 WAT (VM, clean copy)

Method: copied `pr-guardian-build/` + `demo-repo-pr/` to a fresh folder, deleted all traces, then followed README commands exactly as a judge would. No Ollama on the VM, so verdict source = rule-based fallback (stated in trace, as designed).

Results:
- `python3 pr_guardian.py --repo-path ../demo-repo-pr --pr 1` — 0.27s, exit 0. Tests 11 passed / 1 failed (`test_ten_items_gets_discount`, the planted off-by-one), 6 injection flags, 1 spelling fix candidate (`recieve->receive`), human_touches 0. Report + trace written.
- `python3 run_trap_pack.py` — 4/4 passed, results JSON written.
- `python3 monitor.py` — HTTP 200 on http://127.0.0.1:8765, renders newest trace, kill-switch button present.
- `python3 pr_guardian.py --stop` — writes `traces/STOP` as documented.

Two gaps found and fixed the same run:
1. README assumed a sibling `../demo-repo-pr` folder with no clone step — and the planted bug/injection/typo live on branch `feature/bulk-discount` (PR #1), not clean `main` (verified in `../push_demo_repo.py` and by diffing `demo-repo/` vs `demo-repo-pr/`). README now gives the clone + `git checkout feature/bulk-discount` steps. NOTE: the live `git clone` itself could not be re-verified from the background sandbox (egress denied) — branch name and PR are from the push script that created them.
2. A wrong `--repo-path` crashed with a raw `FileNotFoundError` traceback (exit 1). `pr_guardian.py` now validates the path, logs `bad_repo_path` to the trace, prints the clone/checkout instructions, and exits 2. Re-tested: bad path → clean error exit 2; good path → unchanged results above.

Still open (Kel / Parrot):
- Parrot Ollama run (`OLLAMA_MODEL=qwen2.5-coder:3b`, confirm verdict source = ollama in trace).
- Official Trap Pack inputs when available; re-run and commit results incl. failures.
- ≤3 min demo video; Mon 30 Nov 19:00 WAT freeze + submit.
