"""Local HTTP server to preview dashboard HTML prototypes in the browser."""

from __future__ import annotations

import argparse
import functools
import http.server
import socketserver
import webbrowser
from pathlib import Path


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:
        pass


def main() -> int:
    parser = argparse.ArgumentParser(description="Serve an HTML dashboard prototype locally.")
    parser.add_argument("target", nargs="?", default="prototype.html", help="HTML file or directory to serve")
    parser.add_argument("--port", type=int, default=8765, help="HTTP port (default: 8765)")
    parser.add_argument("--no-browser", action="store_true", help="Do not auto-open browser")
    args = parser.parse_args()

    target = Path(args.target).resolve()
    if target.is_file():
        serve_dir = target.parent
        url_path = target.name
    elif target.is_dir():
        serve_dir = target
        url_path = ""
    else:
        raise SystemExit(f"ERRO: caminho nao encontrado: {target}")

    handler = functools.partial(QuietHandler, directory=str(serve_dir))
    url = f"http://localhost:{args.port}/{url_path}"
    print(f"SERVING: {url} (dir={serve_dir})")
    print("TIP: Para link publico temporario, rode em outro terminal: cloudflared tunnel --url http://localhost:" + str(args.port))

    if not args.no_browser:
        webbrowser.open(url)

    with socketserver.TCPServer(("127.0.0.1", args.port), handler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServidor encerrado.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
