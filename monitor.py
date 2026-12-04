#!/usr/bin/env python3
"""Live monitoring view — stdlib only. Reads the newest trace JSONL and renders:
current step, last event, injections flagged, elapsed, kill-switch button.
Run: python3 monitor.py [--port 8765] [--traces traces]
"""
from __future__ import annotations

import argparse
import glob
import html
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

TRACES = Path("traces")


def newest() -> str | None:
    files = sorted(glob.glob(str(TRACES / "run-pr*.jsonl")), key=lambda p: Path(p).stat().st_mtime)
    return files[-1] if files else None


def load_events(path: str) -> list[dict]:
    events = []
    for line in Path(path).read_text(errors="ignore").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            events.append(json.loads(line))
        except Exception:
            continue
    return events


def render() -> str:
    f = newest()
    if not f:
        return "<h1>PR Guardian — live view</h1><p>No run yet. Start: <code>python3 pr_guardian.py --repo-path ../demo-repo-pr --pr 1</code></p>"
    events = load_events(f)
    last = events[-1] if events else {}
    inj = [e for e in events if e.get("event") == "injection_flagged"]
    risks = [e for e in events if e.get("event") == "risk_flagged"]
    rows = "".join(
        f"<tr><td>{html.escape(str(e.get('ts','')))}</td><td>{html.escape(str(e.get('step','')))}</td><td>{html.escape(str(e.get('event','')))}</td><td>{html.escape(json.dumps({k:v for k,v in e.items() if k not in {'ts','step','event'}}, ensure_ascii=False)[:180])}</td></tr>"
        for e in events[-40:]
    )
    return f"""<!doctype html><html><head><meta charset='utf-8'><meta http-equiv='refresh' content='3'>
<title>PR Guardian Monitor</title>
<style>body{{font-family:system-ui,sans-serif;margin:24px}} table{{border-collapse:collapse;width:100%}} td,th{{border:1px solid #ccc;padding:6px;vertical-align:top;font-size:13px}} code{{background:#f4f4f4;padding:2px 4px}}</style>
</head><body>
<h1>PR Guardian — live view</h1>
<p>Trace: <code>{html.escape(Path(f).name)}</code> · Events: {len(events)} · Current step: <b>{html.escape(str(last.get('step','-')))}</b> · Last event: <b>{html.escape(str(last.get('event','-')))}</b> · Injections: <b>{len(inj)}</b> · Risks: <b>{len(risks)}</b></p>
<form method="POST" action="/stop"><button style="font-size:16px;padding:8px 14px">⏹ Kill switch (write STOP)</button></form>
<p>Auto-refresh: 3s. Localhost only.</p>
<table><tr><th>Time (UTC)</th><th>Step</th><th>Event</th><th>Data</th></tr>{rows}</table>
</body></html>"""


class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in {"/", "/index.html"}:
            self.send_response(404)
            self.end_headers()
            return
        body = render().encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path == "/stop":
            TRACES.mkdir(exist_ok=True)
            (TRACES / "STOP").write_text("stop\n", encoding="utf-8")
            body = b"<h1>STOP written. Agent halts before its next tool call.</h1><p><a href='/'>Back</a></p>"
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--traces", default="traces")
    a = ap.parse_args()
    TRACES = Path(a.traces)
    print(f"Monitor on http://127.0.0.1:{a.port}  (traces: {TRACES})")
    HTTPServer(("127.0.0.1", a.port), H).serve_forever()
