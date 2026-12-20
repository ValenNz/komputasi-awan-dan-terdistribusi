# Jurnal Proses - Tugas 13: SaaS & Twelve-Factor App

**Kelompok:** Kelompok Sistem Terdistribusi & Komputasi Awan
**Anggota:**
- Nuevalen Refitra Alswando (`103072430008`)
- Galang Herjuo Mulya (`103072430006`)
- Haniel Juanta Sembiring (`103072400145`)
- Rohmatul Choirul Anam (`103072400024`)

---

## Proses Audit

### 1. Pelanggaran yang ditemukan pertama kali (pembacaan mandiri awal)
Saat seluruh anggota membaca [`app/bad_app.py`](app/bad_app.py) secara mandiri di awal sesi, empat pelanggaran utama langsung terlihat jelas:
- **Baris 12 (`import requests`):** Galang mencatat library `requests` diimpor tanpa ada file `requirements.txt` maupun keterangan versi di folder `app/`.
- **Baris 14 (`DATABASE_URL`):** Haniel mencatat kredensial PostgreSQL (`admin:SuperSecret123`) dan host internal ditulis langsung di kode.
- **Baris 15 (`PAYMENT_API_KEY`):** Haniel mencatat kunci API produksi (`sk_live_4f9a8b2c...`) ikut ditanam langsung secara plaintext.
- **Baris 17 (`LOG_PATH`):** Seluruh anggota langsung melihat path `/Users/developer-a/foodgo/logs/app.log` merupakan path lokal macOS milik satu orang developer yang pasti gagal di mesin Windows maupun Linux.

### 2. Pelanggaran yang baru ketemu setelah diskusi ulang dan review baris per baris
Setelah kelompok berdiskusi ulang dan memeriksa setiap baris hingga akhir file, muncul empat temuan tambahan yang sempat terlewat pada pemeriksaan pertama:
- **Baris 23 (URL endpoint payment gateway hardcoded):** Awalnya kami hanya fokus pada tiga konstanta di baris 14-17. Saat dicek ulang di dalam fungsi `kirim_notifikasi_pembayaran()`, ternyata string `"https://api.paymentgateway.example.com/v1/notify"` juga hardcoded sehingga tidak dapat diarahkan ke endpoint sandbox/mock saat testing.
- **Baris 36 (kebocoran password ke stdout):** Perintah `print(f"Menghubungkan ke database: {DATABASE_URL}")` ternyata ikut membocorkan password database ke terminal dan log. Meskipun `DATABASE_URL` sudah dipindahkan ke environment variable, tanpa penyamaran (*masking*) password tetap akan muncul di log runtime.
- **Baris 22 (`requests.post` tanpa timeout):** Pemanggilan HTTP tidak menyertakan argumen `timeout`, yang di aplikasi SaaS berisiko membuat worker menggantung jika payment gateway lambat merespons.
- **Keterkaitan ke Factor I (Codebase):** Nuevalen menggarisbawahi bahwa mencampur nilai config produksi di source code bukan hanya melanggar Factor III, tetapi juga merusak Factor I karena satu codebase tidak mungkin dipakai bersama di lingkungan `development`, `staging`, dan `production` tanpa mengubah isi file atau memelihara branch berbeda.

---

## Proses Perbaikan

### Kendala saat membuat `fixed_app.py` dan pengujian, beserta solusinya

| Tahap | Kendala yang Ditemui | Penyebab | Solusi yang Diterapkan |
|---|---|---|---|
| **Uji `bad_app.py` di `venv` bersih** | Saat dijalankan di `venv_clean`, muncul `ModuleNotFoundError: No module named 'requests'`. Setelah `requests` dipasang, program malah crash dengan `FileNotFoundError` pada `/Users/developer-a/foodgo/logs/app.log`. | Pelanggaran nyata Factor II (tanpa `requirements.txt`) dan Factor III (path macOS hardcoded). | Dijadikan bukti kondisi awal di `bukti/01_before_bad_app_error.png`, lalu seluruh perbaikan ditempatkan di `app/fixed_app.py` tanpa mengubah `app/bad_app.py`. |
| **Pemanggilan Python di Windows** | Perintah `python` tidak dikenali di terminal PowerShell Windows karena instalasi Python terdaftar lewat launcher `py`. | Konfigurasi PATH pada Windows memakai Python Launcher (`py.exe`, Python `3.12.9`). | Menggunakan `py -m venv venv` dan menjalankan eksekusi lewat `.\venv\Scripts\python.exe` dan `.\venv\Scripts\pip.exe`. |
| **Menentukan apakah perlu `python-dotenv`** | Sempat ragu apakah harus menambah library `python-dotenv` ke `requirements.txt` untuk membaca file `.env` lokal. | Di environment cloud/container, variabel sudah langsung disuntikkan ke `os.environ`; menambah paket pihak ketiga di luar kebutuhan inti `bad_app.py` justru menambah permukaan dependensi. | Tetap menjaga dependency eksternal minimal hanya pada `requests` beserta dependensi transitif terkuncinya, lalu menulis helper ringan `load_local_env_file()` memakai standard library Python dengan `os.environ.setdefault` agar env var OS selalu menjadi prioritas utama. |
| **Penanganan `LOG_PATH` agar portabel** | Jika `LOG_PATH` tetap diwajibkan sebagai file lokal, aplikasi tetap bergantung pada lokasi penyimpanan disk tertentu di container/PaaS. | Praktik cloud-native (Twelve-Factor) mengarahkan log ke event stream `stdout`, bukan mengelola file log secara manual. | Mengatur `setup_logger()` agar default menulis ke `stdout` (`logging.StreamHandler(sys.stdout)`), sementara `LOG_PATH` dijadikan env var opsional berbasis `pathlib.Path` yang otomatis membuat direktori induk jika diisi. |
| **Menguji fungsi `kirim_notifikasi_pembayaran()` secara nyata** | Endpoint asli `api.paymentgateway.example.com` hanya domain contoh sehingga tidak bisa menerima request sungguhan. | Kode tugas memang tidak terhubung ke payment gateway nyata. | Menjalankan server mock HTTP lokal (`http.server.HTTPServer` di `127.0.0.1:18089`) dan mengarahkan `PAYMENT_API_URL` ke mock tersebut saat uji mode `staging`, sehingga terbukti `fixed_app.py` mengirim header `Authorization: Bearer ...` dari env var dan menerima `HTTP 200`. |

---

## Hasil Review Silang Antar Anggota

Sebelum finalisasi, setiap anggota memeriksa bagian yang bukan fokus utamanya:
- **Nuevalen** memeriksa `app/requirements.txt` dan hasil `pip freeze` (bagian Galang): seluruh 5 paket terkunci eksak dengan `==` dan konsisten dengan `venv`.
- **Galang** memeriksa pemetaan pelanggaran Factor III dan skenario kegagalan di `AUDIT-TEMPLATE.md` (bagian Haniel): seluruh 4 kategori temuan (`DATABASE_URL`, `PAYMENT_API_KEY`, URL endpoint, dan `LOG_PATH`) sudah dilengkapi lokasi baris spesifik dan skenario kegagalan nyata.
- **Haniel** memeriksa alur Factor I, isi `app/.env.example`, dan aturan `.gitignore` (bagian Nuevalen): tidak ada rahasia asli di `.env.example` dan `.env` terkonfirmasi diabaikan oleh `.gitignore`.
- **Rohmatul Choirul Anam** memverifikasi ulang seluruh screenshot di folder `bukti/` dan memastikan `git diff -- app/bad_app.py` kosong sebelum dokumentasi difinalisasi.

---

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline, bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 20 Des 2026 | ChatGPT | "Jelaskan secara ringkas konsep Factor I (Codebase), Factor II (Dependencies), dan Factor III (Config) dalam metodologi Twelve-Factor App serta contoh masalah umum aplikasi SaaS saat dipindahkan dari laptop ke server." | AI menjelaskan definisi tiga faktor tersebut (satu codebase untuk banyak deploy, deklarasi dan isolasi dependensi eksplisit, penyimpanan konfigurasi pada environment variable) serta contoh umum kegagalan seperti konflik versi paket dan perbedaan path antar OS. | Konsep umum tersebut kami pakai sebagai kerangka checklist audit, lalu kami memeriksa sendiri `bad_app.py` baris demi baris, menemukan pelanggaran spesifik (termasuk endpoint hardcoded di baris 23 dan log password di baris 36), serta menulis sendiri `fixed_app.py` dan `requirements.txt`. |
| 20 Des 2026 | ChatGPT | "Bantu susun outline poin-poin argumen kenapa environment variable lebih aman dibanding hardcoded config pada aplikasi SaaS, tanpa menulis isi paragrafnya." | AI menyarankan kerangka pembahasan mencakup pemisahan kode dari rahasia, pencegahan kebocoran di repositori publik, isolasi lingkungan dev/staging/prod, portabilitas lintas OS, dan kemudahan rotasi kredensial. | Outline tersebut kami jadikan struktur bagian penjelasan di `AUDIT-TEMPLATE.md`, lalu seluruh skenario konkret dan keterkaitannya dengan hasil pengujian `bad_app.py` dan `fixed_app.py` kami susun dan uji sendiri di terminal lokal. |
