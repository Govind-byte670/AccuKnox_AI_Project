"""Small local REST API serving sample student scores (for Task 2)."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

STUDENTS = [
    {"name": "Aarav", "score": 78},
    {"name": "Diya", "score": 92},
    {"name": "Ishaan", "score": 65},
    {"name": "Meera", "score": 88},
    {"name": "Kabir", "score": 71},
    {"name": "Ananya", "score": 95},
    {"name": "Rohan", "score": 59},
    {"name": "Sara", "score": 83},
]


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/scores":
            self.send_error(404, "Use /scores")
            return
        body = json.dumps(STUDENTS).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    print("Mock API running at http://127.0.0.1:8000/scores  (Ctrl+C to stop)")
    try:
        HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
