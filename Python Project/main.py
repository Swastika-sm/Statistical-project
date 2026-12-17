"""Main execution script for the Custom Statistical Utility Module.

Serves the minimal web interface and handles calculation requests in Python
by parsing raw input text with string operations and calling stats_utils.
"""

from http.server import BaseHTTPRequestHandler, HTTPServer
import math
from pathlib import Path

from stats_utils import mean, standard_deviation

HOST = "127.0.0.1"
PORT = 8000
BASE_DIR = Path(__file__).resolve().parent
INDEX_FILE = BASE_DIR / "index.html"


def parse_numbers_from_string(raw_text: str) -> list[float]:
    """Parse a comma- or whitespace-separated string into a list of floats."""
    cleaned = raw_text.strip()
    if not cleaned:
        raise ValueError("Please enter at least one number.")

    normalized = (
        cleaned.replace(",", " ")
        .replace(";", " ")
        .replace("\t", " ")
        .replace("\n", " ")
        .replace("\r", " ")
    )
    tokens = normalized.split()

    numbers: list[float] = []
    for token in tokens:
        try:
            value = float(token)
        except ValueError as exc:
            raise ValueError(f"Invalid number: '{token}'.") from exc
        if not math.isfinite(value):
            raise ValueError(f"Invalid number: '{token}'.")
        numbers.append(value)

    return numbers


def format_number(value: float) -> str:
    """Format a float cleanly as a string without trailing zeros."""
    text = f"{value:.4f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return "0" if text == "-0" else text


class StatsRequestHandler(BaseHTTPRequestHandler):
    """HTTP handler serving index.html and string-based /calculate endpoint."""

    def _send_text(self, status_code: int, content: str, content_type: str = "text/plain; charset=utf-8") -> None:
        encoded = content.encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def do_GET(self) -> None:
        if self.path not in ("/", "/index.html"):
            self._send_text(404, "Not Found")
            return

        if not INDEX_FILE.exists():
            self._send_text(500, "index.html not found.")
            return

        html = INDEX_FILE.read_text(encoding="utf-8")
        self._send_text(200, html, "text/html; charset=utf-8")

    def do_POST(self) -> None:
        if self.path != "/calculate":
            self._send_text(404, "ERROR|Endpoint not found.")
            return

        content_length = int(self.headers.get("Content-Length", "0"))
        raw_text = self.rfile.read(content_length).decode("utf-8")

        try:
            numbers = parse_numbers_from_string(raw_text)
            avg = mean(numbers)
            std_dev = standard_deviation(numbers)
            response_text = f"OK|{format_number(avg)}|{format_number(std_dev)}"
            self._send_text(200, response_text)
        except ValueError as err:
            self._send_text(400, f"ERROR|{err}")

    def log_message(self, format: str, *args) -> None:
        # Keep server console output minimal and readable.
        print(f"[{self.address_string()}] {format % args}")


def run_server(host: str = HOST, port: int = PORT) -> None:
    """Start the HTTP server."""
    server = HTTPServer((host, port), StatsRequestHandler)
    print(f"Statistical Utility running at http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    run_server()
