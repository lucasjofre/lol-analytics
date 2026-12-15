import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock
from pathlib import Path
from tempfile import NamedTemporaryFile

folder = Path(__file__).parent
source = folder / "imagens.js"
address = ("127.0.0.1", 18746)
host = f"{address[0]}:{address[1]}"


class Editor(BaseHTTPRequestHandler):
    timeout = 15
    save_lock = Lock()

    def do_GET(self):
        types = {"/": "text/html; charset=utf-8", "/imagens.js": "application/javascript",
                 "/navegacao.js": "application/javascript", "/original-hd.svg": "image/svg+xml"}
        if self.headers.get("Host") != host or self.path not in types:
            return self.send_error(404)
        page = self.path == "/"
        data = (folder / ("editor.html" if page else self.path[1:])).read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", types[self.path])
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if self.headers.get("Host") != host or self.headers.get("Origin") != "http://" + host:
            return self.send_error(403)
        if self.path != "/salvar" or self.headers.get("Content-Type") != "application/json":
            return self.send_error(400)
        try:
            size = int(self.headers["Content-Length"])
            if not 0 < size < 8192:
                return self.send_error(400)
            payload = json.loads(self.rfile.read(size))
        except (ValueError, TypeError):
            return self.send_error(400)
        if not isinstance(payload, dict):
            return self.send_error(400)
        with self.save_lock:
            self.save(payload)

    def save(self, payload):
        prefix, raw = source.read_text().split("const markers = ")
        markers = json.loads(raw)
        fixed = [m for m in markers if m["start"] == 0]
        dragons = [m for m in markers if m["icon"].startswith("dragon_")]
        upper = [m for m in markers if m["icon"] in ("baron", "riftherald", "grub")]
        fixed.extend([dragons[0], next(m for m in upper if m["icon"] == "baron")])
        if payload.get("before") != [[m["x"], m["y"]] for m in fixed]:
            return self.send_error(409)
        points = payload.get("after")
        if not isinstance(points, list) or len(points) != len(fixed):
            return self.send_error(400)
        for marker, pair in zip(fixed, points):
            if not isinstance(pair, list) or len(pair) != 2 or any(type(v) is not int for v in pair):
                return self.send_error(400)
            x, y = pair
            if not (-120 <= x <= 14870 and -120 <= y <= 14980):
                return self.send_error(400)
            marker.update(x=x, y=y)
        for group, (x, y) in zip((dragons, upper), points[-2:]):
            for marker in group:
                marker.update(x=x, y=y)
        with NamedTemporaryFile("w", dir=folder, delete=False) as tmp:
            tmp.write(prefix + "const markers = [\n" + ",\n".join(map(json.dumps, markers)) + "\n]\n")
        os.replace(tmp.name, source)
        self.send_response(204)
        self.end_headers()


if __name__ == "__main__":
    ThreadingHTTPServer(address, Editor).serve_forever()
