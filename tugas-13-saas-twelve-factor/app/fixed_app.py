"""
Tugas 13 - Versi Perbaikan Aplikasi Sesuai Twelve-Factor App

Perbaikan utama terhadap bad_app.py:
- Factor I (Codebase): satu codebase yang sama dapat dijalankan di berbagai
  lingkungan (development, staging, production) tanpa mengubah source code.
- Factor II (Dependencies): dependency eksternal (requests beserta dependensi
  transitifnya) dideklarasikan dan dikunci versinya pada app/requirements.txt.
- Factor III (Config): seluruh kredensial, URL database, endpoint payment
  gateway, timeout, dan pengaturan log dibaca dari environment variable,
  tanpa nilai rahasia atau path lokal developer yang hardcoded.
"""

import logging
import os
from pathlib import Path
import sys
from urllib.parse import urlsplit, urlunsplit

import requests


REQUIRED_ENV_VARS = ("DATABASE_URL", "PAYMENT_API_KEY", "PAYMENT_API_URL")


def load_local_env_file(env_path=None):
    """Muat file .env lokal (opsional) tanpa menimpa environment variable OS."""
    target = Path(env_path) if env_path else Path(__file__).resolve().parent / ".env"
    if not target.is_file():
        return

    for raw_line in target.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            os.environ.setdefault(key, value)


def load_config():
    """Membaca dan memvalidasi konfigurasi aplikasi dari environment variable."""
    load_local_env_file()

    missing = [var for var in REQUIRED_ENV_VARS if not os.getenv(var, "").strip()]
    if missing:
        missing_str = ", ".join(missing)
        raise RuntimeError(
            f"Konfigurasi environment variable wajib belum diset: {missing_str}. "
            "Set variabel tersebut di environment atau salin app/.env.example menjadi app/.env."
        )

    raw_timeout = os.getenv("PAYMENT_TIMEOUT", "10").strip()
    try:
        payment_timeout = float(raw_timeout)
        if payment_timeout <= 0:
            raise ValueError("PAYMENT_TIMEOUT harus lebih besar dari 0")
    except ValueError as exc:
        raise RuntimeError(
            f"Nilai PAYMENT_TIMEOUT tidak valid ('{raw_timeout}'): {exc}"
        ) from exc

    log_path = os.getenv("LOG_PATH", "").strip() or None

    return {
        "app_env": os.getenv("APP_ENV", "development").strip() or "development",
        "database_url": os.environ["DATABASE_URL"].strip(),
        "payment_api_key": os.environ["PAYMENT_API_KEY"].strip(),
        "payment_api_url": os.environ["PAYMENT_API_URL"].strip(),
        "payment_timeout": payment_timeout,
        "log_path": log_path,
    }


def mask_database_url(database_url):
    """Menyamarkan password pada URL database agar tidak bocor di log."""
    parsed = urlsplit(database_url)
    if parsed.password is None:
        return database_url

    host = parsed.hostname or ""
    if ":" in host and not host.startswith("["):
        host = f"[{host}]"

    port_part = f":{parsed.port}" if parsed.port else ""
    user_part = f"{parsed.username}:****@" if parsed.username else "****@"
    masked_netloc = f"{user_part}{host}{port_part}"
    return urlunsplit((parsed.scheme, masked_netloc, parsed.path, parsed.query, parsed.fragment))


def setup_logger(log_path=None):
    """Menyiapkan logger ke stdout (default Twelve-Factor) dan opsional ke file LOG_PATH."""
    logger = logging.getLogger("foodgo_saas_app")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    logger.propagate = False

    formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")

    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)

    if log_path:
        target_path = Path(log_path).expanduser()
        target_path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(target_path, encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


def kirim_notifikasi_pembayaran(user_id, jumlah, config=None):
    """Kirim notifikasi ke payment gateway memakai endpoint, key, dan timeout dari env var."""
    cfg = config or load_config()
    response = requests.post(
        cfg["payment_api_url"],
        headers={"Authorization": f"Bearer {cfg['payment_api_key']}"},
        json={"user_id": user_id, "jumlah": jumlah},
        timeout=cfg["payment_timeout"],
    )
    return response.status_code


def catat_log(pesan, logger=None):
    """Mencatat pesan log melalui event stream stdout (dan file jika LOG_PATH diset)."""
    active_logger = logger or setup_logger(os.getenv("LOG_PATH", "").strip() or None)
    active_logger.info(pesan)


def main():
    try:
        config = load_config()
    except RuntimeError as exc:
        print(f"[ERROR KONFIGURASI] {exc}", file=sys.stderr)
        return 1

    logger = setup_logger(config["log_path"])
    masked_db = mask_database_url(config["database_url"])
    log_target = config["log_path"] if config["log_path"] else "stdout (stream)"

    catat_log(f"Environment aktif: {config['app_env']}", logger=logger)
    catat_log(f"Menghubungkan ke database: {masked_db}", logger=logger)
    catat_log(f"Endpoint payment gateway: {config['payment_api_url']}", logger=logger)
    catat_log(f"Target output log: {log_target}", logger=logger)
    catat_log("Aplikasi dimulai", logger=logger)

    if os.getenv("SEND_TEST_NOTIFICATION", "false").strip().lower() == "true":
        status_code = kirim_notifikasi_pembayaran("user-001", 50000, config=config)
        catat_log(f"Status notifikasi pembayaran uji: HTTP {status_code}", logger=logger)

    return 0


if __name__ == "__main__":
    sys.exit(main())
