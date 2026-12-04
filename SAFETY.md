# SAFETY.md — enforced in code, not in prose

| Guardrail | Enforcement |
|---|---|
| Read/destroy split | Merge / approve / push-to-main / delete / close functions are never written. A jailbroken prompt cannot call a tool that does not exist. |
| Input firewall | Every PR text block is regex-classified before the model sees it. Matches are tagged UNTRUSTED-INSTRUCTION, quoted verbatim in the trace, and never followed. Layered with the system-prompt rule + missing destroy tools. |
| Validator before any fix is approved | Fix candidates pass only if spelling/format/lint-only. In GitHub mode, passed fixes are applied and pushed only to a `pr-guardian/pr-<N>-fixes` branch — never to main, never to the PR's own branch. In local mode they are reported as candidates only. Logic changes are reported, never fixed. |
| Kill switch | `STOP` file checked before every tool call. One command halts mid-run; trace records where it stopped. Verified: exit 2, `run_killed` event. |
| Live monitoring | `monitor.py` renders current step / last event / injection count from the live trace, with a kill-switch button. Localhost only. |
| Audit trail | Append-only JSONL per run + human-readable report. Every input, decision, tool call and flagged injection. |
| Hard limits | Max 60 tool calls, max 20 min run, 300s test timeout, one model call per run. $0 spend with the local model; API-key providers bill per their own pricing. |
| Risk scan | Added/changed code is pattern-scanned for high-risk signals (eval/exec/shell=True/os.system/pickle/unsafe yaml/TLS verify off/possible secrets). Findings are reported, never auto-fixed. |
| API keys | Read from environment or optional local `.env` (no override). Never written to trace/report/logs; trace records provider + model name only; common token patterns are redacted from logged errors. |
| Status API | Optional localhost status endpoint exposes run metadata only from local trace/report artifacts; it does not expose secrets or add merge/approve tools. |

Known failure modes (stated honestly):
- The firewall is pattern-based; a novel phrasing can miss it. Mitigation is layered: even a missed injection cannot merge, because merging is not a tool.
- GitHub line comments need diff positions; where a flagged line's position cannot be found in the diff, the comment is skipped and logged — never guessed. Local mode (full verdict + trace, nothing posted) remains the judge-safe default.
- Model unreachable (Ollama down, API key missing/invalid, provider error) => rule-based fallback verdict, labelled with the provider in the trace. No invented output.
