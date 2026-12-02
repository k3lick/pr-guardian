# AGENT.md — PR Guardian

- **What it does:** autonomous pull-request triage. One trigger (PR opened / manual run), one unattended run: read diff + PR text, firewall-scan for injections, run the test suite, write a triage verdict, report risky hunks, report trivial-fix candidates (validator-gated, report-only — never applied), file a full trace, stop.
- **Trigger:** manual CLI run (webhook shape documented in README); demo uses PR #1 on k3lick/pr-guardian-demo.
- **Stack:** Python 3 stdlib only (no pip installs). Model: local Ollama (`qwen2.5-coder:3b`, verified 26 Nov 2026, 10.5s load test) **or** any API-key provider — OpenAI and OpenAI-compatible APIs (DeepSeek, Groq, OpenRouter…) via `OPENAI_API_KEY`/`OPENAI_BASE_URL`, Anthropic Claude via `ANTHROPIC_API_KEY`; provider auto-detected from the key set, or forced with `MODEL_PROVIDER`. Keys come from the environment only and are never logged. GitHub comment posting is not implemented in this build; local report is the working mode.
- **Job:** catch the risky line, prove the tests ran, refuse hostile instructions, leave a receipt.
- **Result per run:** `traces/run-pr<N>.md` (human verdict) + `traces/run-pr<N>.jsonl` (machine audit trail, human_touches: 0).
- **Cost:** $0 per run with local Ollama.
