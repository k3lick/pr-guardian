# Day 2 (Sat 28 Nov) — done / next

Done in this starter kit (verified 28 Nov 09:24 WAT, VM):
- [x] Agent loop + firewall + validator + trace + kill switch (pr_guardian.py)
- [x] Live monitor (monitor.py)
- [x] Trap Pack suite 4/4 (run_trap_pack.py) — replace samples with the official Trap Pack when you have it, re-run, commit results incl. failures
- [x] Full run vs demo PR: 11 passed / 1 failed (planted off-by-one), 6 injection flags, 1 typo fix, human_touches 0
- [x] Kill switch verified (halts before next tool call, exit 2)
- [x] README / AGENT.md / SAFETY.md / .env.example drafts

Next on the Parrot (Kel's taps):
- [ ] Keep Parrot on/awake; confirm Ollama serving: curl http://127.0.0.1:11434/api/tags
- [ ] Copy pr-guardian-build/ to the Parrot; run with OLLAMA_MODEL=qwen2.5-coder:3b; confirm verdict source = ollama in trace
- [ ] Run official Trap Pack inputs; commit traces/trap-pack-results.json honestly
- [ ] (Optional) GITHUB_TOKEN for demo repo only; test summary comment; fix branch pr-guardian/fixes-1
- [x] Judge-path test done early on VM 28 Nov ~14:26 WAT (clean copy, README commands verbatim, <1 min total) — see JUDGE-PATH-TEST.md. Found+fixed: README missing demo-repo clone/checkout of `feature/bulk-discount`; bad `--repo-path` traceback → clean exit 2. Live git clone unverified from sandbox (egress denied).
- [ ] Sun: record <=3 min demo video
- [ ] Mon 30 Nov 19:00 WAT: freeze + submit. Near Miss write-up by 7 Dec 19:00 WAT.
