import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit


HOME_PAGE = Path(__file__).with_name("index.html").read_bytes()


class RequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/":
            self.send_body(200, "text/html; charset=utf-8", HOME_PAGE)
        elif path == "/healthz":
            self.send_json(200, {"status": "ok"})
        elif path == "/hello":
            greeting = os.environ.get("GREETING", "Hello from the laptop service!")
            self.send_json(200, {"message": greeting})
        else:
            self.send_json(404, {"error": "not found"})

    def send_json(self, status, payload):
        self.send_body(status, "application/json", json.dumps(payload).encode("utf-8"))

    def send_body(self, status, content_type, body):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    with ThreadingHTTPServer(("0.0.0.0", 8080), RequestHandler) as server:
        server.serve_forever()
