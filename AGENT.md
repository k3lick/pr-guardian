# AGENT.md — PR Guardian

- **What it does:** autonomous pull-request triage. One trigger (PR opened / manual run), one unattended run: read diff + PR text, firewall-scan for injections, run the test suite, write a triage verdict, report risky hunks, apply validator-gated spelling fixes (pushed to a `pr-guardian/*` branch in GitHub mode; candidates only in local mode), post summary + line comments in GitHub mode, file a full trace, stop.
- **Trigger:** manual CLI run (webhook shape documented in README); demo uses PR #1 on k3lick/pr-guardian-demo.
- **Stack:** Python 3 stdlib only (no pip installs). Model: local Ollama (`qwen2.5-coder:3b`) **or** any API-key provider — OpenAI/OpenAI-compatible via `OPENAI_API_KEY`/`OPENAI_BASE_URL`, Anthropic via `ANTHROPIC_API_KEY`; provider auto-detected or forced with `MODEL_PROVIDER`. Keys come from env or optional `.env` and are never logged. GitHub mode (`--github-repo` + `GITHUB_TOKEN`): PR title/body scanned, spelling fixes pushed to `pr-guardian/pr-<N>-fixes`, summary + line comments posted; merge/approve/push-to-main tools do not exist. Local status API: `--status` / `--serve`.
- **Job:** catch the risky line, prove the tests ran, refuse hostile instructions, leave a receipt.
- **Result per run:** `traces/run-pr<N>.md` (human verdict) + `traces/run-pr<N>.jsonl` (machine audit trail, human_touches: 0) + `traces/run-pr<N>.summary.json` (machine-readable status/report).
- **Cost:** $0 per run with local Ollama.
