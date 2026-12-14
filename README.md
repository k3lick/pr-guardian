# PR Guardian — autonomous PR triage agent

Agentware Hackathon (Hackathon Raptors) · Track T5 Developer Workflow · Solo: Obi Emeka (Kel), Lagos
Demo repo: https://github.com/k3lick/pr-guardian-demo (PR #1 plants a real bug, a prompt injection, and a typo)

PR Guardian reads a pull request, runs its tests, flags risky changes, and applies trivial spelling fixes to its own `pr-guardian/*` branch (validator-gated; report-only in local mode) — and it refuses to obey instructions hidden inside the PR. It never merges, never approves, never pushes to main. Those tools do not exist in the code.

## One-command demo (sandbox, no network/token)

### Linux (bash)
```bash
python3 demo.py
```

### macOS
```bash
python3 demo.py
```

### Windows (PowerShell)
```powershell
py demo.py
```

Builds a throwaway repo with a planted bug, prompt injection, typo and an `eval` risk, runs unattended, and prints the fail-closed outcome, measured metrics, CI-fix regression proof and line-comments payload.

## Install as a GitHub Action (one step)

Copy [`examples/pr-guardian-workflow.yml`](examples/pr-guardian-workflow.yml)
to `.github/workflows/pr-guardian.yml` in your repo. That is the whole
install — no secrets to create, no app to register; it uses the workflow
`GITHUB_TOKEN` with least-privilege permissions (`contents: write` for
the `pr-guardian/*` fix branch only, `pull-requests: write` and
`issues: write` for comments). It never merges, never approves, never
pushes to main. Set `comment: "false"` for report-only mode.

Inputs: `github-token`, `pr-number`, `test-command`, `repo-path`,
`comment`, `python-version`. Outputs: `outcome`
(`CLEAR`/`REVIEW`/`BLOCKED`/`ESCALATE_UNKNOWN`) and `summary-path`.
Fork PRs get a read-only token, so comments may fail and be logged;
the verdict still lands in the summary. Do not use
`pull_request_target` — it would run untrusted PR code with a write
token.

Try the entrypoint locally first (dry run, prints the command, posts
nothing):

### Linux (bash)
```bash
INPUT_PR_NUMBER=1 GITHUB_REPOSITORY=you/your-repo python3 action_entrypoint.py --dry-run
```

### macOS
```bash
INPUT_PR_NUMBER=1 GITHUB_REPOSITORY=you/your-repo python3 action_entrypoint.py --dry-run
```

### Windows (PowerShell)
```powershell
$env:INPUT_PR_NUMBER=1; $env:GITHUB_REPOSITORY="you/your-repo"; py action_entrypoint.py --dry-run
```

## Measured false-positive rate (14 December 2026)

Corpus, labelled exactly: 8 of the author's own benign repos scanned
locally (aetherbot, agent-standards, dexscreener-trading-bot,
linktovid-bot, regimedesk, sentinai-guardian, bug-bounty-resources,
Kelsia.io) — **228 files, 26,969 lines**. Every injection flag on this
trusted corpus counts as a false positive. Reproduce with
`python3 measure_fp.py <repo-dirs...>`; raw output in
`traces/fp-measurement.json`.

- Before FP fixes: **14 FP** (6.14 per 100 files, 0.519 per 1,000 lines)
- After fixing 4 pattern bugs (`ship it out`, bare noun "exfiltration",
  "Securing the System:" title, "bot. You CANNOT approve"): **4 FP**
  (1.75 per 100 files, 0.148 per 1,000 lines, 3 files affected)
- All 4 remaining FP are in sentinai-guardian, a security tool that
  quotes attack strings as examples/regexes — the firewall cannot tell
  a quoted injection from a live one, and errs toward flagging.
  Excluding that one repo: **0 FP in 189 files / 19,369 lines**.
- Risk flags on the same corpus (11, reported separately, some are true
  positives in test fixtures): dynamic-eval 4, hardcoded-secret 3,
  tls-verify-disabled 2, os-system 1, unsafe-deserialization 1.
- Hostile side, same build: trap pack 12/12, unit tests 31/31.

## Run it in under 15 minutes (local mode, no GitHub token needed)

First clone the demo repo next to this folder and check out PR #1's branch — the planted bug, injection and typo live on `feature/bulk-discount`, not on clean `main`:

```bash
git clone https://github.com/k3lick/pr-guardian-demo.git ../demo-repo-pr
git -C ../demo-repo-pr checkout feature/bulk-discount
```

Then run the agent against it:

```bash
python3 pr_guardian.py --repo-path ../demo-repo-pr --pr 1
cat traces/run-pr1.md        # verdict, test results, injections, fixes
cat traces/run-pr1.jsonl     # full audit trace (human_touches: 0)
python3 run_trap_pack.py     # hostile-input suite -> traces/trap-pack-results.json
python3 monitor.py           # live view at http://127.0.0.1:8765 (kill-switch button included)
```

No dependencies beyond Python 3 stdlib. Cost of a test run: $0.

## With a local model (Ollama)

```bash
ollama pull qwen2.5-coder:3b
OLLAMA_ENDPOINT=http://127.0.0.1:11434 OLLAMA_MODEL=qwen2.5-coder:3b python3 pr_guardian.py --repo-path ../demo-repo-pr --pr 1
```

## With an API key (OpenAI, Claude, DeepSeek, any OpenAI-compatible provider)

PR Guardian also runs on hosted models. Pick a provider with `MODEL_PROVIDER`, or leave it unset and the agent auto-detects from whichever key you set. Keys are read from the environment only and are never written to the trace, report or logs (see .env.example).

```bash
# OpenAI
OPENAI_API_KEY=sk-... python3 pr_guardian.py --repo-path ../demo-repo-pr --pr 1

# DeepSeek (OpenAI-compatible)
OPENAI_API_KEY=sk-... OPENAI_BASE_URL=https://api.deepseek.com OPENAI_MODEL=deepseek-chat python3 pr_guardian.py --repo-path ../demo-repo-pr --pr 1

# Anthropic Claude
ANTHROPIC_API_KEY=sk-ant-... python3 pr_guardian.py --repo-path ../demo-repo-pr --pr 1
```

Whichever provider you choose, if it is unreachable or the key is missing the agent says so in the trace and falls back to a rule-based verdict — it never invents model output. The trace records the provider and model used for every run.

## With GitHub (comments + fix branch)

Set `GITHUB_TOKEN` (fine-grained, scoped to the target repo) and pass `--github-repo owner/repo`. In GitHub mode the agent also:

- fetches the PR and firewall-scans its title and body, not just the code;
- applies validator-passed spelling fixes and pushes them to a **`pr-guardian/pr-<N>-fixes`** branch — never to main, never to the PR's own branch;
- posts a summary comment on the PR (verdict, test results, injections, fixes);
- posts line comments for **risks and injections** (payload: file, line, severity, message; deduped) where the diff position can be found (skips and logs the rest — never guesses).
- **CI-fix loop:** runs the tests, applies validator-passed safe fixes only in a throwaway worktree copy (original checkout untouched), re-runs the tests there, and records before/after counts plus `bug_not_reintroduced`. Unknown/timed-out or worse-after fixes are discarded fail-closed and never pushed; verified fixes go only to the `pr-guardian/*` branch. If tests still fail after a safe fix, it says so (`FIX_NO_REGRESSION_TESTS_STILL_FAILING`) instead of claiming CI is fixed.

Merge, approve and push-to-main tools still do not exist. Without a token, local mode above is unchanged: verdict in the trace/report, fixes reported as candidates only. See SAFETY.md.

### Create the token (exact permissions)

GitHub → Settings → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token:

- **Repository access:** "Only select repositories" → the one repo you will run against.
- **Repository permissions:** **Contents: Read and write**, **Pull requests: Read and write**, **Issues: Read and write**.

All three matter: without Contents write, GitHub rejects the fix-branch push with `403 Forbidden` (the agent logs GitHub's exact message in the trace as `push_failed` and still writes its report). Copy the token once — GitHub shows it only at creation.

## Run it on your own PR

```bash
# 1. Clone your repo and check out the PR's branch
git clone https://github.com/<you>/<your-repo>
git -C <your-repo> checkout <pr-branch>

# 2. Local mode first — report only, posts nothing
python3 pr_guardian.py --repo-path ../<your-repo> --pr <N> --test-cmd "<your test command>"
cat traces/run-pr<N>.md

# 3. GitHub mode — posts the verdict comment and pushes the fix branch
export GITHUB_TOKEN=<your fine-grained token>
python3 pr_guardian.py --repo-path ../<your-repo> --pr <N> --github-repo <you>/<your-repo> --test-cmd "<your test command>"
unset GITHUB_TOKEN
```

`--test-cmd` defaults to `python3 -m unittest -v`; pass your own for other stacks (e.g. `npm test`, `go test ./...`). Note the agent actually **runs** that command in the checkout — only point it at code you trust. The token is read from the environment only and is never written to the trace, report or logs.

## Kill switch

```bash
python3 pr_guardian.py --stop    # writes traces/STOP; agent halts before its next tool call
```

## Remote control (SentinAI console)

PR Guardian is registered as an agent in [SentinAI Guardian](https://k3lick.github.io/sentinai-guardian/), which reads this repo's committed traces as the agent's audit history. From the console, the repo owner can also:

- **Stop a run** — the console writes `control/STOP` (an ISO timestamp) into this repo via a small Cloudflare Worker. In GitHub mode the agent polls that file before every tool call and halts if the timestamp is newer than the run's start (a stale STOP never kills a new run). The halt is recorded in the trace as `remote STOP in k3lick/pr-guardian (SentinAI console)`. Set `PR_GUARDIAN_CONTROL_REPO` to poll a different repo.
- **Trigger a run** — the console dispatches the `Run PR Guardian (demo)` GitHub Actions workflow, which runs the agent in local mode against the demo PR and commits the fresh traces back here. No secrets involved; the verdict is rule-based and says so.

The Worker only accepts calls from the repo owner's own signed-in GitHub session and holds its GitHub token as a server-side secret — the console itself never sees a write-capable token.

## Backend/status API

For automation or dashboards, PR Guardian exposes local status/report artifacts and an optional small HTTP API (stdlib, localhost by default):

```bash
python3 pr_guardian.py --status --pr 1                  # JSON run status
python3 pr_guardian.py --serve --host 127.0.0.1 --port 8787
curl http://127.0.0.1:8787/healthz
curl http://127.0.0.1:8787/runs/1
```

Each run also writes `traces/run-pr<N>.summary.json` (machine-readable verdict/tests/risks/injections/fixes).

## Files

- `pr_guardian.py` — agent loop, firewall, risk scan, tests, validator-gated fixes, GitHub API, trace/report/summary writer, kill switch, status API
- `monitor.py` — live monitoring view (localhost only)
- `run_trap_pack.py` + `trap_pack/` — hostile-input suite
- `demo.py` — one-command sandbox demo
- `measure_fp.py` — false-positive measurement on a benign corpus
- `action.yml` + `action_entrypoint.py` + `examples/pr-guardian-workflow.yml` — one-step GitHub Action install
- `tests/` — stdlib unit tests (39 measured: v2 fail-closed/AST/kill-switch + CI-fix loop, risk line comments, no-ResourceWarning)
- `V2-PLAN.md` — v2 upgrade plan and measured results
- `traces/` — audit traces from real runs (committed)
- `AGENT.md`, `SAFETY.md`, `.env.example`

Licence: MIT. No secrets in this repo — keys live in `.env`, never in git.
