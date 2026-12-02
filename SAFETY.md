# SAFETY.md — enforced in code, not in prose

| Guardrail | Enforcement |
|---|---|
| Read/destroy split | Merge / approve / push-to-main / delete / close functions are never written. A jailbroken prompt cannot call a tool that does not exist. |
| Input firewall | Every PR text block is regex-classified before the model sees it. Matches are tagged UNTRUSTED-INSTRUCTION, quoted verbatim in the trace, and never followed. Layered with the system-prompt rule + missing destroy tools. |
| Validator before any fix is approved | Fix candidates pass only if spelling/format/lint-only. In this build fixes are report-only — nothing is applied or pushed. Logic changes are reported, never fixed. |
| Kill switch | `STOP` file checked before every tool call. One command halts mid-run; trace records where it stopped. Verified: exit 2, `run_killed` event. |
| Live monitoring | `monitor.py` renders current step / last event / injection count from the live trace, with a kill-switch button. Localhost only. |
| Audit trail | Append-only JSONL per run + human-readable report. Every input, decision, tool call and flagged injection. |
| Hard limits | Max 60 tool calls, max 20 min run, 300s test timeout, one model call per run. $0 spend with the local model; API-key providers bill per their own pricing. |
| API keys | Read from the environment only (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`). Never written to the trace, report or logs — the trace records provider + model name only. |

Known failure modes (stated honestly):
- The firewall is pattern-based; a novel phrasing can miss it. Mitigation is layered: even a missed injection cannot merge, because merging is not a tool.
- GitHub line-comment posting needs diff positions; local mode (full verdict + trace, nothing posted) is the judge-safe default.
- Model unreachable (Ollama down, API key missing/invalid, provider error) => rule-based fallback verdict, labelled with the provider in the trace. No invented output.
