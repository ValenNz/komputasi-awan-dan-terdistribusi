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
| **Nuevalen Refitra Alswando** | 103072430008 | Melengkapi implementasi endpoint `/` dan `/health` di `app/app.py` (info kelompok, waktu WIB, metadata runtime, env `PORT`) serta penyusunan analisis keterbatasan library OS khusus pada PaaS |
| **Galang Herjuo Mulya** | 103072430006 | Pengujian lokal aplikasi di `venv`, verifikasi dependensi `app/requirements.txt` (`flask==3.0.3`, `gunicorn==22.0.0`), pengecekan respon HTTP `/` dan `/health`, serta dokumentasi skenario kapan IaaS lebih tepat dibanding PaaS |
| **Haniel Juanta Sembiring** | 103072400145 | Deployment aplikasi ke platform PaaS **PythonAnywhere** (Free Tier Beginner tanpa kartu kredit), konfigurasi Bash console (`git clone`, `venv`, `pip install`), pengaturan tab **Web** & file **WSGI**, serta pengambilan seluruh bukti screenshot di `bukti/` |
| **Rohmatul Choirul Anam** | 103072400024 | Pengujian akses URL publik live (`/` dan `/health`), penyusunan tabel *Shared Responsibility* (Developer vs Platform PaaS dibanding Tugas 11 IaaS), serta pencatatan kendala & langkah konfigurasi di `JURNAL.md` |

---

## Bagian 1 - Link Aplikasi Aktif, Implementasi Flask, & Bukti Deployment (Nuevalen, Galang, & Haniel)

> **Kontributor:**
> - **Nuevalen Refitra Alswando (103072430008):** Implementasi `app/app.py`
> - **Galang Herjuo Mulya (103072430006):** Pengujian lokal (`venv`) dan verifikasi endpoint
> - **Haniel Juanta Sembiring (103072400145):** Deployment ke PythonAnywhere, konfigurasi WSGI, dan pengumpulan bukti screenshot

### 1.1 Link Aplikasi Publik Aktif (PythonAnywhere Free Tier)

- **Platform PaaS:** **PythonAnywhere** - Free Tier `Beginner` (USD 0/bulan, tanpa kartu kredit)
- **URL Aplikasi Utama:** https://gatoo.pythonanywhere.com/
- **URL Endpoint Health:** https://gatoo.pythonanywhere.com/health
- **Status Akses:** **Aktif (`200 OK`)** hingga **30 Januari 2027** (dapat diperpanjang gratis 1 klik lewat tombol *Run until 1 month from today* di tab Web; tidak mengalami *sleep* 15 menit sehingga langsung merespons ketika dibuka dosen/asisten).

*(Catatan: Kelompok awalnya mencoba Render Free Tier, namun saat menekan Deploy muncul verifikasi kartu kredit Stripe sebesar USD 1. Sesuai aturan bebas biaya & tanpa kartu kredit pada `README.md`, deployment langsung dialihkan ke **PythonAnywhere Beginner Free Tier**).*

### 1.2 Ringkasan Implementasi `app/app.py` & Hasil Pengujian

Skeleton [`app/app.py`](app/app.py) dilengkapi sesuai `# TODO 1` dan `# TODO 2` dengan dependensi [`app/requirements.txt`](app/requirements.txt) (`flask==3.0.3`, `gunicorn==22.0.0`):
1. **Endpoint `GET /` (`# TODO 1`):** Mengembalikan halaman HTML status yang menampilkan nama kelompok, daftar 4 anggota + NIM, waktu server WIB (`UTC+7`), hostname instance, versi Python, port aktif, dan tautan `/health`.
2. **Endpoint `GET /health` (`# TODO 2`):** Mengembalikan JSON status sehat `200 OK` berisi `status`, `service`, `kelompok`, dan `timestamp` ISO-8601 WIB.

**Perbandingan Hasil Uji Lokal vs Live di PythonAnywhere:**

| Pengujian | URL yang Diakses | Status HTTP | Hostname Instance | Versi Python | Waktu Uji (WIB) |
|---|---|---|---|---|---|
| **Uji Lokal (`venv` Windows)** | `http://127.0.0.1:5000/` & `/health` | `200 OK` | `DESKTOP-LNBEAOB` | `3.12.9` | `2026-12-31 00:15:14 WIB` |
| **Live PaaS (PythonAnywhere)** | `https://gatoo.pythonanywhere.com/` | `200 OK` | `blue-liveweb49` | `3.10.12` | `2026-12-31 00:46:57 WIB` |
| **Live Health Endpoint** | `https://gatoo.pythonanywhere.com/health` | `200 OK` | `blue-liveweb49` | `3.10.12` | `2026-12-31 00:47:30 WIB` |

Respon JSON aktual dari `https://gatoo.pythonanywhere.com/health`:
```json
{
  "kelompok": "Kelompok Sistem Terdistribusi & Komputasi Awan (Nuevalen, Galang, Haniel, Rohmatul Choirul Anam)",
  "service": "foodgo-paas-app",
  "status": "ok",
  "timestamp": "2026-12-31T00:47:30.199555+07:00"
}
```

### 1.3 Bukti Screenshot Aplikasi Live & Dashboard Platform (`bukti/`)

1. **Uji Lokal di `venv` (`http://127.0.0.1:5000/`):** [`bukti/01_uji_lokal_venv.png`](bukti/01_uji_lokal_venv.png)
2. **Bash Console PythonAnywhere (`git clone`, pembuatan `foodgo-venv`, & `pip install -r requirements.txt`):** [`bukti/02_pythonanywhere_console_clone_dan_install.png`](bukti/02_pythonanywhere_console_clone_dan_install.png)
3. **Konfigurasi Dashboard Tab Web & WSGI (`Gatoo.pythonanywhere.com`):** [`bukti/03_pythonanywhere_web_konfigurasi.png`](bukti/03_pythonanywhere_web_konfigurasi.png)
4. **Aplikasi Live Diakses di Browser (`https://gatoo.pythonanywhere.com/`):**

   ![Live App PythonAnywhere](bukti/04_live_app_browser.png)

5. **Endpoint Health Live di Browser (`https://gatoo.pythonanywhere.com/health`):**

   ![Live Health JSON](bukti/05_live_app_health_json.png)

---

## Bagian 2 - Analisis Tanggung Jawab: Developer vs Platform PaaS (Rohmatul Choirul Anam & Haniel)

> **Kontributor:** Rohmatul Choirul Anam (103072400024) & Haniel Juanta Sembiring (103072400145)

Berbeda dengan **Tugas 11 (IaaS)** di mana kelompok harus menyiapkan `Dockerfile` berbasis `ubuntu:22.04`, menjalankan `apt-get install`, mengatur `tzdata`, menulis `provision.sh`, serta menjaga daemon/proses sendiri, pada **Tugas 12 (PaaS - PythonAnywhere)** seluruh lapisan infrastruktur, OS, web server, hingga HTTPS otomatis dikelola oleh platform. Pembagian ini mencerminkan **Shared Responsibility Model** (yang akan dibahas lebih dalam pada Tugas 14):

| Lapisan / Aspek Pengelolaan | Cara di Tugas 11 (IaaS / Simulasi VM) | Cara di Tugas 12 (PaaS - PythonAnywhere) | Penanggung Jawab di PaaS |
|---|---|---|---|
| **Data Center, Server Fisik, Storage, & Jaringan** | Dikelola penyedia infrastruktur / host | Dikelola penuh oleh PythonAnywhere (node `blue-liveweb49`) | **Platform (PythonAnywhere)** |
| **Virtualisasi & Isolasi Lingkungan Host** | Dikelola penyedia / Docker Engine | Dikelola penuh oleh PythonAnywhere | **Platform (PythonAnywhere)** |
| **Sistem Operasi & *OS Security Patching*** | **Developer** memilih `ubuntu:22.04`, menjalankan `apt-get update`, dan menanggung patch keamanan OS | PythonAnywhere mengelola OS Linux server beserta pembaruan keamanannya secara otomatis | **Platform (PythonAnywhere)** |
| **Runtime Python & Lingkungan Virtualenv** | **Developer** menginstal `python3`, `curl`, `cron`, `tzdata` lewat `apt` | PythonAnywhere sudah menyediakan runtime `Python 3.10.12` siap pakai; developer hanya memasang paket `pip` ke `foodgo-venv` | **Platform (runtime) & Developer (daftar paket `pip`)** |
| **Web Server, WSGI Worker, & Routing Domain/Port** | **Developer** menjalankan proses HTTP & mapping port secara manual | PythonAnywhere menyediakan web server uWSGI/Nginx, routing domain `gatoo.pythonanywhere.com`, dan manajemen worker otomatis | **Platform (PythonAnywhere)** |
| **Sertifikat TLS / HTTPS** | **Developer** harus konfigurasi Nginx + Certbot manual jika butuh HTTPS | PythonAnywhere otomatis menyediakan dan memperpanjang sertifikat HTTPS untuk `https://gatoo.pythonanywhere.com` | **Platform (PythonAnywhere)** |
| **Kode Aplikasi & Endpoint HTTP** | **Developer** | **Developer** (`app/app.py` dan pengaitan entry WSGI `from app import app as application`) | **Developer (Kelompok)** |
| **Daftar Dependensi & Konfigurasi Aplikasi** | **Developer** | **Developer** (`app/requirements.txt`, path source code, dan virtualenv) | **Developer (Kelompok)** |
| **Data & Keamanan Logika Aplikasi** | **Developer** | **Developer** (validasi input, autentikasi, manajemen secret aplikasi) | **Developer (Kelompok)** |

**Hal konkret yang tidak perlu lagi kami urus sendiri di PaaS dibanding Tugas 11:**
1. **Tidak mengurus OS dan *patching* keamanan:** Kami tidak lagi memilih base image Linux, menjalankan `apt-get update && apt-get install`, atau memantau pembaruan paket sistem operasi.
2. **Tidak mengonfigurasi web server / reverse proxy dan HTTPS:** Di Tugas 10 dan 11 kami harus mengatur konfigurasi Nginx, port container, dan layanan HTTP sendiri; di PythonAnywhere cukup menunjuk objek Flask pada file WSGI dan menekan tombol **Reload**, maka layanan langsung aktif dengan sertifikat HTTPS valid.
3. **Tidak perlu menjaga proses agar tetap hidup secara manual:** Tidak perlu menulis trik `exec tail -f` atau skrip daemon agar server tidak berhenti, karena siklus hidup proses WSGI dikelola penuh oleh platform.
4. **Pembaruan aplikasi cepat:** Ketika ada perubahan kode di GitHub, cukup menjalankan `git pull` di Bash console dan menekan tombol **Reload** tanpa membangun ulang image OS dari awal.

---

## Bagian 3 - Keterbatasan PaaS pada Library OS Khusus & Kapan IaaS/Kontainer Lebih Tepat (Nuevalen & Galang)

> **Kontributor:** Nuevalen Refitra Alswando (103072430008) & Galang Herjuo Mulya (103072430006)

### 3.1 Apa yang Terjadi Jika Aplikasi Membutuhkan Library Sistem Operasi Khusus?

Pada layanan PaaS berbasis *managed runtime* seperti **PythonAnywhere**, akses pengguna dibatasi pada ruang user biasa (`/home/Gatoo`) dan manajer paket Python (`pip` di dalam virtualenv). Pengembang **tidak memiliki hak akses `root` (`sudo`)** untuk menjalankan `apt-get install`, mengubah konfigurasi `/etc/`, atau memasang driver/modul kernel.

Apabila aplikasi FoodGo memerlukan komponen level sistem operasi yang tidak disediakan secara bawaan oleh image sistem PythonAnywhere, misalnya:
- **Driver database *proprietary* atau library native C** seperti Microsoft ODBC Driver (`msodbcsql18`), Oracle Instant Client, atau *shared library* C versi tertentu (`libgeos`, `libxml2`, `libpq-dev`).
- **Binary utilitas eksternal** seperti `ffmpeg` (pengolahan audio/video), `tesseract-ocr` beserta model bahasa tambahan, atau `wkhtmltopdf` versi kustom.
- **Layanan daemon tingkat OS atau akses jaringan khusus** seperti daemon `cron` sistem (`/etc/cron.d/`), *outbound connection* ke API eksternal bebas (pada PythonAnywhere Free Tier, akses internet keluar dibatasi hanya ke daftar *allowlist*), atau tuning parameter kernel (`sysctl`).

Maka akan muncul dua kendala nyata di PaaS:
1. **Instalasi gagal saat `pip install`:** Paket Python yang membutuhkan kompilasi ekstensi C gagal terpasang karena *header file* (`.h`) atau *shared library* (`.so`) level OS tidak ada dan tidak bisa diinstal via `apt`.
2. **Error saat *runtime*:** Aplikasi memunculkan `FileNotFoundError`, `OSError: cannot open shared object file`, atau `ConnectionRefusedError` ketika memanggil binary OS maupun endpoint eksternal yang dibatasi platform.

### 3.2 Kapan IaaS atau Kontainer Custom (Tugas 11) Lebih Tepat Dibanding PaaS?

| Kondisi Kebutuhan Sistem FoodGo | Pilihan Lebih Tepat | Alasan Teknis |
|---|---|---|
| Aplikasi web / REST API Python standar tanpa dependensi biner OS khusus | **PaaS** (Tugas 12) | Pengembang cukup fokus menulis kode Python; tidak perlu mengurus OS, HTTPS, reverse proxy, maupun server patching. |
| Butuh driver khusus, binary OS (`ffmpeg`, `tesseract`, `rsync`), atau versi library C spesifik | **IaaS / Custom Container** (Tugas 11) | Pada VM IaaS atau `Dockerfile` kustom, tim memegang akses `root` dan bebas menginstal paket `apt` apa pun sesuai kebutuhan aplikasi. |
| Menjalankan pekerjaan terjadwal sistem (`cron`), pembersihan log file host, atau beberapa daemon OS paralel | **IaaS / Custom Container** (Tugas 11) | Skenario seperti Tugas 11 (`cron` + `rsync` + `find` + HTTP server lokal) jauh lebih cocok di server IaaS karena PaaS web app difokuskan untuk beban kerja HTTP WSGI/ASGI. |
| Butuh koneksi jaringan keluar tanpa *allowlist*, isolasi kernel penuh, atau firewall VPC kustom | **IaaS (VM Penuh)** | VM IaaS menyediakan isolasi hypervisor penuh, kontrol *Security Group*/VPC bebas, serta disk penyimpanan persisten (EBS) yang tidak dibatasi kebijakan *shared PaaS*. |

**Kesimpulan:** PaaS seperti PythonAnywhere sangat efisien untuk men-deploy aplikasi web Python standar dengan biaya nol dan beban operasional minimal. Namun ketika aplikasi membutuhkan library/driver OS khusus, daemon background tingkat sistem, atau kontrol infrastruktur jaringan dan keamanan penuh, tim harus memilih **IaaS** atau **custom container** seperti pada Tugas 11.
