"""End-to-end HTTP smoke test for the final web dashboard (no external services)."""
import csv
import io
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
with socket.socket() as sock:
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
base = f"http://127.0.0.1:{port}"
env = dict(os.environ, PORT=str(port))
proc = subprocess.Popen([sys.executable, "dashboard/web_app.py", "--no-browser"],
                        cwd=ROOT, env=env)
try:
    def get(path):
        with urlopen(base + path, timeout=90) as response:
            return response.read()

    def post(path, body):
        req = Request(base + path, data=json.dumps(body).encode(),
                      headers={"Content-Type": "application/json"})
        with urlopen(req, timeout=90) as response:
            return response.read()

    for i in range(120):
        try:
            assert json.loads(get("/health")) == {"status": "ok"}
            break
        except OSError:
            if proc.poll() is not None:
                raise RuntimeError("Server stopped during startup")
            time.sleep(.5)
    else:
        raise RuntimeError("Server did not start")

    for path in ("/", "/style.css", "/app.js", "/plotly.js"):
        assert len(get(path)) > 100
    opts = json.loads(get("/api/options"))
    assert opts["total"] == 114050
    for page in ("overview", "brands", "prices", "fuel", "countries", "finder", "method"):
        data = json.loads(post("/api/view", {"page": page}))
        assert data["kpis"]["listings"] == 114050
        assert data["kpis"]["median_price"] == 39880
        assert data["charts"] and all(c["figure"]["data"] for c in data["charts"])
        print(f"{page}: {len(data['charts'])} charts, baseline verified", flush=True)
    filters = {"selections": {"country": ["Germany"], "fuel_type": ["Electric"]},
               "min": 5000, "max": 50000, "budget": 50000, "page": "finder"}
    data = json.loads(post("/api/view", filters))
    assert data["kpis"]["listings"] == data["budget"]["count"] == 570
    assert data["kpis"]["median_price"] == 36524.5
    assert data["kpis"]["ev_share"] == 100
    ids = [row["Listing ID"] for row in data["rows"][:3]]
    compared = json.loads(post("/api/view", {**filters, "compare": ids}))
    assert len(compared["comparison"]) == 3
    exported = post("/api/export", filters).decode("utf-8-sig")
    assert len(list(csv.DictReader(io.StringIO(exported)))) == 570
    empty = json.loads(post("/api/view", {"selections": {"country": ["Not present"]}}))
    assert empty["kpis"]["listings"] == 0 and not empty["charts"]
    print("HTTP assets, health, all dashboard pages, filters, comparison, empty results and CSV export passed.")
finally:
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()
