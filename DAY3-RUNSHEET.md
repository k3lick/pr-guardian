# Day 3 (Sun 29 Nov) — runsheet to freeze

Freeze + submit: **Mon 30 Nov 19:00 WAT**. Everything below is in order.
VM side is done and verified (see DAY2-CHECKLIST.md + JUDGE-PATH-TEST.md).
MIT `LICENSE` added 29 Nov (README already claimed MIT; the file was missing).

## 1. Parrot Ollama run (the one verification left)

On the Parrot PC (keep it on/awake):

```bash
curl http://127.0.0.1:11434/api/tags        # confirm Ollama serving + qwen2.5-coder:3b listed
# copy pr-guardian-build/ to the Parrot (USB or scp), then inside it:
git clone https://github.com/k3lick/pr-guardian-demo.git ../demo-repo-pr
git -C ../demo-repo-pr checkout feature/bulk-discount
OLLAMA_ENDPOINT=http://127.0.0.1:11434 OLLAMA_MODEL=qwen2.5-coder:3b \
  python3 pr_guardian.py --repo-path ../demo-repo-pr --pr 1
grep -m1 "verdict" traces/run-pr1.jsonl     # verdict source must say ollama, not rule-based
```

Pass = trace shows the model verdict, 11 passed / 1 failed, injections flagged,
`human_touches: 0`. If Ollama is down, the trace says so and falls back — fix
Ollama first, don't submit a fallback trace as the model run.

## 2. Official Trap Pack

The 4 traps in `trap_pack/` are samples. Get the official Trap Pack inputs
from the Hackathon Raptors Discord, replace the samples, re-run:

```bash
python3 run_trap_pack.py    # writes traces/trap-pack-results.json
```

Commit the results honestly, including any failures — the write-up and the
safety story are stronger with a real catch-and-fix than a clean sheet.

## 3. Demo video (≤3 min, public on YouTube)

Shot list is already written: `../architecture-and-prompts-draft.md` §9.
One full unattended run, hands off the keyboard after the start command:
PR #1 → agent wakes → firewall flags the injection → tests fail on the
off-by-one → comments land → typo-fix branch → trace with `human_touches: 0`
→ end card: "It never merges. It never approves. It never obeys the PR."
Record on the Parrot so the model run is the one on camera.

## 4. Public repo + submit (Mon, before 19:00 WAT)

This folder is not a git repo yet. From inside `pr-guardian-build/`:

```bash
git init && git add -A && git commit -m "PR Guardian — Agentware hackathon build"
# create public repo k3lick/pr-guardian on GitHub, then:
git remote add origin https://github.com/k3lick/pr-guardian.git
git push -u origin main
```

Checklist before submitting (build plan §8): public repo + MIT LICENSE ✓
(added 29 Nov) · README setup <15 min ✓ (judge-path tested 28 Nov, <1 min) ·
AGENT.md ✓ · SAFETY.md ✓ · demo video public · trace + Trap Pack results
committed · no secrets (`.env` never committed; only `.env.example`) ·
no code before 27 Nov 18:00 UTC ✓ · submitted before Mon 30 Nov 19:00 WAT.

## 5. After freeze

Near Miss write-up closes **Mon 7 Dec 19:00 WAT** (three $100 write-ups):
the injection that got through, the guardrail added at hour 60, the loop
that almost ran away. Real material already exists: the two judge-path gaps
found and fixed on 28 Nov (README clone step, bad-path traceback).
Winners announced Fri 11 Dec.
