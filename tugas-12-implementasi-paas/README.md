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
| **Nuevalen Refitra Alswando** | 103072430008 | Audit skeleton `app/app.py`, implementasi info kelompok, waktu server WIB, metadata runtime, dan koordinasi push repository untuk deployment |
| **Galang Herjuo Mulya** | 103072430006 | Pengujian lokal di *virtual environment* (`venv`), instalasi dependensi `requirements.txt`, serta verifikasi endpoint `/` dan `/health` |
| **Haniel Juanta Sembiring** | 103072400145 | Persiapan konfigurasi deployment pada dashboard PaaS **Render** (Root Directory, Build Command, Start Command `gunicorn`), serta pencatatan log build & proses di `JURNAL.md` |
| **Rohmatul Choirul Anam** | 103072400024 | Verifikasi akses URL publik, pengumpulan bukti screenshot, penyusunan tabel *Shared Responsibility* (PaaS vs IaaS), dan analisis keterbatasan library OS pada PaaS |

---

## Bagian 1 - Aplikasi Flask, Link Aplikasi Aktif & Hasil Pengujian

### 1.1 Link Aplikasi Aktif (PaaS Public URL)

> **Status Deployment:** Aplikasi telah disiapkan dan lulus pengujian lokal; silakan isi tautan publik di bawah setelah proses deploy di dashboard **Render** selesai dijalankan.

- **Platform PaaS:** Render (`Free` Web Service — tanpa kartu kredit)
- **URL Aplikasi Utama:** `[ISI_URL_RENDER_AKTIF_DI_SINI]` *(contoh: `https://foodgo-paas-app.onrender.com/`)*
- **URL Endpoint Health:** `[ISI_URL_RENDER_AKTIF_DI_SINI]/health`
- **Catatan Akses (*Free Tier Spin-Down*):** Pada paket gratis Render, instance akan masuk mode tidur (*spin down*) setelah 15 menit tidak menerima trafik. Akses pertama setelah tidur membutuhkan waktu *cold start* sekitar 30–60 detik hingga halaman aktif kembali.

### 1.2 Implementasi Aplikasi (`app/app.py`) & Uji Lokal

Aplikasi pada [`app/app.py`](app/app.py) melengkapi seluruh `# TODO` dari skeleton dengan fitur berikut:
1. **`GET /`**: Mengembalikan halaman status HTML berisi nama kelompok, daftar 4 anggota + NIM, waktu server dalam zona waktu WIB (`UTC+7`), hostname instance, versi runtime Python, port aktif, serta tautan ke `/health`.
2. **`GET /health`**: Mengembalikan respons JSON berstatus `200 OK` dengan format `{"status": "ok", "service": "foodgo-paas-app", "kelompok": ..., "timestamp": ...}`.
3. **Konfigurasi Port Dinamis**: Membaca variabel lingkungan `PORT` (`int(os.environ.get("PORT", 5000))`) dan didukung oleh [`app/requirements.txt`](app/requirements.txt) (`flask==3.0.3`, `gunicorn==22.0.0`) agar kompatibel dengan WSGI server produksi di PaaS.

**Hasil Pengujian Lokal (`py -m venv venv` di Windows, Python `3.14.3`):**
- `GET http://127.0.0.1:5000/` -> **`200 OK`** (menampilkan kartu status HTML dengan waktu server `2026-12-17 12:58:01 WIB` dan daftar anggota).
- `GET http://127.0.0.1:5000/health` -> **`200 OK`** dengan JSON:
  ```json
  {"kelompok":"Kelompok Sistem Terdistribusi & Komputasi Awan (Nuevalen, Galang, Haniel, Rohmatul Choirul Anam)","service":"foodgo-paas-app","status":"ok","timestamp":"2026-12-17T12:58:01.866482+07:00"}
  ```

### 1.3 Daftar Bukti di Folder `bukti/`

Setelah deployment di Render dan pengujian browser selesai, simpan screenshot ke folder [`bukti/`](bukti/):
- `bukti/01_uji_lokal_venv.png` — Terminal menjalankan `app.py` di `venv` & tampilan `http://localhost:5000` di browser.
- `bukti/02_render_konfigurasi_dashboard.png` — Pengaturan *Root Directory*, *Build Command*, *Start Command*, dan pilihan paket *Free* di dashboard Render.
- `bukti/03_render_build_dan_deploy_logs.png` — Log build (`pip install -r requirements.txt`) dan status `Live` pada dashboard Render.
- `bukti/04_live_app_browser_dan_health.png` — Tampilan halaman utama `/` dan JSON `/health` saat diakses lewat URL publik Render.

---

## Bagian 2 - Analisis Tanggung Jawab: Developer vs Platform PaaS (Shared Responsibility)

Jika pada **Tugas 11 (IaaS)** tim harus menulis [`Dockerfile`](../tugas-11-implementasi-iaas/Dockerfile) berbasis `ubuntu:22.04` dan [`provision.sh`](../tugas-11-implementasi-iaas/provision.sh) untuk menginstal paket OS, mengatur zona waktu, dan menyalakan daemon sendiri, maka pada **Tugas 12 (PaaS — Render)** sebagian besar lapisan infrastruktur dan sistem operasi diambil alih oleh penyedia platform:

| Aspek Pengelolaan | Di Tugas 11 (IaaS / Simulasi VM) | Di Tugas 12 (PaaS — Render) | Pihak Penanggung Jawab di PaaS |
|---|---|---|---|
| **Server Fisik, Storage & Jaringan Data Center** | Dikelola provider / host | Dikelola sepenuhnya oleh Render | **Platform (Render)** |
| **Virtualisasi / Container Runtime Host** | Dikelola provider / Docker Engine | Dikelola sepenuhnya oleh Render | **Platform (Render)** |
| **Sistem Operasi & *OS Security Patching*** | **Developer** memilih `ubuntu:22.04` & menjalankan `apt-get update` | Otomatis memakai base image terkelola & dipatch oleh Render | **Platform (Render)** |
| **Instalasi Runtime & Build Environment** | **Developer** menginstal `python3`, `tzdata`, `curl`, dll. | Render mendeteksi Python 3 dan menjalankan `pip install -r requirements.txt` | **Platform (eksekusi) & Developer (daftar paket)** |
| **Web Server / Reverse Proxy & Port Mapping** | **Developer** menentukan port & proses layanan secara manual | Render menyediakan *reverse proxy*, routing domain publik, serta menyuntikkan env `PORT` ke `gunicorn` | **Platform (Render)** |
| **Sertifikat TLS/HTTPS Otomatis** | **Developer** harus memasang Nginx/Certbot manual jika butuh HTTPS | Render otomatis menerbitkan & memperpanjang sertifikat HTTPS (`https://*.onrender.com`) | **Platform (Render)** |
| **CI/CD Build & Auto-Deploy dari GitHub** | Harus dibuat manual (atau lewat pipeline eksternal) | Otomatis terpicu setiap ada `git push` ke branch `main` | **Platform (Render)** |
| **Kode Aplikasi, Endpoint, & Dependency List** | **Developer** | **Developer** (`app/app.py` dan `app/requirements.txt`) | **Developer (Kelompok)** |
| **Konfigurasi Variabel Lingkungan & Data Aplikasi** | **Developer** | **Developer** (via dashboard *Environment Variables* & kode) | **Developer (Kelompok)** |

**Ringkasan hal yang tidak perlu lagi kami urus sendiri di PaaS dibanding Tugas 11:**
1. Tidak perlu memilih base image OS (`ubuntu:22.04`), menjalankan `apt-get update && apt-get install`, maupun menanggung beban *patching* celah keamanan OS Linux.
2. Tidak perlu mengonfigurasi reverse proxy (Nginx) ataupun mengurus sertifikat SSL/TLS (`Let's Encrypt`) karena URL publik Render sudah otomatis menggunakan HTTPS.
3. Tidak perlu menulis skrip *entrypoint* / `systemd` / penjaga proses PID 1 agar server tetap menyala saat boot — cukup mendaftarkan *Start Command* `gunicorn app:app`.
4. Proses *build* dan *deploy* ulang terjadi otomatis setiap kali kode di-push ke GitHub.

---

## Bagian 3 - Keterbatasan PaaS: Library Sistem Operasi Khusus & Kapan IaaS/Container Lebih Tepat

Meskipun PaaS mempercepat pengembangan karena developer cukup fokus pada kode Python, model ini memiliki batas abstraksi yang jelas:

1. **Apa yang terjadi jika aplikasi membutuhkan library sistem operasi khusus?**
   Pada PaaS murni (*managed runtime* seperti Render Native Python atau PythonAnywhere), developer hanya dapat memasang paket Python murni melalui `pip` (`requirements.txt`) dan **tidak memiliki hak akses `root` untuk menjalankan `apt-get install`** atau memodifikasi filesystem sistem operasi. Akibatnya, jika aplikasi FoodGo membutuhkan dependensi level OS yang tidak tersedia secara bawaan — misalnya:
   - Driver database *proprietary* (mis. Microsoft ODBC Driver / Oracle Instant Client) atau ekstensi C dengan *shared library* khusus (`libpq-dev`, `libgeos`, `libxml2` versi tertentu).
   - Utilitas biner eksternal seperti `ffmpeg` (pemrosesan video/audio), `tesseract-ocr` beserta paket bahasa tertentu, atau `wkhtmltopdf`.
   - Layanan daemon tingkat OS yang berjalan paralel seperti `cron` job sistem, *socket* khusus, atau konfigurasi kernel (`sysctl`).
   
   Proses *build* di PaaS akan gagal saat kompilasi *wheel* (error *missing header / shared library*) atau aplikasi akan melempar error *runtime* saat memanggil binary OS yang tidak ada.

2. **Kapan IaaS atau Kontainer Custom (Tugas 11) lebih tepat dibanding PaaS?**
   - **Butuh kontrol penuh paket OS & dependensi biner non-bahasa-pemrograman:** Dengan IaaS (`VM` + `provision.sh`) atau *custom Dockerfile*, tim bebas menginstal paket `apt` apa pun dan mengunci versi library C/sistem secara persis.
   - **Butuh daemon latar belakang atau arsitektur multi-proses tingkat OS:** Skenario Tugas 11 (`cron`, `rsync`, pembersihan log sistem) jauh lebih alami dijalankan di atas server IaaS/VM dibandingkan PaaS web-app yang berorientasi pada satu proses HTTP (*request-response*).
   - **Kebutuhan keamanan, isolasi kernel, atau kepatuhan regulasi:** Ketika data sensitif mensyaratkan isolasi VM penuh, firewall VPC kustom, atau tuning parameter kernel/jaringan, IaaS menjadi pilihan wajib.
   - **Kesimpulan arsitektural:** Pilih **PaaS** ketika aplikasi berupa web/API standar berbasis runtime populer agar *time-to-market* cepat dan biaya operasional tim minimal; pilih **IaaS / Custom Container** ketika aplikasi bergantung erat pada ekosistem sistem operasi, driver khusus, atau kontrol infrastruktur mendalam.

