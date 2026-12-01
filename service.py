import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


HOME_PAGE = Path(__file__).with_name("index.html").read_bytes()


class RequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        if url.path == "/":
            self.send_body(200, "text/html; charset=utf-8", HOME_PAGE)
        elif url.path == "/healthz":
            self.send_json(200, {"status": "ok"})
        elif url.path == "/hello":
            formats = parse_qs(url.query).get("format", [])
            if "json" not in formats and self.prefers_html():
                self.send_body(200, "text/html; charset=utf-8", HOME_PAGE, vary="Accept")
            else:
                greeting = os.environ.get("GREETING", "Hello from the laptop service!")
                self.send_json(200, {"message": greeting}, vary="Accept")
        else:
            self.send_json(404, {"error": "not found"})

    def prefers_html(self):
        preferences = {"text/html": 0, "application/json": 0}
        for entry in self.headers.get("Accept", "").lower().split(","):
            media_type, *parameters = (part.strip() for part in entry.split(";"))
            if media_type not in preferences:
                continue
            quality = next((part[2:] for part in parameters if part.startswith("q=")), "1")
            try:
                preferences[media_type] = float(quality)
            except ValueError:
                continue
        return preferences["text/html"] > preferences["application/json"]

    def send_json(self, status, payload, *, vary=None):
        self.send_body(status, "application/json", json.dumps(payload).encode("utf-8"), vary=vary)

    def send_body(self, status, content_type, body, *, vary=None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        if vary:
            self.send_header("Vary", vary)
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    with ThreadingHTTPServer(("0.0.0.0", 8080), RequestHandler) as server:
        server.serve_forever()
