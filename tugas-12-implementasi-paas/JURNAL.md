# Jurnal Proses - Tugas 12: Implementasi PaaS

**Kelompok:** Kelompok Sistem Terdistribusi & Komputasi Awan
**Anggota:**
- Nuevalen Refitra Alswando (`103072430008`)
- Galang Herjuo Mulya (`103072430006`)
- Haniel Juanta Sembiring (`103072400145`)
- Rohmatul Choirul Anam (`103072400024`)

---

## Platform PaaS dipilih
- **Nama platform:** **PythonAnywhere** (`https://www.pythonanywhere.com/`) - paket **Free Tier "Beginner"** (USD 0/bulan, tanpa kartu kredit).
- **Alasan pemilihan:**
  1. Awalnya kelompok mencoba mendaftar dan mengisi konfigurasi Web Service gratis di **Render** (`$0/month`), namun ketika tombol **Deploy web service** ditekan, Render menampilkan popup verifikasi kartu kredit Stripe (otorisasi sementara USD 1). Karena kebijakan tugas melarang memasukkan kartu kredit, kami beralih ke rekomendasi resmi kedua pada `README.md`, yaitu **PythonAnywhere Beginner Free Tier**.
  2. Pendaftaran akun Beginner (`Gatoo`) di PythonAnywhere hanya membutuhkan verifikasi email tanpa kartu kredit sama sekali.
  3. Menyediakan Bash console untuk `git clone` langsung dari GitHub, dukungan `virtualenv` Python `3.10`, konfigurasi WSGI terkelola, serta domain HTTPS aktif `https://gatoo.pythonanywhere.com/` yang tetap menyala tanpa *sleep* 15 menit (aktif sampai 30 Januari 2027 dan bisa diperpanjang gratis).

---

## Langkah Konfigurasi di Dashboard Platform PythonAnywhere

Rincian konfigurasi yang dilakukan langsung pada dashboard PythonAnywhere (PIC deployment: Haniel, diverifikasi bersama seluruh anggota):

1. **Pembuatan Akun & Verifikasi Email:**
   - Mendaftar akun **Beginner** gratis dengan username `Gatoo` melalui `https://www.pythonanywhere.com/registration/register/beginner/` dan mengonfirmasi tautan verifikasi email agar Dashboard terbuka.
2. **Clone Repository & Setup Virtualenv di Tab Consoles (Bash):**
   - Membuka **Consoles -> Bash** (`Bash console 49912809`), lalu menjalankan:
     ```bash
     git clone https://github.com/ValenNz/komputasi-awan-dan-terdistribusi.git
     cd komputasi-awan-dan-terdistribusi/tugas-12-implementasi-paas/app
     python3.10 -m venv /home/Gatoo/foodgo-venv
     /home/Gatoo/foodgo-venv/bin/pip install -r requirements.txt
     ls -la
     ```
   - Seluruh paket dari `requirements.txt` (`Flask-3.0.3`, `gunicorn-22.0.0`, `Jinja2-3.1.6`, `Werkzeug-3.1.9`, dll.) terpasang sukses di `/home/Gatoo/foodgo-venv` (`bukti/02_pythonanywhere_console_clone_dan_install.png`).
3. **Pembuatan Web App di Tab Web:**
   - Masuk ke tab **Web** (`https://www.pythonanywhere.com/user/Gatoo/webapps/`), klik **Add a new web app** -> **Next** -> pilih **Manual configuration** (agar tidak menimpa file repo) -> pilih **Python 3.10**.
4. **Pengaturan Code, Virtualenv, & File WSGI:**
   - **Source code:** `/home/Gatoo/komputasi-awan-dan-terdistribusi/tugas-12-implementasi-paas/app`
   - **Working directory:** `/home/Gatoo/komputasi-awan-dan-terdistribusi/tugas-12-implementasi-paas/app`
   - **Virtualenv:** `/home/Gatoo/foodgo-venv`
   - Membuka file **WSGI configuration file** (`/var/www/gatoo_pythonanywhere_com_wsgi.py`) di editor PythonAnywhere dan mengganti isinya menjadi:
     ```python
     import sys

     path = '/home/Gatoo/komputasi-awan-dan-terdistribusi/tugas-12-implementasi-paas/app'
     if path not in sys.path:
         sys.path.insert(0, path)

     from app import app as application
     ```
   - Menyimpan file WSGI, kembali ke tab **Web**, lalu menekan tombol hijau **Reload Gatoo.pythonanywhere.com** (`bukti/03_pythonanywhere_web_konfigurasi.png`).
5. **Verifikasi URL Publik di Browser:**
   - Mengakses `https://gatoo.pythonanywhere.com/` dan `https://gatoo.pythonanywhere.com/health` untuk memastikan keduanya merespons `200 OK` (`bukti/04_live_app_browser.png` dan `bukti/05_live_app_health_json.png`).

---

## Kendala saat deploy

| Tahap | Kendala yang Ditemui | Penyebab | Solusi |
|---|---|---|---|
| **Uji Lokal di Windows** (Galang) | Perintah `python` di PATH terminal tidak langsung terbaca karena mengarah ke alias Microsoft Store, dan `flask` belum terpasang di Python global. | Python terpasang di `AppData\Local\Programs\Python\Python312` dan dependensi perlu diisolasi di `venv`. | Membuat virtual environment di `tugas-12-implementasi-paas/app/venv`, menjalankan `pip install -r requirements.txt`, lalu menjalankan `app.py` di `http://127.0.0.1:5000` (`bukti/01_uji_lokal_venv.png`). |
| **Percobaan Awal di Render** (Haniel) | Saat klik **Deploy web service** dengan paket Free (`$0/month`), muncul dialog **Add Card (Stripe)** meminta otorisasi sementara USD 1. | Kebijakan verifikasi kartu pada akun baru Render saat deploy repository publik. | Membatalkan proses di Render tanpa memasukkan data kartu apa pun, lalu beralih ke **PythonAnywhere Beginner Free Tier** yang benar-benar tanpa kartu kredit. |
| **Aktivasi Akun PythonAnywhere** (Haniel) | Dashboard belum bisa diakses sesaat setelah registrasi karena tertahan di halaman `confirm_email_gate`. | PythonAnywhere mewajibkan verifikasi email sebelum membuka Console dan Web tab. | Mengonfirmasi email akun `Gatoo`, sehingga Dashboard, Bash console, dan tab Web langsung aktif. |
| **Integrasi Monorepo ke WSGI** (Nuevalen & Rohmatul Choirul Anam) | Kode Flask berada di subfolder `tugas-12-implementasi-paas/app`, bukan di direktori root `/home/Gatoo`. | Satu repository dipakai untuk Tugas 1 sampai 15. | Memilih opsi **Manual configuration (Python 3.10)** di PythonAnywhere, mengarahkan *Source code* & *Working directory* ke subfolder `app`, serta menambahkan path subfolder tersebut ke `sys.path` di `/var/www/gatoo_pythonanywhere_com_wsgi.py`. |

---

## Link aplikasi aktif

- **URL Aplikasi Utama:** https://gatoo.pythonanywhere.com/
- **URL Endpoint Health:** https://gatoo.pythonanywhere.com/health
- **Status Verifikasi Lokal (`2026-12-31 00:15 WIB`):**
  - `GET http://127.0.0.1:5000/` -> `200 OK` (Hostname `DESKTOP-LNBEAOB`, Python `3.12.9`).
  - `GET http://127.0.0.1:5000/health` -> `200 OK` (`{"status": "ok", "service": "foodgo-paas-app", ...}`).
- **Status Verifikasi Publik Live (`2026-12-31 00:47 WIB`):**
  - `GET https://gatoo.pythonanywhere.com/` -> `200 OK` (Hostname `blue-liveweb49`, Python `3.10.12`, waktu `2026-12-31 00:46:57 WIB`).
  - `GET https://gatoo.pythonanywhere.com/health` -> `200 OK` (`{"kelompok":"Kelompok Sistem Terdistribusi & Komputasi Awan (Nuevalen, Galang, Haniel, Rohmatul Choirul Anam)","service":"foodgo-paas-app","status":"ok","timestamp":"2026-12-31T00:47:30.199555+07:00"}`).
- **Checklist Bukti Screenshot di `bukti/`:**
  - [x] `bukti/01_uji_lokal_venv.png`
  - [x] `bukti/02_pythonanywhere_console_clone_dan_install.png`
  - [x] `bukti/03_pythonanywhere_web_konfigurasi.png`
  - [x] `bukti/04_live_app_browser.png`
  - [x] `bukti/05_live_app_health_json.png`

---

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 17 Des 2026 | ChatGPT | "Bagaimana alur umum deploy aplikasi Flask yang berada di dalam subfolder monorepo GitHub ke PythonAnywhere Free Tier menggunakan Manual Configuration dan virtualenv?" | AI menjelaskan langkah umum: melakukan `git clone` di Bash console, membuat virtualenv sesuai versi Python pada tab Web, mengarahkan *Source code* ke subfolder aplikasi, serta mengatur `sys.path` dan `from app import app as application` pada file WSGI. | Alur umum tersebut kami pakai sebagai referensi saat melakukan setup langsung di akun PythonAnywhere `Gatoo` (`/home/Gatoo/foodgo-venv` dan `/var/www/gatoo_pythonanywhere_com_wsgi.py`), lalu seluruh proses dan kendala nyatanya kami catat di `JURNAL.md`. |
| 30 Des 2026 | ChatGPT | "Bantu susun outline poin perbandingan Shared Responsibility antara PaaS dan IaaS serta contoh jenis library sistem operasi yang biasanya menjadi kendala di PaaS" | AI menyarankan struktur perbandingan mulai dari infrastruktur fisik, OS patching, runtime, web server/HTTPS, hingga kode & data aplikasi, serta menyebut contoh dependensi OS seperti driver ODBC/ekstensi C dan binary seperti `ffmpeg`. | Outline tersebut kami gunakan untuk menyusun Bagian 2 dan Bagian 3 di `README.md`, lalu isinya kami kembangkan sendiri dengan membandingkan langsung pengalaman implementasi `Dockerfile`/`provision.sh` di Tugas 11 dengan deployment WSGI di PythonAnywhere pada Tugas 12. |
| ... | NO AI | ... | ... | ... |
