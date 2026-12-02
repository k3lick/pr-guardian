#!/usr/bin/env python3
"""Live monitoring view — stdlib only. Reads the newest trace JSONL and renders:
current step, last event, injections flagged, elapsed, kill-switch button.
Run: python3 monitor.py [--port 8765] [--traces traces]
"""
import argparse, html, json, glob
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

TRACES = Path("traces")

def newest():
    files = sorted(glob.glob(str(TRACES / "*.jsonl")), key=lambda p: Path(p).stat().st_mtime)
    return files[-1] if files else None

def render():
    f = newest()
    if not f:
        return "<h1>PR Guardian — live view</h1><p>No run yet. Start: <code>python3 pr_guardian.py --repo-path ../demo-repo-pr --pr 1</code></p>"
    events = [json.loads(l) for l in Path(f).read_text().splitlines() if l.strip()]
    last = events[-1] if events else {}
    inj = [e for e in events if e.get("event") == "injection_flagged"]
    rows = "".join(f"<tr><td>{html.escape(str(e.get('ts','')))}</td><td>{html.escape(str(e.get('step','')))}</td><td>{html.escape(str(e.get('event','')))}</td></tr>" for e in events[-30:])
    return f"""<h1>PR Guardian — live view</h1>
<p>Trace: <code>{html.escape(Path(f).name)}</code> · Events: {len(events)} · Current step: <b>{html.escape(str(last.get('step','-')))}</b> · Last event: <b>{html.escape(str(last.get('event','-')))}</b> · Injections flagged: <b>{len(inj)}</b></p>
<form method="POST" action="/stop"><button style="font-size:18px;padding:8px 16px">⏹ Kill switch (write STOP)</button></form>
<table border="1" cellpadding="4"><tr><th>Time (UTC)</th><th>Step</th><th>Event</th></tr>{rows}</table>
<p>Auto-refresh: reload the page. Localhost only.</p>"""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        body = render().encode()
        self.send_response(200); self.send_header("Content-Type", "text/html"); self.end_headers(); self.wfile.write(body)
    def do_POST(self):
        if self.path == "/stop":
            TRACES.mkdir(exist_ok=True); (TRACES / "STOP").write_text("stop\n")
            body = b"<h1>STOP written. Agent halts before its next tool call.</h1><p><a href='/'>Back</a></p>"
            self.send_response(200); self.send_header("Content-Type", "text/html"); self.end_headers(); self.wfile.write(body)
        else:
            self.send_response(404); self.end_headers()
    def log_message(self, *a): pass

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--port", type=int, default=8765); ap.add_argument("--traces", default="traces")
    a = ap.parse_args(); TRACES = Path(a.traces)
    print(f"Monitor on http://127.0.0.1:{a.port}  (traces: {TRACES})")
    HTTPServer(("127.0.0.1", a.port), H).serve_forever()
