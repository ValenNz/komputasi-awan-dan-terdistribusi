# Tugas 13 (Pekan 13) - SaaS & Twelve-Factor App

**Materi terkait:** Software as a Service (SaaS), Twelve-Factor App Methodology.

## Studi Kasus

Aplikasi SaaS sering **rusak saat dipindahkan** dari laptop developer ke lingkungan produksi ("kerja di laptop saya, kok di server error?"). Penyebab paling umum: konfigurasi hardcoded, dependency tidak terkunci versinya, dan asumsi lingkungan lokal yang tidak berlaku di server.

## Tugas Kelompok

Di folder `app/` disediakan **aplikasi contoh yang sengaja melanggar beberapa prinsip Twelve-Factor App** (`bad_app.py`). Tugas kalian:

1. **Audit** - temukan dan catat pelanggaran terhadap 3 faktor berikut (fokus tugas ini, sesuai arahan materi):
   - **Factor I - Codebase**: satu codebase yang dilacak di version control, banyak deploy.
   - **Factor II - Dependencies**: deklarasikan & isolasi dependency secara eksplisit, jangan asumsikan package "sudah pasti ada" di sistem.
   - **Factor III - Config**: simpan konfigurasi (kredensial, endpoint, feature flag) di **environment variable**, bukan hardcoded di kode.
2. **Perbaiki** `bad_app.py` menjadi versi yang sesuai Twelve-Factor App - simpan versi perbaikan sebagai `app/fixed_app.py` (biarkan `bad_app.py` apa adanya sebagai bukti "before").
3. Tulis **laporan audit** (gunakan [`AUDIT-TEMPLATE.md`](AUDIT-TEMPLATE.md)) yang memetakan tiap pelanggaran ke perbaikannya.

## Petunjuk yang Harus Dicari di `bad_app.py`

Tanpa memberi tahu semua jawabannya (kalian yang harus menemukan), berikut kategori masalah yang perlu diwaspadai:
- Kredensial atau URL database yang ditulis langsung di kode.
- Dependency yang diimpor tapi tidak dicantumkan versinya di manapun (atau tidak ada `requirements.txt` sama sekali).
- Asumsi path file lokal (mis. `/Users/nama-developer/...`) yang tidak akan ada di server lain.

## Struktur Submission

```
tugas-13-saas-twelve-factor/
├── README.md            # Ringkasan hasil audit
├── AUDIT-TEMPLATE.md    # Laporan audit lengkap (Factor I, II, III)
├── JURNAL.md            # Catatan proses audit, perbaikan, & Log AI
├── app/
│   ├── bad_app.py       # JANGAN diubah - bukti "before"
│   ├── fixed_app.py     # Versi perbaikan sesuai Twelve-Factor App
│   ├── requirements.txt # Dependency dengan versi terkunci
│   └── .env.example     # Template aman daftar environment variable
└── bukti/               # Screenshot uji sebelum/sesudah di terminal
```

## Rubrik Penilaian (Tugas 13)

| Komponen | Bobot | Kriteria |
|---|---|---|
| Kelengkapan temuan audit | 30% | Semua pelanggaran utama di 3 faktor (Codebase, Dependencies, Config) ditemukan |
| Kualitas perbaikan (`fixed_app.py`) | 35% | Config lewat env var, dependency terkunci versi, tidak ada path hardcoded |
| Kejelasan laporan audit | 20% | Pemetaan pelanggaran -> perbaikan jelas dan spesifik |
| Proses & kontribusi kelompok | 15% | `JURNAL.md`, commit history |

## Batasan Penggunaan AI (Level 2)

Kebijakan **Level 2 (AI Assisted Idea Generation & Structuring)** berlaku - lihat [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Boleh bertanya ke AI daftar 12 faktor secara umum untuk orientasi; **tidak boleh** meminta AI menemukan pelanggaran di `bad_app.py` atau menuliskan isi `fixed_app.py` untuk kalian. Catat pemakaian AI di "Log Penggunaan AI" pada `JURNAL.md`.

- `AUDIT-TEMPLATE.md` wajib menjelaskan **kenapa** menyimpan config di environment variable lebih baik daripada hardcoded - termasuk skenario konkret yang bisa gagal jika prinsip ini dilanggar (mis. kredensial ter-commit ke repo publik - akan dibahas lebih dalam di Tugas 14).

---

## Pembagian Kontribusi Anggota

| Nama | NIM | Kontribusi Utama |
|---|---|---|
| **Nuevalen Refitra Alswando** | 103072430008 | Audit **Factor I (Codebase)**, evaluasi portabilitas satu codebase untuk banyak deploy (dev/staging/prod), penyusunan template [`app/.env.example`](app/.env.example), verifikasi aturan `.gitignore`, serta koordinasi alur Git & tag rilis |
| **Galang Herjuo Mulya** | 103072430006 | Audit **Factor II (Dependencies)**, inventarisasi library eksternal (`requests`) dan dependensi transitifnya, penyusunan [`app/requirements.txt`](app/requirements.txt) dengan versi terkunci (`==`), serta pengujian isolasi `venv` |
| **Haniel Juanta Sembiring** | 103072400145 | Audit **Factor III (Config)**, identifikasi nilai hardcoded (`DATABASE_URL`, `PAYMENT_API_KEY`, endpoint payment gateway, dan path lokal `/Users/developer-a/...`), perancangan skema env var, serta analisis risiko & skenario kegagalan pada [`AUDIT-TEMPLATE.md`](AUDIT-TEMPLATE.md) |
| **Rohmatul Choirul Anam** | 103072400024 | Integrasi seluruh perbaikan ke [`app/fixed_app.py`](app/fixed_app.py) (fail-fast config, masking password, logger stdout/opsional `LOG_PATH`, configurable timeout), eksekusi uji sebelum/sesudah (termasuk mock HTTP server), pengumpulan screenshot di [`bukti/`](bukti/), serta konsistensi laporan akhir |

---

## Bagian 1 - Ringkasan Hasil Audit Twelve-Factor App (Nuevalen, Galang, & Haniel)

> **Kontributor:**
> - **Nuevalen Refitra Alswando (103072430008):** Audit Factor I (Codebase)
> - **Galang Herjuo Mulya (103072430006):** Audit Factor II (Dependencies)
> - **Haniel Juanta Sembiring (103072400145):** Audit Factor III (Config)

Laporan audit lengkap beserta analisis risiko tersimpan di [`AUDIT-TEMPLATE.md`](AUDIT-TEMPLATE.md). Berikut ringkasan seluruh pelanggaran yang ditemukan pada [`app/bad_app.py`](app/bad_app.py) dan perbaikannya pada [`app/fixed_app.py`](app/fixed_app.py):

| Faktor | Lokasi di `bad_app.py` | Masalah Ditemukan ("Before") | Solusi Diterapkan ("After") |
|---|---|---|---|
| **Factor I - Codebase** | Baris 14-17, 23, 36 & folder `app/` | Konfigurasi produksi & path personal menyatu di kode sehingga 1 codebase tidak bisa di-deploy ke dev/staging/prod tanpa mengedit kode; belum ada `.env.example`; baris 36 mencetak password database ke stdout | Memisahkan kode dan config sepenuhnya di `fixed_app.py` sehingga 1 file yang sama jalan di `development` dan `staging` tanpa ubah kode; menambahkan `app/.env.example` (`.env` di-ignore `.gitignore`) |
| **Factor II - Dependencies** | Baris 12 (`import requests`) | `requests` dipakai tetapi tidak dideklarasikan di `requirements.txt`, tanpa version pinning, langsung gagal `ModuleNotFoundError` di `venv` bersih | Menambahkan `app/requirements.txt` dengan versi eksak (`requests==2.33.1`, `urllib3==2.6.3`, `certifi==2026.2.25`, `charset-normalizer==3.4.7`, `idna==3.11`) dan diuji di `venv` terisolasi |
| **Factor III - Config (Kredensial & Endpoint)** | Baris 14, 15, 22, 23, 36 | `DATABASE_URL` (`SuperSecret123`), `PAYMENT_API_KEY` (`sk_live_...`), dan URL `https://api.paymentgateway.example.com/v1/notify` hardcoded; `requests.post` tanpa timeout; password dicetak plaintext | Semua nilai dibaca dari env var (`DATABASE_URL`, `PAYMENT_API_KEY`, `PAYMENT_API_URL`, `PAYMENT_TIMEOUT`, `APP_ENV`) dengan validasi fail-fast dan masking password (`****`) di log |
| **Factor III - Config (Path Lokal)** | Baris 17, 30-32 | `LOG_PATH = "/Users/developer-a/foodgo/logs/app.log"` hanya valid di laptop macOS tertentu; langsung crash `FileNotFoundError` di Windows maupun Linux | Default log mengalir ke `stdout` (stream standar cloud), ditambah opsi env var `LOG_PATH` memakai `pathlib.Path` yang otomatis membuat folder induk secara cross-platform |

### Alur Perbandingan Arsitektur Sebelum vs Sesudah Audit

```mermaid
flowchart LR
    subgraph BEFORE["Sebelum Audit (app/bad_app.py)"]
        B1["Kode + Secret + Path macOS Menyatu"] --> B2["Tanpa requirements.txt (ModuleNotFoundError di venv baru)"]
        B2 --> B3["Print Password Plaintext & Crash FileNotFoundError di OS Lain"]
    end

    subgraph AFTER["Sesudah Audit (app/fixed_app.py)"]
        A1["1 Codebase Bersih di Git (fixed_app.py)"] --> A2["venv + requirements.txt Versi Terkunci"]
        ENV["Environment Variables per Deploy (dev / staging / prod)"] --> A1
        A2 --> A3["Validasi Fail-Fast + Masking Password + Log stdout / LOG_PATH"]
    end
```

---

## Bagian 2 - Implementasi Perbaikan (`fixed_app.py`, `requirements.txt`, & `.env.example`) (Rohmatul Choirul Anam, Galang, & Haniel)

> **Kontributor:**
> - **Rohmatul Choirul Anam (103072400024):** Implementasi `app/fixed_app.py`
> - **Galang Herjuo Mulya (103072430006):** Penyusunan `app/requirements.txt`
> - **Haniel Juanta Sembiring (103072400145) & Nuevalen Refitra Alswando (103072430008):** Skema env var dan `app/.env.example`

Komponen perbaikan di folder `app/`:
1. **[`app/bad_app.py`](app/bad_app.py):** Dibiarkan utuh 100% tanpa modifikasi sebagai bukti kondisi awal (terverifikasi lewat `git diff -- bad_app.py`).
2. **[`app/fixed_app.py`](app/fixed_app.py):**
   - `load_config()` membaca variabel wajib (`DATABASE_URL`, `PAYMENT_API_KEY`, `PAYMENT_API_URL`) dan opsional (`APP_ENV`, `PAYMENT_TIMEOUT`, `LOG_PATH`) dari environment, dengan proteksi **fail-fast** apabila variabel wajib kosong.
   - `load_local_env_file()` mendukung file `.env` lokal saat development tanpa pernah menimpa environment variable OS (`os.environ.setdefault`).
   - `mask_database_url()` menyamarkan kredensial password menjadi `****` saat informasi koneksi dicatat ke log.
   - `setup_logger()` dan `catat_log()` mengalirkan log ke `stdout` secara default, serta mendukung `LOG_PATH` opsional secara cross-platform.
   - `kirim_notifikasi_pembayaran()` mengambil endpoint, Bearer token, dan timeout secara dinamis dari konfigurasi runtime.
3. **[`app/requirements.txt`](app/requirements.txt):** Mengunci versi `requests==2.33.1` beserta seluruh dependensi transitifnya (`certifi==2026.2.25`, `charset-normalizer==3.4.7`, `idna==3.11`, `urllib3==2.6.3`).
4. **[`app/.env.example`](app/.env.example):** Menyediakan contoh variabel lingkungan dengan nilai placeholder aman (bukan kredensial asli) agar anggota tim baru langsung tahu variabel apa saja yang wajib disiapkan.

---

## Bagian 3 - Cara Menjalankan & Bukti Pengujian Sebelum vs Sesudah (Rohmatul Choirul Anam & Semua Anggota)

> **Kontributor:** Rohmatul Choirul Anam (`103072400024`) bersama seluruh anggota (review silang & verifikasi)

### 3.1 Langkah Menjalankan di Virtual Environment Bersih

```powershell
cd tugas-13-saas-twelve-factor\app

# 1. Buat virtual environment bersih dan pasang dependency terkunci
py -m venv venv
.\venv\Scripts\pip.exe install -r requirements.txt

# 2. Set environment variable (contoh untuk development)
$env:APP_ENV = "development"
$env:DATABASE_URL = "postgresql://dev_user:RahasiaDev99@localhost:5432/foodgo_orders_dev"
$env:PAYMENT_API_KEY = "sk_test_dev_987654321"
$env:PAYMENT_API_URL = "https://sandbox.paymentgateway.example.com/v1/notify"
$env:PAYMENT_TIMEOUT = "10"

# 3. Jalankan versi perbaikan
.\venv\Scripts\python.exe fixed_app.py
```

### 3.2 Ringkasan Hasil Uji & Daftar Bukti di `bukti/`

Pengujian dilakukan langsung pada mesin lokal `DESKTOP-LNBEAOB` (`desktop-lnbeaob\user`, Python `3.12.9`, Windows PowerShell) pada tanggal 20 Desember 2026:

1. **Kondisi Sebelum Audit - `bad_app.py` Gagal ([`bukti/01_before_bad_app_error.png`](bukti/01_before_bad_app_error.png)):**
   - Saat `bad_app.py` dijalankan pada `venv_clean` sebelum instalasi paket, eksekusi langsung berhenti pada baris 12 dengan `ModuleNotFoundError: No module named 'requests'` (bukti pelanggaran Factor II).
   - Setelah `requests` tersedia di `venv`, `bad_app.py` mencetak password plaintext `SuperSecret123` ke terminal lalu crash pada baris 31 dengan `FileNotFoundError: [Errno 2] No such file or directory: '/Users/developer-a/foodgo/logs/app.log'` (bukti pelanggaran Factor III).
2. **Isolasi & Penguncian Dependency ([`bukti/02_venv_install_requirements.png`](bukti/02_venv_install_requirements.png)):**
   - Pembuatan `venv` bersih dan `pip install -r requirements.txt` berhasil memasang 5 paket secara persis. Hasil `pip freeze` cocok 100% dengan isi `app/requirements.txt`.
3. **Kondisi Sesudah Audit - Fail-Fast & Environment `development` ([`bukti/03_after_fixed_app_failfast_dan_dev.png`](bukti/03_after_fixed_app_failfast_dan_dev.png)):**
   - Menjalankan `fixed_app.py` tanpa environment variable memicu fail-fast `[ERROR KONFIGURASI]` dengan exit code `1` (membuktikan tidak ada rahasia fallback di kode).
   - Setelah env var `development` diisi, `fixed_app.py` berjalan sukses (`Exit Code: 0`), menyamarkan password menjadi `postgresql://dev_user:****@localhost:5432/foodgo_orders_dev`, dan mengirim log langsung ke `stdout (stream)`.
4. **Uji Multi-Deploy (`staging`), Mock Payment Gateway, & Keutuhan `bad_app.py` ([`bukti/04_after_staging_mock_dan_verifikasi_bad_app.png`](bukti/04_after_staging_mock_dan_verifikasi_bad_app.png)):**
   - Codebase `fixed_app.py` yang sama persis dijalankan ulang untuk `APP_ENV=staging` dengan `DATABASE_URL` staging, `LOG_PATH=.\logs_staging_test\app.log`, dan `PAYMENT_API_URL=http://127.0.0.1:18089/v1/notify` menuju server mock HTTP lokal.
   - Hasilnya: `kirim_notifikasi_pembayaran()` berhasil mengirim `POST /v1/notify` dengan header `Authorization: Bearer sk_staging_abcdef123456` dan payload JSON, menerima `HTTP 200`, serta menulis log otomatis ke `stdout` dan file `.\logs_staging_test\app.log` dengan password tetap disamarkan (`****`).
   - Perintah `git diff -- bad_app.py` dan `git status -s -- bad_app.py` tidak menghasilkan perubahan apa pun, memastikan `bad_app.py` tetap utuh.

---

## Bagian 4 - Ringkasan Analisis Keunggulan Environment Variable (Haniel & Nuevalen)

> **Kontributor:** Haniel Juanta Sembiring (`103072400145`) & Nuevalen Refitra Alswando (`103072430008`)

Penjelasan mendalam mengenai alasan mengapa konfigurasi wajib disimpan di environment variable beserta empat skenario kegagalan konkret (kebocoran rahasia di GitHub publik yang menetap di riwayat Git, kecelakaan lintas lingkungan *dev* ke *prod*, kegagalan startup akibat path lokal developer, serta lambatnya rotasi kredensial darurat) telah dijabarkan secara lengkap pada bagian khusus di [`AUDIT-TEMPLATE.md`](AUDIT-TEMPLATE.md#mengapa-konfigurasi-di-environment-variable-lebih-baik-daripada-hardcoded-dan-skenario-kegagalan-konkret).
