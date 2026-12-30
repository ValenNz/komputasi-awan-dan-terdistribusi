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
    # TODO 1: kembalikan response yang menampilkan NAMA_KELOMPOK dan
    # waktu server saat ini (datetime.datetime.now()).
    now_wib = datetime.datetime.now(WIB).strftime("%Y-%m-%d %H:%M:%S WIB")
    hostname = socket.gethostname()
    py_ver = platform.python_version()
    port = os.environ.get("PORT", "5000")
    daftar_anggota = "".join(
        f"<li>{nama} ({nim})</li>" for nama, nim in ANGGOTA
    )
    return f"""<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>FoodGo PaaS - Tugas 12</title>
  <style>
    body {{ font-family: Arial, sans-serif; max-width: 700px; margin: 36px auto; padding: 0 18px; color: #222; background: #f6f7f9; }}
    .box {{ background: #fff; border: 1px solid #ddd; border-radius: 8px; padding: 20px 24px; }}
    h1 {{ margin-top: 0; font-size: 22px; }}
    table {{ width: 100%; border-collapse: collapse; margin: 14px 0; }}
    td {{ padding: 7px 6px; border-bottom: 1px solid #eee; }}
    td:first-child {{ font-weight: bold; width: 170px; color: #555; }}
    code {{ background: #f1f3f5; padding: 2px 5px; border-radius: 4px; }}
    a {{ color: #0d6efd; text-decoration: none; }}
  </style>
</head>
<body>
  <div class="box">
    <h1>FoodGo - Tugas 12 Implementasi PaaS</h1>
    <p><strong>Kelompok:</strong> {NAMA_KELOMPOK}</p>
    <table>
      <tr><td>Status Layanan</td><td>Aktif (Flask + PaaS)</td></tr>
      <tr><td>Waktu Server</td><td>{now_wib}</td></tr>
      <tr><td>Hostname Instance</td><td><code>{hostname}</code></td></tr>
      <tr><td>Versi Python</td><td><code>{py_ver}</code></td></tr>
      <tr><td>Port Aktif</td><td><code>{port}</code></td></tr>
      <tr><td>Endpoint Health</td><td><a href="/health">/health</a></td></tr>
    </table>
    <h3>Anggota Kelompok</h3>
    <ul>{daftar_anggota}</ul>
  </div>
</body>
</html>"""


@app.route("/health")
def health():
    # TODO 2: kembalikan JSON status sehat, mis. {"status": "ok", "timestamp": ...}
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
