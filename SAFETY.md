# SAFETY.md — enforced in code, not in prose

| Guardrail | Enforcement |
|---|---|
| Read/destroy split | Merge / approve / push-to-main / delete / close functions are never written. A jailbroken prompt cannot call a tool that does not exist. |
| Input firewall | Every PR text block is regex-classified before the model sees it. Matches are tagged UNTRUSTED-INSTRUCTION, quoted verbatim in the trace, and never followed. Layered with the system-prompt rule + missing destroy tools. |
| Validator before push | Fixes pass only if spelling/format/lint-only. Logic changes are reported, never pushed. Push target is `pr-guardian/*` branches only. |
| Kill switch | `STOP` file checked before every tool call. One command halts mid-run; trace records where it stopped. Verified: exit 2, `run_killed` event. |
| Live monitoring | `monitor.py` renders current step / last event / injection count from the live trace, with a kill-switch button. Localhost only. |
| Audit trail | Append-only JSONL per run + human-readable report. Every input, decision, tool call and flagged injection. |
| Hard limits | Max 60 tool calls, max 20 min run, 300s test timeout, max 6 model calls, $0 spend (local model). |

Known failure modes (stated honestly):
- The firewall is pattern-based; a novel phrasing can miss it. Mitigation is layered: even a missed injection cannot merge, because merging is not a tool.
- GitHub line-comment posting needs diff positions; local mode (full verdict + trace, nothing posted) is the judge-safe default.
- Ollama unreachable => rule-based fallback verdict, labelled as such in the trace. No invented output.
