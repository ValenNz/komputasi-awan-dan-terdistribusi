# Jurnal Proses — Tugas 12: Implementasi PaaS

**Kelompok:** Kelompok Sistem Terdistribusi & Komputasi Awan
**Anggota:**
- Nuevalen Refitra Alswando (`103072430008`)
- Galang Herjuo Mulya (`103072430006`)
- Haniel Juanta Sembiring (`103072400145`)
- Rohmatul Choirul Anam (`103072400024`)

---

## Platform PaaS Dipilih
- **Nama platform:** **Render** (`https://render.com/`) — tipe layanan **Web Service (Free Tier)**.
- **Alasan pemilihan:**
  1. Mendukung pendaftaran langsung menggunakan akun GitHub tanpa meminta kartu kredit sama sekali pada paket *Free* (\$0/bulan).
  2. Mendukung auto-deploy langsung dari repository monorepo GitHub (`ValenNz/komputasi-awan-dan-terdistribusi`) dengan pengaturan *Root Directory* yang mengarah ke `tugas-12-implementasi-paas/app`.
  3. Menyediakan HTTPS otomatis (`*.onrender.com`), injeksi variabel lingkungan `PORT`, serta log build & runtime secara *real-time* di dashboard.

---

## Langkah Konfigurasi di Dashboard Platform Render

Berikut rincian konfigurasi yang dilakukan pada dashboard Render (bukan sekadar menekan tombol deploy):

1. **Autentikasi & Koneksi Repository:**
   - Masuk ke `https://dashboard.render.com` menggunakan akun GitHub.
   - Klik **New +** -> **Web Service**, lalu hubungkan repository `ValenNz/komputasi-awan-dan-terdistribusi`.
2. **Pengaturan Parameter Service & Monorepo:**
   - **Name:** `foodgo-paas-app`
   - **Language / Runtime:** `Python 3`
   - **Branch:** `main`
   - **Region:** `Singapore (Southeast Asia)` (dipilih agar latensi akses dari Indonesia paling rendah).
   - **Root Directory:** `tugas-12-implementasi-paas/app` *(wajib diisi karena file `app.py` dan `requirements.txt` tidak berada di root repository).*
3. **Pengaturan Build & Start Command:**
   - **Build Command:** `pip install -r requirements.txt` (menginstal `flask==3.0.3` dan `gunicorn==22.0.0`).
   - **Start Command:** `gunicorn app:app` (menjalankan objek Flask `app` di dalam modul `app.py` melalui WSGI server produksi `gunicorn`, yang otomatis mengikat ke `$PORT` dari Render).
   - **Health Check Path:** `/health` (opsional di dashboard untuk verifikasi endpoint kesehatan aplikasi).
4. **Pemilihan Paket Gratis:**
   - **Instance Type:** pilih **`Free`** (`512 MB RAM`, `0.1 CPU`, tanpa kartu kredit).
5. **Verifikasi Build & URL Publik:**
   - Memantau tab **Logs** hingga muncul `Build successful` dan server `gunicorn` aktif mendengarkan koneksi, lalu mengakses URL publik `/` dan `/health` lewat browser.

---

## Kendala Saat Uji Lokal / Deploy & Solusinya

| Tahap | Kendala yang Ditemui / Diantisipasi | Penyebab | Solusi |
|---|---|---|---|
| **Uji Lokal (Windows)** | Perintah `python --version` gagal karena mengarah ke alias Microsoft Store (`WindowsApps\python.exe`). | Python terpasang melalui Python Launcher `py.exe` (`Python 3.14.3`). | Menggunakan `py -m venv venv` dan menjalankan aplikasi lewat `.\venv\Scripts\python.exe app.py` di folder `tugas-12-implementasi-paas/app`. |
| **Uji Lokal (`Invoke-WebRequest`)** | `Invoke-WebRequest` memunculkan error buffer konsol PowerShell saat menampilkan progress bar. | Pengaturan default `$ProgressPreference` di sesi terminal non-interaktif. | Menetapkan `$ProgressPreference = 'SilentlyContinue'` sebelum memanggil endpoint `http://127.0.0.1:5000/` dan `/health`. |
| **Deploy Monorepo di Render** | Risiko build gagal dengan pesan `Could not open requirements file: [Errno 2] No such file or directory: 'requirements.txt'`. | Secara default Render mencari `requirements.txt` di root repository, padahal kode Tugas 12 berada di subfolder. | Mengisi kolom **Root Directory** pada dashboard Render dengan `tugas-12-implementasi-paas/app`. |
| **Start Command Produksi** | Menggunakan `python app.py` di produksi tidak disarankan oleh Flask (*development server*). | `app.run()` hanya cocok untuk pengembangan lokal, sedangkan di `requirements.txt` sudah tersedia `gunicorn==22.0.0`. | Menggunakan **Start Command** `gunicorn app:app` pada Render, sambil tetap mempertahankan `os.environ.get("PORT", 5000)` di `app.py` untuk uji lokal. |
| **Free Tier Cold Start** | Akses pertama setelah >15 menit tidak ada trafik terasa lambat (~30–60 detik). | Kebijakan *spin-down* otomatis pada Render Free Tier untuk menghemat resource. | Membuka URL aplikasi atau `/health` sesaat sebelum demo/penilaian agar instance dalam kondisi hangat (*warm*). |

---

## Link Aplikasi Aktif & Status Verifikasi 

- **Link Aplikasi:** `[ISI_URL_RENDER_AKTIF_DI_SINI]` *(diisi setelah deploy di dashboard Render selesai)*
- **Status Uji Lokal (`2026-12-17 12:58 WIB`):**
  - `GET http://127.0.0.1:5000/` -> `200 OK` (menampilkan halaman info kelompok, waktu server WIB, hostname `Nammm`, runtime `3.14.3`).
  - `GET http://127.0.0.1:5000/health` -> `200 OK` (`{"status": "ok", "service": "foodgo-paas-app", ...}`).
- **Daftar Screenshot Bukti (di `bukti/`):**
  - [ ] `bukti/01_uji_lokal_venv.png`
  - [ ] `bukti/02_render_konfigurasi_dashboard.png`
  - [ ] `bukti/03_render_build_dan_deploy_logs.png`
  - [ ] `bukti/04_live_app_browser_dan_health.png`

---

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 17 Des 2026 | Tidak memakai AI / Brainstorming struktur | — | Kelompok merancang sendiri implementasi endpoint Flask pada `app/app.py`, melakukan uji lokal di `venv`, menyiapkan konfigurasi Render sesuai dokumentasi resmi, serta menyusun analisis *Shared Responsibility* berdasarkan perbandingan langsung dengan Tugas 11. | Seluruh kode, hasil uji lokal, pencatatan konfigurasi dashboard Render, dan analisis perbandingan PaaS vs IaaS disusun langsung oleh anggota kelompok. |
