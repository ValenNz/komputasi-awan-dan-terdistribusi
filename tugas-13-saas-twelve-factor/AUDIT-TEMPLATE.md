# Laporan Audit Twelve-Factor App - `bad_app.py`

**Kelompok:** Kelompok Sistem Terdistribusi & Komputasi Awan
**Anggota:**
- Nuevalen Refitra Alswando (`103072430008`) - Audit Factor I (Codebase)
- Galang Herjuo Mulya (`103072430006`) - Audit Factor II (Dependencies)
- Haniel Juanta Sembiring (`103072400145`) - Audit Factor III (Config)
- Rohmatul Choirul Anam (`103072400024`) - Integrasi `fixed_app.py`, pengujian sebelum/sesudah, dan konsistensi laporan

**Objek Audit:** [`app/bad_app.py`](app/bad_app.py) (tetap utuh tidak diubah sebagai bukti kondisi awal)
**Hasil Perbaikan:** [`app/fixed_app.py`](app/fixed_app.py), [`app/requirements.txt`](app/requirements.txt), dan [`app/.env.example`](app/.env.example)

---

## Ringkasan Pemetaan Pelanggaran ke Perbaikan

| No | Lokasi di `bad_app.py` | Faktor Twelve-Factor | Ringkasan Pelanggaran | Perbaikan di Versi Baru |
|---|---|---|---|---|
| 1 | Baris 14-17, 23 (serta struktur folder `app/`) | **Factor I - Codebase** | Konfigurasi spesifik satu lingkungan produksi dan satu laptop macOS tertanam langsung di kode, sehingga satu codebase tidak bisa di-deploy ke dev/staging/prod tanpa mengedit source code atau membuat salinan/branch berbeda | Memisahkan konfigurasi sepenuhnya dari kode di `app/fixed_app.py`, menambahkan template `app/.env.example`, mengecualikan `.env` lewat `.gitignore`, serta memakai alur rilis Git terpusat (`main` + tag `tugas-13-submit`) |
| 2 | Baris 12 (`import requests`) | **Factor II - Dependencies** | Paket pihak ketiga `requests` diimpor langsung tanpa deklarasi di `requirements.txt`, tanpa penguncian versi (`==`), dan tanpa isolasi virtual environment | Membuat `app/requirements.txt` berisi `requests==2.33.1` beserta 4 dependensi transitifnya dengan versi terkunci, lalu diuji pada `venv` bersih |
| 3 | Baris 14 (`DATABASE_URL`), baris 15 (`PAYMENT_API_KEY`), baris 23 (URL endpoint) | **Factor III - Config** | Kredensial database (`admin:SuperSecret123`), API key produksi (`sk_live_...`), dan URL payment gateway ditulis hardcoded di kode; baris 36 juga mencetak password plaintext ke stdout | Membaca `DATABASE_URL`, `PAYMENT_API_KEY`, `PAYMENT_API_URL`, `PAYMENT_TIMEOUT`, dan `APP_ENV` dari environment variable dengan validasi fail-fast dan masking password (`****`) saat dicatat di log |
| 4 | Baris 17 (`LOG_PATH`) dan baris 30-32 (`catat_log`) | **Factor III - Config** (terkait Factor XI - Logs) | Asumsi path file lokal macOS milik developer tertentu (`/Users/developer-a/foodgo/logs/app.log`), langsung crash `FileNotFoundError` saat dijalankan di Windows atau server Linux | Mengalirkan log secara default ke `stdout` (stream standar cloud) melalui modul `logging`, serta menyediakan env var opsional `LOG_PATH` berbasis `pathlib.Path` yang otomatis membuat direktori induk secara cross-platform |

---

## Factor I - Codebase

> **Penanggung jawab audit:** Nuevalen Refitra Alswando (`103072430008`)

**Temuan:**
1. **Satu codebase tidak dapat dipakai lintas deploy tanpa mengubah kode (`bad_app.py` baris 14-17 dan baris 23):**
   Di dalam `bad_app.py`, alamat database produksi (`db.internal.foodgo.com`), kunci produksi (`sk_live_...`), URL endpoint payment gateway, dan path lokal `/Users/developer-a/...` menyatu dengan logika aplikasi. Jika aplikasi ingin dijalankan di lingkungan `development` (laptop tiap anggota kelompok), `staging`, dan `production`, developer terpaksa mengubah isi kode di masing-masing lingkungan atau membuat salinan file berbeda. Hal ini melanggar prinsip inti Factor I, yaitu satu codebase yang dilacak dalam version control harus identik untuk banyak deploy.
2. **Belum adanya kontrak konfigurasi aman di repositori (`app/`):**
   Folder `tugas-13-saas-twelve-factor/app/` awalnya hanya berisi `bad_app.py`, tanpa template variabel lingkungan (`.env.example`) maupun manifest dependensi (`requirements.txt`). Dalam alur kerja kelompok 4 orang dengan OS berbeda, kondisi ini memicu perubahan file kerja yang saling timpa saat `git pull`/`git push` dan memperbesar risiko kredensial lokal ikut ter-commit.
3. **Kebocoran rahasia pada output runtime (`bad_app.py` baris 36):**
   Baris `print(f"Menghubungkan ke database: {DATABASE_URL}")` mencetak kredensial utuh ke terminal dan berisiko terekam ke log pipeline CI/CD saat proses deploy berjalan.

**Perbaikan:**
1. **Satu codebase murni untuk semua lingkungan (`app/fixed_app.py`):**
   Seluruh perbedaan antar deploy (`development`, `staging`, `production`) dipindahkan ke environment variable (`APP_ENV`, `DATABASE_URL`, `PAYMENT_API_KEY`, `PAYMENT_API_URL`, `PAYMENT_TIMEOUT`, `LOG_PATH`). Pada pengujian nyata (lihat `bukti/03_after_fixed_app_failfast_dan_dev.png` dan `bukti/04_after_staging_mock_dan_verifikasi_bad_app.png`), file `fixed_app.py` yang sama persis berhasil berjalan di lingkungan `development` dan `staging` tanpa mengubah satu baris kode pun.
2. **Standarisasi pelacakan Git & pemisahan secret:**
   Menambahkan [`app/.env.example`](app/.env.example) berisi placeholder aman sebagai panduan developer baru, sedangkan file `.env` lokal tidak pernah masuk version control karena sudah terdaftar di [`.gitignore`](../.gitignore). Rilis submission ditandai lewat Git tag (`tugas-13-submit`) di atas branch `main` agar setiap deploy dapat ditelusuri ke commit yang persis.
3. **Menjaga `bad_app.py` tetap utuh:**
   Verifikasi `git diff -- bad_app.py` dan `git status -s -- bad_app.py` kosong, membuktikan kode awal tetap terjaga sebagai baseline audit.

---

## Factor II - Dependencies

> **Penanggung jawab audit:** Galang Herjuo Mulya (`103072430006`)

**Temuan:**
1. **Dependency eksternal tidak dideklarasikan (`bad_app.py` baris 12):**
   Kode mengimpor library eksternal `import requests`, tetapi di dalam folder `tugas-13-saas-twelve-factor/app/` sama sekali tidak tersedia `requirements.txt` ataupun manifest paket lainnya. Ketika `bad_app.py` dijalankan di virtual environment baru (`venv_clean`) tanpa instalasi paket global laptop, aplikasi langsung gagal pada baris 12 dengan error:
   ```text
   ModuleNotFoundError: No module named 'requests'
   ```
   Bukti error ini terekam pada [`bukti/01_before_bad_app_error.png`](bukti/01_before_bad_app_error.png).
2. **Tidak ada penguncian versi (*version pinning*) maupun isolasi runtime:**
   Mengandalkan `requests` yang kebetulan sudah terpasang global di laptop developer atau menulis `requests` tanpa versi spesifik (`==`) berbahaya bagi aplikasi SaaS. Perubahan versi minor/mayor pada `requests` maupun sub-dependensinya (`urllib3`, `certifi`, `charset-normalizer`, `idna`) bisa menyebabkan perbedaan validasi sertifikat SSL, perubahan perilaku timeout/retry, atau error kompatibilitas antara laptop developer dan server produksi.

**Perbaikan:**
1. **Deklarasi eksplisit dengan versi terkunci di [`app/requirements.txt`](app/requirements.txt):**
   Seluruh dependency utama beserta dependensi transitifnya dikunci secara eksak menggunakan operator `==` sesuai hasil pengujian pada Python `3.12.9` di virtual environment terisolasi:
   ```text
   certifi==2026.2.25
   charset-normalizer==3.4.7
   idna==3.11
   requests==2.33.1
   urllib3==2.6.3
   ```
2. **Isolasi lingkungan eksekusi dengan `venv`:**
   Proses instalasi diuji dari nol pada virtual environment bersih (`py -m venv venv`, lalu `pip install -r requirements.txt` dan diverifikasi memakai `pip freeze`). Output `pip freeze` cocok 100% dengan isi `app/requirements.txt` (lihat [`bukti/02_venv_install_requirements.png`](bukti/02_venv_install_requirements.png)), dan folder `venv/` sudah diabaikan di `.gitignore` agar tidak masuk ke repositori Git.

---

## Factor III - Config

> **Penanggung jawab audit:** Haniel Juanta Sembiring (`103072400145`)

**Temuan 1 (Kredensial dan endpoint hardcoded):**
- **Baris 14:** `DATABASE_URL = "postgresql://admin:SuperSecret123@db.internal.foodgo.com:5432/orders"` menanamkan username, password database produksi (`SuperSecret123`), hostname internal, port, dan nama database langsung di kode.
- **Baris 15:** `PAYMENT_API_KEY = "sk_live_4f9a8b2c1d3e4f5a6b7c8d9e0f1a2b3c"` menanamkan API key produksi (terlihat dari prefiks `sk_live_`) secara plaintext di source code.
- **Baris 23:** Endpoint `"https://api.paymentgateway.example.com/v1/notify"` di dalam fungsi `kirim_notifikasi_pembayaran()` ditulis hardcoded sehingga tidak bisa diarahkan ke server sandbox/mock saat pengujian lokal atau staging.
- **Baris 22:** Pemanggilan `requests.post(...)` belum memiliki batas waktu (`timeout`) yang dapat dikonfigurasi dari environment.
- **Baris 36:** `print(f"Menghubungkan ke database: {DATABASE_URL}")` mencetak password database apa adanya ke terminal/log (terlihat jelas pada `bukti/01_before_bad_app_error.png` baris output cyan).

**Perbaikan 1:**
- Seluruh konfigurasi sensitif dan spesifik lingkungan dipindahkan ke environment variable yang dibaca oleh fungsi `load_config()` di [`app/fixed_app.py`](app/fixed_app.py):
  - `DATABASE_URL` (wajib, tanpa default rahasia)
  - `PAYMENT_API_KEY` (wajib, tanpa default rahasia)
  - `PAYMENT_API_URL` (wajib, memungkinkan pergantian ke sandbox/staging/mock endpoint)
  - `APP_ENV` (opsional, default `development`)
  - `PAYMENT_TIMEOUT` (opsional, default `10` detik, divalidasi bernilai numerik positif)
- Menambahkan mekanisme **fail-fast**: jika salah satu dari `DATABASE_URL`, `PAYMENT_API_KEY`, atau `PAYMENT_API_URL` belum diset di environment, aplikasi langsung berhenti saat startup dengan pesan `[ERROR KONFIGURASI]` yang jelas dan exit code `1` (terbukti di `bukti/03_after_fixed_app_failfast_dan_dev.png`).
- Menambahkan fungsi `mask_database_url()` menggunakan `urllib.parse.urlsplit` agar password di `DATABASE_URL` selalu disamarkan menjadi `****` sebelum dicatat ke log (misalnya `postgresql://dev_user:****@localhost:5432/foodgo_orders_dev`).
- Menyediakan helper opsional `load_local_env_file()` memakai standard library Python untuk kenyamanan uji lokal dengan file `.env`, tanpa pernah menimpa environment variable sistem (`os.environ.setdefault`).

**Temuan 2 (Path lokal hardcoded dan asumsi mesin developer):**
- **Baris 17:** `LOG_PATH = "/Users/developer-a/foodgo/logs/app.log"` mengasumsikan struktur direktori macOS milik satu orang developer (`developer-a`).
- **Baris 30-32:** Fungsi `catat_log()` langsung memanggil `open(LOG_PATH, "a")` tanpa membuat direktori induk dan tanpa alternatif output stream.
- Saat `bad_app.py` dijalankan pada laptop Windows kelompok kami (`DESKTOP-LNBEAOB`) sesudah `requests` terpasang, program langsung crash dengan error:
  ```text
  FileNotFoundError: [Errno 2] No such file or directory: '/Users/developer-a/foodgo/logs/app.log'
  ```
  Error yang sama juga akan terjadi di container Linux, PaaS, maupun laptop macOS milik anggota tim lain yang username-nya bukan `developer-a`.

**Perbaikan 2:**
- Menghapus total path `/Users/developer-a/foodgo/logs/app.log` dari kode.
- Mengubah fungsi `catat_log()` dan `setup_logger()` di `app/fixed_app.py` agar secara default menulis log sebagai **event stream ke `stdout`** (`logging.StreamHandler(sys.stdout)`), sehingga dapat langsung ditangkap oleh Docker, Kubernetes, Render, maupun sistem agregasi log cloud tanpa bergantung pada path filesystem lokal.
- Jika operator memang ingin menyimpan salinan log ke file, lokasi file diatur secara eksplisit lewat environment variable opsional `LOG_PATH`. Path tersebut diproses dengan `pathlib.Path(log_path).expanduser()` (cross-platform Windows/Linux/macOS) dan direktori induknya dibuat otomatis dengan `mkdir(parents=True, exist_ok=True)`.

---

## Mengapa Konfigurasi di Environment Variable Lebih Baik daripada Hardcoded (dan Skenario Kegagalan Konkret)

Menyimpan konfigurasi di environment variable jauh lebih aman, portabel, dan mudah dioperasikan dibandingkan menulisnya langsung di kode sumber karena alasan berikut:

1. **Pemisahan tegas antara kode (publik/bersama) dan rahasia (privat/per deploy):**
   Menurut prinsip Twelve-Factor, uji paling sederhana untuk Factor III adalah: *apakah source code aplikasi bisa dijadikan open-source detik ini juga tanpa membocorkan satu pun kredensial?* Dengan environment variable, jawabannya **ya**. Kode tetap bersih di repositori Git, sementara nilai rahasia hanya disuntikkan saat runtime oleh OS, container runtime, atau Secret Manager.
2. **Satu artefak kode untuk banyak lingkungan tanpa rebuild:**
   Deployment ke `development`, `staging`, dan `production` cukup memakai image atau commit yang persis sama. Mengubah endpoint API, ukuran timeout, atau kredensial database tidak menuntut modifikasi source code, commit baru, maupun build ulang.
3. **Portabilitas lintas sistem operasi dan infrastruktur cloud:**
   Aplikasi tidak lagi terikat pada folder pribadi laptop developer tertentu, sehingga masalah klasik "jalan di laptop saya, error di server" dapat dicegah sejak awal.

### Skenario Konkret yang Bisa Gagal Jika Prinsip Factor III Dilanggar

1. **Skenario 1 - Kredensial produksi bocor ke repositori GitHub publik (risiko keamanan berat, dibahas lanjut di Tugas 14):**
   Seorang anggota tim tanpa sengaja mem-push `bad_app.py` ke repositori publik GitHub (atau repositori internal yang bocor). Bot pemindai rahasia otomatis (*automated secret scraper*) yang memantau GitHub secara real-time dapat menemukan pola `sk_live_4f9a8b2c...` dan string `postgresql://admin:SuperSecret123@...` dalam hitungan detik sampai menit. Sekalipun developer buru-buru menghapus baris tersebut di commit berikutnya, rahasia itu **tetap tersimpan permanen di dalam riwayat commit Git** (`git log -p`). Akibatnya, penyerang dapat mengakses database pesanan atau menyalahgunakan API payment gateway untuk transaksi/refund ilegal, memaksa tim melakukan rotasi kredensial darurat dan pembersihan riwayat Git.
2. **Skenario 2 - Kecelakaan lintas lingkungan (*cross-environment incident*) saat developer menguji fitur baru:**
   Karena `DATABASE_URL`, `PAYMENT_API_KEY` (`sk_live_...`), dan URL payment gateway produksi tertanam langsung di kode, seorang developer yang berniat menjalankan pengujian lokal di laptopnya bisa secara tidak sengaja mengirim notifikasi pembayaran palsu ke payment gateway produksi sungguhan atau memodifikasi data pada database `orders` produksi. Dengan environment variable terpisah per lingkungan (`sk_test_...` dan `db_dev` di lokal; `sk_live_...` dan `db_prod` hanya di server produksi), kecelakaan semacam ini dapat dicegah.
3. **Skenario 3 - Aplikasi langsung crash saat dipindahkan ke laptop anggota lain atau server produksi:**
   Path hardcoded `/Users/developer-a/foodgo/logs/app.log` hanya ada di laptop macOS milik `developer-a`. Begitu kode di-pull oleh rekan tim di Windows (`D:\...`) atau di-deploy ke container Ubuntu (`/app`), proses startup langsung gagal dengan `FileNotFoundError` (seperti terbukti langsung di `bukti/01_before_bad_app_error.png`), sehingga aplikasi gagal naik saat jam rilis.
4. **Skenario 4 - Rotasi kredensial darurat menjadi lambat dan rawan downtime:**
   Jika password database atau API key harus diganti berkala (kebijakan keamanan) atau saat terjadi insiden kebocoran, kode yang hardcoded memaksa developer mengedit file, membuat commit, menjalankan pipeline CI/CD, dan membangun ulang aplikasi. Sebaliknya, dengan environment variable, operator cukup memperbarui nilai secret di dashboard platform/secret manager dan me-restart container dalam hitungan detik tanpa menyentuh kode.

---

## Ringkasan Perubahan di `fixed_app.py`

Dibandingkan dengan [`app/bad_app.py`](app/bad_app.py), berikut daftar perubahan spesifik yang diterapkan pada [`app/fixed_app.py`](app/fixed_app.py) beserta berkas pendukungnya:

1. **Menghapus seluruh nilai rahasia, endpoint, dan path hardcoded:** Konstanta `DATABASE_URL`, `PAYMENT_API_KEY`, `LOG_PATH`, serta URL payment gateway di `kirim_notifikasi_pembayaran()` tidak lagi ditulis di dalam kode.
2. **Menambahkan `load_config()` dengan validasi fail-fast:** Membaca `APP_ENV`, `DATABASE_URL`, `PAYMENT_API_KEY`, `PAYMENT_API_URL`, `PAYMENT_TIMEOUT`, dan `LOG_PATH` dari `os.environ`, serta langsung mengembalikan pesan error yang jelas (`exit code 1`) jika variabel wajib belum diisi.
3. **Menambahkan `load_local_env_file()` (opsional):** Mendukung pembacaan file `.env` lokal saat pengembangan tanpa menimpa environment variable OS dan tanpa menambah dependensi eksternal baru.
4. **Menambahkan `mask_database_url()`:** Menyamarkan bagian password pada `DATABASE_URL` menjadi `****` sebelum dicatat ke stdout/log, mencegah kebocoran kredensial di log runtime.
5. **Mengganti `open(LOG_PATH, "a")` dengan `setup_logger()` dan `catat_log()` berbasis `logging`:** Default menulis ke `stdout` (stream standar cloud), serta mendukung `LOG_PATH` opsional secara cross-platform dengan pembuatan direktori induk otomatis (`Path.mkdir(parents=True, exist_ok=True)`).
6. **Menambahkan parameter `timeout` pada `requests.post()`:** Mencegah pemanggilan HTTP ke payment gateway menggantung tanpa batas jika layanan eksternal lambat merespons.
7. **Menambahkan `app/requirements.txt` dan `app/.env.example`:** Mengunci versi `requests==2.33.1` beserta seluruh dependensi transitifnya (`certifi`, `charset-normalizer`, `idna`, `urllib3`) dan mendokumentasikan daftar variabel lingkungan yang dibutuhkan.
8. **Mempertahankan `app/bad_app.py` 100% utuh:** Tidak ada satu karakter pun yang diubah pada `app/bad_app.py` sebagai bukti kondisi awal sebelum audit.
