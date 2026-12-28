"""Lightweight zero-dependency HTTP server for the interactive RAGBench web dashboard."""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from ragbench.exporter import render_dashboard_html


def serve_dashboard(report_path: str | Path, host: str = "127.0.0.1", port: int = 8080) -> None:
    path = Path(report_path)
    if not path.exists():
        raise FileNotFoundError(
            f"Report file not found at {path}. Run `ragbench run` first to generate a report."
        )

    def load_report() -> dict[str, Any]:
        return json.loads(path.read_text(encoding="utf-8"))

    class DashboardHandler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:  # noqa: N802
            if self.path in ("/", "/index.html"):
                html = render_dashboard_html(load_report(), live_api=True).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(html)))
                self.end_headers()
                self.wfile.write(html)
            elif self.path == "/api/report":
                body = json.dumps(load_report()).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            elif self.path == "/health":
                body = b'{"status":"ok"}'
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            else:
                self.send_error(404, "Not Found")

        def log_message(self, format: str, *args: Any) -> None:
            print(f"[ragbench-dashboard] {self.address_string()} - {format % args}")

    server = ThreadingHTTPServer((host, port), DashboardHandler)
    print(f"RAGBench dashboard running at http://{host}:{port}")
    print(f"Serving report: {path.resolve()} (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down dashboard server.")
    finally:
        server.server_close()
