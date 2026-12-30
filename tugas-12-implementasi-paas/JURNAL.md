# Jurnal Proses - Tugas 12: Implementasi PaaS

**Kelompok:** Kelompok Sistem Terdistribusi & Komputasi Awan
**Anggota:**
- Nuevalen Refitra Alswando (`103072430008`)
- Galang Herjuo Mulya (`103072430006`)
- Haniel Juanta Sembiring (`103072400145`)
- Rohmatul Choirul Anam (`103072400024`)

---

## Platform PaaS dipilih
- **Nama platform:** **Render** (`https://render.com/`) - layanan **Web Service (Free Tier)**.
- **Alasan pemilihan:**
  1. Bisa langsung daftar dan login memakai akun GitHub tanpa diminta kartu kredit pada paket `Free` (USD 0/bulan), sesuai aturan bebas biaya di `README.md`.
  2. Mendukung struktur repository yang berisi banyak folder tugas (monorepo) lewat kolom **Root Directory**, sehingga kami cukup mengarahkan build ke `tugas-12-implementasi-paas/app` tanpa perlu membuat repository terpisah.
  3. Menyediakan sertifikat HTTPS otomatis (`*.onrender.com`), injeksi environment variable `PORT`, dan tampilan log build/runtime langsung di dashboard.

---

## Langkah Konfigurasi di Dashboard Platform Render

Rincian konfigurasi yang dilakukan di dashboard Render (PIC deployment: Haniel, diverifikasi bersama seluruh anggota):

1. **Login & Hubungkan Repository GitHub:**
   - Masuk ke `https://dashboard.render.com` menggunakan akun GitHub.
   - Klik **New +** -> pilih **Web Service**, lalu pilih repository `ValenNz/komputasi-awan-dan-terdistribusi`.
2. **Konfigurasi Dasar Service & Monorepo:**
   - **Name:** `foodgo-paas-app`
   - **Language / Runtime:** `Python 3`
   - **Branch:** `main`
   - **Region:** `Singapore (Southeast Asia)` agar latensi akses dari Indonesia lebih rendah.
   - **Root Directory:** `tugas-12-implementasi-paas/app` *(penting diisi supaya Render membaca `app.py` dan `requirements.txt` dari folder Tugas 12, bukan dari root repo).*
3. **Konfigurasi Build, Start Command, & Health Check:**
   - **Build Command:** `pip install -r requirements.txt` (memasang `flask==3.0.3` dan `gunicorn==22.0.0`).
   - **Start Command:** `gunicorn app:app` (menjalankan objek `app` di file `app.py` menggunakan WSGI server `gunicorn` yang otomatis bind ke `$PORT` dari Render).
   - **Health Check Path:** `/health` (untuk memastikan aplikasi sehat sebelum trafik dialihkan ke instance baru).
4. **Pemilihan Tier Gratis:**
   - **Instance Type:** pilih **`Free`** (`512 MB RAM`, `0.1 CPU`, USD 0/bulan tanpa kartu kredit).
   - Klik **Deploy Web Service**, lalu pantau tab **Logs** sampai muncul `Build successful` dan status berubah menjadi **Live**.
5. **Verifikasi URL Publik:**
   - Buka URL publik `/` dan `/health` dari browser dan ambil screenshot untuk folder `bukti/`.

---

## Kendala saat deploy

| Tahap | Kendala yang Ditemui | Penyebab | Solusi |
|---|---|---|---|
| **Uji Lokal di Windows** (Galang) | Perintah `python3` / `python` di terminal Windows tidak jalan atau mengarah ke Microsoft Store. | Instalasi Python di Windows memakai Python Launcher (`py`). | Membuat virtual environment memakai `py -m venv venv`, lalu mengaktifkan `.\venv\Scripts\activate` dan menjalankan `python app.py` di dalam folder `app/`. |
| **Struktur Monorepo di Render** (Haniel) | Jika langsung klik deploy tanpa pengaturan tambahan, build gagal dengan error `Could not open requirements file: 'requirements.txt'`. | Repository menyimpan Tugas 1 sampai Tugas 15, sehingga `requirements.txt` tidak berada di root repo. | Mengisi kolom **Root Directory** pada dashboard Render menjadi `tugas-12-implementasi-paas/app`. |
| **Server Produksi Flask** (Nuevalen & Haniel) | Menjalankan `python app.py` di PaaS memunculkan peringatan *development server* dari Flask. | `app.run()` ditujukan untuk pengujian lokal, sedangkan skeleton `requirements.txt` sudah menyediakan `gunicorn==22.0.0`. | Menggunakan **Start Command** `gunicorn app:app` di dashboard Render, sambil tetap mempertahankan pembacaan `os.environ.get("PORT", 5000)` di `app.py` untuk uji lokal. |
| **Cold Start Paket Gratis** (Rohmatul Choirul Anam) | Akses pertama ke URL publik terasa lama (sekitar 30-60 detik) setelah tidak dibuka cukup lama. | Fitur *auto spin-down* pada Render Free Tier menidurkan instance setelah 15 menit tanpa trafik. | Mengakses URL aplikasi atau `/health` sebelum jadwal penilaian/demo agar instance kembali aktif (*warm*). |

---

## Link aplikasi aktif

- **URL Publik Render:** `[ISI_URL_RENDER_AKTIF_DI_SINI]` *(diisi segera setelah deployment di dashboard Render berstatus Live)*
- **Endpoint Health:** `[ISI_URL_RENDER_AKTIF_DI_SINI]/health`
- **Status Uji Lokal:**
  - `GET http://127.0.0.1:5000/` -> `200 OK` (menampilkan nama kelompok, 4 anggota + NIM, waktu server WIB, hostname, versi Python, dan port).
  - `GET http://127.0.0.1:5000/health` -> `200 OK` (mengembalikan JSON `status: "ok"` beserta `timestamp` WIB).
- **Checklist Bukti Screenshot di `bukti/`:**
  - [ ] `bukti/01_uji_lokal_venv.png`
  - [ ] `bukti/02_render_konfigurasi_dashboard.png`
  - [ ] `bukti/03_render_build_dan_deploy_logs.png`
  - [ ] `bukti/04_live_app_browser_dan_health.png`

---

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 17 Des 2026 | ChatGPT | "Apa saja pengaturan penting saat deploy aplikasi Python Flask dari monorepo GitHub ke Render Free Tier tanpa kartu kredit?" | AI menjelaskan perlunya mengisi kolom Root Directory agar mengarah ke folder aplikasi, memakai `pip install -r requirements.txt` sebagai Build Command, `gunicorn app:app` sebagai Start Command, serta menjelaskan perilaku *spin-down* 15 menit pada paket gratis. | Pengaturan umum tersebut kami jadikan panduan awal lalu kami terapkan sendiri di dashboard Render untuk folder `tugas-12-implementasi-paas/app`, dan seluruh tahapan serta kendala nyatanya kami catat di `JURNAL.md`. |
| 30 Des 2026 | ChatGPT | "Bantu susun outline poin perbandingan Shared Responsibility antara PaaS dan IaaS serta contoh jenis library sistem operasi yang biasanya jadi kendala di PaaS" | AI menyarankan struktur perbandingan mulai dari infrastruktur fisik, OS patching, runtime, reverse proxy/HTTPS, hingga kode & data aplikasi, serta menyebut contoh dependensi OS seperti driver ODBC/C-extension dan binary seperti `ffmpeg`. | Outline tersebut kami pakai untuk menyusun Bagian 2 dan Bagian 3 di `README.md`, lalu isinya kami tulis dan kaitkan sendiri secara konkret dengan pengalaman langsung kami membangun `Dockerfile` dan `provision.sh` pada Tugas 11. |
| ... | NO AI | ... | ... | ... |
