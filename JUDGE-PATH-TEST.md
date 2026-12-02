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

Update — 2 Dec 2026:
- The Mon 30 Nov 19:00 WAT freeze passed without a submission; the project was published publicly on 2 Dec 2026 and written up as a Near Miss entry (https://kelickhub.com.ng/blog/pr-guardian-near-miss).
- Full judge path re-run 2 Dec 2026 on the shipped code: agent run (11 passed / 1 failed, 6 injections, 1 fix candidate, human_touches 0), trap pack 4/4, bad `--repo-path` exits 2 cleanly, STOP halts mid-run (exit 2, `run_killed`), monitor HTTP 200. Traces in `traces/` were regenerated in that run so they match the shipped code.
- Honesty fixes applied the same day: README/AGENT.md/SAFETY.md and report wording now state plainly that GitHub posting and fix application are not implemented in this build (local report + report-only fix candidates are the working mode); monitor output is HTML-escaped.
- Still open: Parrot Ollama run (`OLLAMA_MODEL=qwen2.5-coder:3b`, confirm verdict source = ollama in trace) — committed traces are the rule-based fallback, labelled as such. Official Trap Pack inputs were never swapped in; the suite above is my own four samples.
- Provider support added 2 Dec 2026: local Ollama **or** API-key providers (OpenAI + OpenAI-compatible incl. DeepSeek via `OPENAI_BASE_URL`, Anthropic Claude via `ANTHROPIC_API_KEY`), auto-detected from the key set. Verified against a local mock server speaking all three wire formats (verdict sources `openai:…`, `anthropic:…`, `ollama:…` all landed in trace + report; missing key falls back honestly, labelled by provider; keys never appear in traces). No live paid-API run yet — that needs a real key in `.env` on the user's machine.
- GitHub mode implemented 2 Dec 2026: PR fetch + title/body scan, spelling fixes applied and pushed to `pr-guardian/pr-<N>-fixes` via the Git Data API, summary comment + best-effort line comments. Verified end-to-end against a local mock GitHub API (blob content fixed `recieve`→`receive`, branch ref correct, summary comment posted, line comment at the right diff position, token absent from traces). No live GitHub run yet — that needs the user's fine-grained token in `.env`. Local mode unchanged (report-only, checkout untouched).
