"""
Tugas 12 - Aplikasi Flask sederhana untuk dideploy ke platform PaaS.
"""

import os
import socket
import platform
import datetime
from flask import Flask, jsonify

app = Flask(__name__)

NAMA_KELOMPOK = "Kelompok Sistem Terdistribusi & Komputasi Awan (Nuevalen, Galang, Haniel, Rohmatul Choirul Anam)"
ANGGOTA = [
    ("Nuevalen Refitra Alswando", "103072430008"),
    ("Galang Herjuo Mulya", "103072430006"),
    ("Haniel Juanta Sembiring", "103072400145"),
    ("Rohmatul Choirul Anam", "103072400024"),
]
WIB = datetime.timezone(datetime.timedelta(hours=7))


@app.route("/")
def index():
    now_wib = datetime.datetime.now(WIB).strftime("%Y-%m-%d %H:%M:%S WIB")
    hostname = socket.gethostname()
    py_ver = platform.python_version()
    port = os.environ.get("PORT", "5000")
    anggota_rows = "".join(
        f"<li><strong>{nama}</strong> (<code>{nim}</code>)</li>"
        for nama, nim in ANGGOTA
    )
    return f"""<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>FoodGo PaaS - Tugas 12</title>
  <style>
    body {{ font-family: system-ui, -apple-system, sans-serif; max-width: 720px; margin: 40px auto; padding: 0 20px; color: #1f2937; background: #f9fafb; }}
    .card {{ background: #ffffff; border: 1px solid #e5e7eb; border-radius: 12px; padding: 24px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }}
    h1 {{ margin-top: 0; color: #111827; font-size: 1.5rem; }}
    .badge {{ display: inline-block; background: #dcfce7; color: #166534; padding: 4px 10px; border-radius: 999px; font-size: 0.85rem; font-weight: 600; }}
    table {{ width: 100%; border-collapse: collapse; margin: 16px 0; }}
    td {{ padding: 8px 6px; border-bottom: 1px solid #f3f4f6; }}
    td:first-child {{ font-weight: 600; width: 180px; color: #4b5563; }}
    a {{ color: #2563eb; text-decoration: none; font-weight: 600; }}
    a:hover {{ text-decoration: underline; }}
  </style>
</head>
<body>
  <div class="card">
    <span class="badge">PaaS Active - FoodGo</span>
    <h1>Tugas 12 — Implementasi PaaS (Flask)</h1>
    <p><strong>Kelompok:</strong> {NAMA_KELOMPOK}</p>
    <table>
      <tr><td>Waktu Server</td><td>{now_wib}</td></tr>
      <tr><td>Hostname Instance</td><td><code>{hostname}</code></td></tr>
      <tr><td>Python Runtime</td><td><code>{py_ver}</code></td></tr>
      <tr><td>Port Aplikasi</td><td><code>{port}</code></td></tr>
      <tr><td>Health Endpoint</td><td><a href="/health">/health</a></td></tr>
    </table>
    <h3>Anggota Kelompok</h3>
    <ul>{anggota_rows}</ul>
  </div>
</body>
</html>"""


@app.route("/health")
def health():
    now_wib = datetime.datetime.now(WIB).isoformat()
    return jsonify({
        "status": "ok",
        "service": "foodgo-paas-app",
        "kelompok": NAMA_KELOMPOK,
        "timestamp": now_wib,
    }), 200


if __name__ == "__main__":
    # Platform PaaS umumnya menyediakan PORT lewat environment variable.
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
