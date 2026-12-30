# Tugas 12 (Pekan 12) — Implementasi PaaS

**Materi terkait:** Platform as a Service (PaaS).

## Studi Kasus

Pengembang FoodGo ingin fokus menulis **kode aplikasi Python** tanpa mau mengurus sistem operasi server, *patching* keamanan, atau konfigurasi web server — inilah nilai jual utama PaaS dibanding IaaS (Tugas 11).

## Catatan Biaya (Baca Sebelum Mulai)

Berbeda dari tugas lain di repo ini, tugas ini **memang perlu mendaftar akun** di penyedia PaaS — tapi tetap **gratis, tanpa tagihan**, selama kalian pakai tingkatan *free tier* dan tidak memasukkan data kartu pembayaran ke fitur berbayar. Rekomendasi platform yang **tidak meminta kartu kredit sama sekali** untuk tier gratis:

- **[Render](https://render.com/)** — free tier "Web Service", cukup daftar pakai akun GitHub, tidak perlu kartu kredit.
- **[PythonAnywhere](https://www.pythonanywhere.com/)** — free tier "Beginner", tidak perlu kartu kredit.

Jika kelompok kalian ingin coba platform lain (Railway, Fly.io, dll.) yang mungkin meminta verifikasi kartu, itu **pilihan opsional dan risiko kalian sendiri** — pastikan paham batas *free tier*-nya dan set budget alert, jangan sampai tertagih. Dosen **tidak mewajibkan** platform yang meminta kartu kredit.

## Tugas Kelompok

1. Gunakan skeleton aplikasi web sederhana di `app/app.py` (Flask) — lengkapi TODO agar aplikasi menampilkan info dasar (mis. nama kelompok, waktu server, dan endpoint `/health`).
2. **Uji lokal dulu** sebelum deploy:
   ```bash
   cd app
   python3 -m venv venv && source venv/bin/activate
   pip install -r requirements.txt
   python3 app.py
   # buka http://localhost:5000
   ```
3. Deploy ke platform PaaS pilihan kalian (ikuti tutorial resmi platform tsb — umumnya: hubungkan repo GitHub kalian, platform otomatis build & jalankan tanpa kalian mengatur OS/web server).
4. Catat **link aplikasi yang aktif** (URL publik) di `README.md`.
5. Tulis analisis: apa saja yang **tidak perlu kalian urus sendiri** dibanding jika ini dideploy manual sebagai IaaS di Tugas 11 (mis. OS patching, instalasi web server, konfigurasi port, TLS/HTTPS otomatis).

## Analisis yang Wajib Ditulis di `README.md`

1. Link aplikasi yang aktif + screenshot aplikasi diakses dari browser.
2. Tabel perbandingan **tanggung jawab kalian vs tanggung jawab platform** (kaitkan ke *Shared Responsibility* yang akan dibahas lebih dalam di Tugas 14).
3. Apa yang terjadi jika aplikasi kalian butuh **library sistem operasi khusus** yang tidak didukung platform PaaS (mis. driver khusus) — jelaskan kapan justru IaaS/kontainer custom (Tugas 11) lebih tepat dibanding PaaS.

## Struktur Submission

```
tugas-12-implementasi-paas/
├── README.md      # Link aplikasi aktif + analisis
├── JURNAL.md       # Kendala saat deploy (error build, dsb)
├── app/
│   ├── app.py
│   └── requirements.txt
└── bukti/          # Screenshot aplikasi live + dashboard platform PaaS
```

## Rubrik Penilaian (Tugas 12)

| Komponen | Bobot | Kriteria |
|---|---|---|
| Aplikasi berhasil di-deploy & aktif | 40% | Link diakses dosen/asisten dan benar-benar berfungsi saat penilaian |
| Analisis tanggung jawab PaaS vs IaaS | 30% | Perbandingan konkret, bukan definisi umum |
| Bukti proses deploy | 15% | Screenshot dashboard platform, log build |
| Proses & kontribusi kelompok | 15% | `JURNAL.md`, commit history |

## Batasan Penggunaan AI (Level 2)

Kebijakan **Level 2 (AI Assisted Idea Generation & Structuring)** berlaku — lihat [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Boleh bertanya ke AI langkah umum deploy ke platform PaaS untuk orientasi awal; **tidak boleh** meminta AI menuliskan isi `# TODO` di `app/app.py` atau menuliskan analisis akhir tanggung jawab PaaS vs IaaS. Catat pemakaian AI di "Log Penggunaan AI" pada `JURNAL.md`.

- Karena hasil akhirnya adalah link publik yang bisa dicek langsung, dosen/asisten akan mengakses aplikasi kalian **secara langsung saat penilaian** — pastikan tetap aktif (tidak di-sleep karena tidak dipakai lama, atau kalian tahu cara membangunkannya) sampai jadwal penilaian selesai.
- `JURNAL.md` wajib mencatat langkah konfigurasi apa saja yang dilakukan di dashboard platform (bukan cuma "klik deploy") beserta screenshot tiap langkah penting di `bukti/`.

---

## Pembagian Kontribusi Anggota

| Nama | NIM | Kontribusi Utama |
|---|---|---|
| **Nuevalen Refitra Alswando** | 103072430008 | Melengkapi implementasi endpoint `/` dan `/health` di `app/app.py` (info kelompok, waktu WIB, metadata runtime, env `PORT`) serta penyusunan analisis kasus keterbatasan library OS pada PaaS |
| **Galang Herjuo Mulya** | 103072430006 | Pengujian lokal aplikasi di `venv`, verifikasi dependensi `app/requirements.txt` (`flask`, `gunicorn`), pengecekan respon HTTP `/` dan `/health`, serta dokumentasi perbandingan skenario PaaS vs IaaS |
| **Haniel Juanta Sembiring** | 103072400145 | Konfigurasi layanan Web Service pada dashboard PaaS **Render** (Root Directory, Build Command, Start Command `gunicorn`), verifikasi log build & URL publik, serta pengumpulan screenshot bukti di `bukti/` |
| **Rohmatul Choirul Anam** | 103072400024 | Pengujian akses URL publik, penyusunan tabel *Shared Responsibility* (Developer vs Platform PaaS dibanding Tugas 11 IaaS), serta penulisan dokumentasi proses di `JURNAL.md` |

---

## Bagian 1 - Link Aplikasi Aktif, Implementasi Flask, & Bukti Deployment (Nuevalen, Galang, & Haniel)

> **Kontributor:**
> - **Nuevalen Refitra Alswando (103072430008):** Implementasi `app/app.py`
> - **Galang Herjuo Mulya (103072430006):** Pengujian lokal (`venv`) dan verifikasi endpoint
> - **Haniel Juanta Sembiring (103072400145):** Deployment ke Render, konfigurasi dashboard, dan bukti screenshot

### 1.1 Link Aplikasi Publik (Render Free Tier)

- **Platform PaaS:** Render - Web Service (`Free` tier, tanpa kartu kredit)
- **URL Aplikasi Utama:** `[ISI_URL_RENDER_AKTIF_DI_SINI]` *(ganti dengan URL `https://xxxx.onrender.com/` setelah deploy selesai)*
- **URL Endpoint Health:** `[ISI_URL_RENDER_AKTIF_DI_SINI]/health`
- **Catatan *Spin-Down* Free Tier:** Pada paket gratis Render, service otomatis masuk mode tidur (*spin down*) apabila tidak ada request selama 15 menit. Saat link dibuka pertama kali setelah idle, browser perlu menunggu proses *cold start* sekitar 30-60 detik hingga halaman kembali merespons normal.

### 1.2 Ringkasan Implementasi `app/app.py` & Hasil Uji Lokal

Skeleton [`app/app.py`](app/app.py) dilengkapi sesuai `# TODO 1` dan `# TODO 2` tanpa mengubah daftar paket pada [`app/requirements.txt`](app/requirements.txt) (`flask==3.0.3` dan `gunicorn==22.0.0`):
1. **Endpoint `GET /` (`# TODO 1`):** Menampilkan halaman HTML berisi nama kelompok, daftar 4 anggota + NIM, waktu server saat ini dalam WIB (`UTC+7`), hostname instance, versi Python, port aktif dari environment variable `PORT`, dan tautan ke `/health`.
2. **Endpoint `GET /health` (`# TODO 2`):** Mengembalikan respons JSON `200 OK` berisi `status`, `service`, `kelompok`, dan `timestamp` ISO-8601 WIB untuk kebutuhan *health check* otomatis oleh platform PaaS.

**Hasil pengujian lokal sebelum deploy (`venv` lokal di port `5000`):**
- `GET http://127.0.0.1:5000/` menghasilkan status **`200 OK`** dan merender halaman HTML info kelompok serta waktu server WIB secara dinamis.
- `GET http://127.0.0.1:5000/health` menghasilkan status **`200 OK`** dengan payload JSON:
  ```json
  {
    "kelompok": "Kelompok Sistem Terdistribusi & Komputasi Awan (Nuevalen, Galang, Haniel, Rohmatul Choirul Anam)",
    "service": "foodgo-paas-app",
    "status": "ok",
    "timestamp": "2026-12-31T00:15:00+07:00"
  }
  ```

### 1.3 Bukti Screenshot di Folder `bukti/`

Dokumentasi visual proses pengujian lokal, pengaturan dashboard Render, log build, dan tampilan aplikasi live disimpan pada folder [`bukti/`](bukti/):
1. `bukti/01_uji_lokal_venv.png` - Eksekusi `app.py` di dalam `venv` lokal dan hasil akses `http://127.0.0.1:5000/` di browser.
2. `bukti/02_render_konfigurasi_dashboard.png` - Konfigurasi *Root Directory* (`tugas-12-implementasi-paas/app`), *Build Command*, *Start Command* (`gunicorn app:app`), dan pemilihan paket `Free` di dashboard Render.
3. `bukti/03_render_build_dan_deploy_logs.png` - Log proses build (`pip install -r requirements.txt`) hingga status layanan menjadi `Live` di dashboard Render.
4. `bukti/04_live_app_browser_dan_health.png` - Screenshot halaman utama `/` dan respon JSON `/health` ketika diakses melalui URL HTTPS publik Render.

---

## Bagian 2 - Analisis Tanggung Jawab: Developer vs Platform PaaS (Rohmatul Choirul Anam & Haniel)

> **Kontributor:** Rohmatul Choirul Anam (103072400024) & Haniel Juanta Sembiring (103072400145)

Berbeda dengan **Tugas 11 (IaaS)** di mana kelompok harus menyiapkan `Dockerfile` dari `ubuntu:22.04`, menjalankan `apt-get install`, mengatur `tzdata`, menulis `provision.sh`, serta menyalakan daemon/proses sendiri, pada **Tugas 12 (PaaS - Render)** lapisan infrastruktur hingga runtime sudah ditangani platform. Pemisahan ini sejalan dengan konsep **Shared Responsibility Model** (yang akan dibahas lebih mendalam pada Tugas 14):

| Lapisan / Aspek Pengelolaan | Cara di Tugas 11 (IaaS / Simulasi VM) | Cara di Tugas 12 (PaaS - Render) | Penanggung Jawab di PaaS |
|---|---|---|---|
| **Data Center, Server Fisik, Storage, & Jaringan** | Dikelola penyedia infrastruktur / host | Dikelola penuh oleh Render | **Platform (Render)** |
| **Virtualisasi / Container Host** | Dikelola penyedia / Docker Engine | Dikelola penuh oleh Render | **Platform (Render)** |
| **Sistem Operasi & *OS Security Patching*** | **Developer** memilih `ubuntu:22.04`, menjalankan `apt-get update`, dan bertanggung jawab atas patch keamanan OS | Render menyediakan OS terkelola serta menerapkan pembaruan keamanan OS secara otomatis | **Platform (Render)** |
| **Instalasi Runtime & Lingkungan Build** | **Developer** menginstal `python3`, `curl`, `cron`, `tzdata`, dll. lewat `apt` | Render menyiapkan runtime Python 3 dan otomatis menjalankan `pip install -r requirements.txt` | **Platform (eksekusi) & Developer (daftar paket)** |
| **Web Server / Reverse Proxy & Routing Port** | **Developer** mengatur proses HTTP dan mapping port secara manual | Render menyediakan *reverse proxy*, routing domain publik, dan menyuntikkan env `PORT` ke `gunicorn` | **Platform (Render)** |
| **Sertifikat TLS / HTTPS** | **Developer** harus pasang Nginx + Certbot manual jika ingin HTTPS | Render otomatis menerbitkan dan memperbarui sertifikat SSL/TLS (`https://*.onrender.com`) | **Platform (Render)** |
| **Deploy Ulang (CI/CD dari GitHub)** | Harus dibuat manual (build & restart container sendiri) | Otomatis build & deploy ulang setiap kali ada `git push` ke branch `main` | **Platform (Render)** |
| **Kode Aplikasi & Endpoint HTTP** | **Developer** | **Developer** (`app/app.py`) | **Developer (Kelompok)** |
| **Daftar Dependensi & Variabel Lingkungan Aplikasi** | **Developer** | **Developer** (`app/requirements.txt` & env dashboard) | **Developer (Kelompok)** |
| **Data & Keamanan Logika Aplikasi** | **Developer** | **Developer** (validasi input, autentikasi, manajemen secret aplikasi) | **Developer (Kelompok)** |

**Hal konkret yang tidak perlu lagi kami urus sendiri di PaaS dibanding Tugas 11:**
1. **Tidak mengurus OS dan *patching*:** Kami tidak perlu lagi menulis perintah `apt-get update`, memilih distribusi Linux, maupun memantau pembaruan keamanan kernel/paket OS.
2. **Tidak mengonfigurasi web server / reverse proxy dan HTTPS:** Di Tugas 11 (atau Tugas 10), kami harus mengatur Nginx dan mapping port sendiri; di Render, cukup mendaftarkan *Start Command* `gunicorn app:app` dan aplikasi langsung aktif dengan domain HTTPS valid.
3. **Tidak perlu menjaga proses agar tetap hidup secara manual:** Tidak perlu menulis trik `exec tail -f` atau unit `systemd` supaya layanan tetap berjalan, karena Render langsung memantau proses `gunicorn` dan me-restart container bila crash.
4. **Deployment terintegrasi langsung dengan GitHub:** Begitu perubahan `app.py` di-push ke branch `main`, Render langsung melakukan build ulang dan menukar versi aktif tanpa perlu login SSH ke server.

---

## Bagian 3 - Keterbatasan PaaS pada Library OS Khusus & Kapan IaaS/Kontainer Lebih Tepat (Nuevalen & Galang)

> **Kontributor:** Nuevalen Refitra Alswando (103072430008) & Galang Herjuo Mulya (103072430006)

### 3.1 Apa yang Terjadi Jika Aplikasi Membutuhkan Library Sistem Operasi Khusus?

Pada layanan PaaS berbasis *managed runtime* (seperti Render Native Python atau PythonAnywhere), akses pengembang dibatasi pada lapisan aplikasi dan manajer paket bahasa pemrograman (`pip` melalui `requirements.txt`). Developer **tidak memiliki hak akses `root`** untuk menjalankan `apt-get install`, mengubah konfigurasi sistem `/etc/`, atau memasang driver kernel/OS.

Jika aplikasi FoodGo membutuhkan komponen level OS yang tidak tersedia secara bawaan di image runtime platform, misalnya:
- **Driver database *proprietary* atau ekstensi C/native** seperti Microsoft ODBC Driver (`msodbcsql18`), Oracle Instant Client, atau *shared library* C versi spesifik (`libgeos`, `libxml2`, `libpq-dev`).
- **Binary utilitas sistem eksternal** seperti `ffmpeg` (pemrosesan video/audio), `tesseract-ocr` lengkap dengan paket bahasa lokal, atau `wkhtmltopdf` untuk ekspor laporan PDF.
- **Daemon background tingkat OS** seperti layanan `cron` sistem (`/etc/cron.d/`), `rsync`, atau penyesuaian parameter jaringan/kernel (`sysctl`).

Maka ada dua kegagalan yang langsung terjadi di PaaS:
1. **Build gagal (*compile error*):** Saat `pip install` mencoba mengompilasi paket Python yang membungkus library C, proses build langsung berhenti karena *header file* (`.h`) atau *shared object* (`.so`) tidak ditemukan di OS.
2. **Runtime error:** Aplikasi tetap ter-build, tetapi langsung crash (`FileNotFoundError` / `OSError: cannot open shared object file`) begitu kode memanggil binary atau driver OS yang tidak terpasang.

### 3.2 Kapan IaaS atau Kontainer Custom (Tugas 11) Lebih Tepat Dibanding PaaS?

| Kondisi Kebutuhan Sistem FoodGo | Pilihan Lebih Tepat | Alasan Teknis |
|---|---|---|
| Aplikasi web / REST API standar berbasis Python, Node.js, atau Go tanpa dependensi biner OS khusus | **PaaS** (Tugas 12) | Tim bisa fokus 100% pada fitur bisnis tanpa mengurus OS, HTTPS, reverse proxy, maupun server patching; waktu rilis paling cepat. |
| Butuh driver khusus, binary OS (`ffmpeg`, `tesseract`, `rsync`), atau mengunci versi library C tertentu | **IaaS / Custom Container** (Tugas 11) | Lewat VM IaaS atau `Dockerfile` sendiri, tim punya akses penuh (`root` / `apt-get`) untuk merakit lingkungan OS persis sesuai kebutuhan aplikasi. |
| Menjalankan pekerjaan terjadwal sistem (`cron`), pembersihan log file host, atau beberapa daemon OS sekaligus | **IaaS / Custom Container** (Tugas 11) | PaaS web service dirancang untuk satu proses HTTP (*request-response*) dan sering melakukan *spin-down* saat tidak ada trafik HTTP, sehingga tidak cocok untuk daemon/cron persisten. |
| Kebutuhan isolasi kernel penuh, kepatuhan regulasi ketat, atau arsitektur jaringan VPC & firewall kustom | **IaaS (VM Penuh)** | VM IaaS menyediakan batas isolasi hypervisor, konfigurasi *Security Group*/VPC tingkat jaringan, serta disk penyimpanan persisten (EBS) yang tidak bisa diutak-atik pada PaaS free/shared runtime. |

**Kesimpulan:** PaaS adalah pilihan paling efisien untuk layanan web standar seperti portal/API FoodGo agar beban operasional server minimal. Namun begitu aplikasi mulai bergantung pada library OS kustom, daemon non-HTTP, atau kendali keamanan level sistem operasi dan jaringan, tim harus beralih ke **IaaS** atau **custom Docker container** seperti pada Tugas 11.
