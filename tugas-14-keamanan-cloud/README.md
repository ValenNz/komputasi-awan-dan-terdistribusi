# Tugas 14 (Pekan 14) — Keamanan Cloud

**Materi terkait:** Shared Responsibility Model, Identity & Access Management (IAM).

## Studi Kasus

Terjadi kebocoran data karena *access key* cloud (kredensial API) **ter-commit ke repositori GitHub publik**. Ini salah satu insiden keamanan cloud paling umum — bot pemindai otomatis di internet menemukan kredensial semacam ini **dalam hitungan menit** setelah ter-push ke repo publik.

## Tugas Kelompok

### Bagian 1 — Scan Repositori Sendiri (Wajib, Gratis, Cukup Laptop)

Gunakan **[Gitleaks](https://github.com/gitleaks/gitleaks)** (tool open-source gratis, jalan sepenuhnya lokal, tidak mengirim data kalian ke server manapun) untuk memindai **seluruh riwayat commit** repo fork kalian, mencari kredensial yang mungkin pernah ter-commit (termasuk dari tugas-tugas sebelumnya).

Instalasi (pilih sesuai OS, semua gratis):
```bash
# Mac (Homebrew)
brew install gitleaks

# Linux/Windows: download binary dari https://github.com/gitleaks/gitleaks/releases
```

Jalankan dari root repo kalian:
```bash
gitleaks detect --source . --verbose --report-path tugas-14-keamanan-cloud/bukti/gitleaks-report.json
```

- Jika ditemukan kredensial (termasuk yang sengaja dibuat contoh di Tugas 13 `bad_app.py` — itu memang ditaruh di sana **sebagai bahan latihan**, bukan kredensial asli), dokumentasikan temuannya.
- Simpan laporan (`gitleaks-report.json`) di folder `bukti/`.

### Bagian 2 — Praktik GitHub Secrets

1. Buat **GitHub Secret** di repo fork kalian (Settings → Secrets and variables → Actions), misalnya secret bernama `DUMMY_API_KEY` berisi nilai contoh (bukan kredensial asli).
2. Lengkapi `# TODO` di [`../.github/workflows/tugas-14-ci-example.yml`](../.github/workflows/tugas-14-ci-example.yml) — workflow GitHub Actions sederhana yang **memakai** secret tersebut sebagai environment variable saat berjalan, TANPA pernah menampilkan nilainya di log. **Catatan penting:** GitHub Actions hanya mengenali workflow yang berada di `.github/workflows/` pada **root repositori**, bukan di dalam folder tugas — karena itu file workflow-nya ditaruh di root, cukup dibatasi (`paths:`) agar hanya terpicu saat folder `tugas-14-keamanan-cloud/` berubah.
3. Jalankan workflow (push ke repo, atau trigger manual di tab Actions), tunjukkan di log bahwa secret tidak pernah tercetak dalam bentuk plain text (GitHub otomatis mask nilai secret di log — buktikan ini).
4. Screenshot halaman Settings → Secrets (tanpa membuka nilai secret-nya, cukup nama secretnya) dan log run workflow, simpan di `bukti/`.

### Bagian 3 — Analisis Shared Responsibility Model

Tulis di `README.md`:
1. Dalam kebocoran *access key* di skenario ini, bagian mana yang jadi **tanggung jawab penyedia cloud** dan bagian mana yang jadi **tanggung jawab pengguna** (developer)? Gunakan kerangka *Shared Responsibility Model*.
2. Kaitkan dengan `.gitignore` — jelaskan kenapa file `.env` (berisi config asli, ingat Tugas 13) **tidak boleh** ikut ter-commit, dan bagaimana `.gitignore` mencegah ini (lihat contoh di `.gitignore` folder ini).
3. Jelaskan konsep **least privilege** dalam IAM — kenapa access key sebaiknya dibatasi izinnya (mis. hanya bisa baca, tidak bisa hapus) dibanding memberi akses penuh (admin/root) ke semua service.

## Struktur Submission

```
tugas-14-keamanan-cloud/
├── README.md                          # Analisis Shared Responsibility Model + Least Privilege
├── JURNAL.md
├── .gitignore                          # Sudah disediakan sebagai contoh
├── .env.example                        # Template config (nilai asli TIDAK PERNAH di-commit)
└── bukti/
    ├── gitleaks-report.json
    └── (screenshot GitHub Secrets settings, log workflow run)

# Catatan: file workflow-nya ada di root repo, BUKAN di folder ini:
# .github/workflows/tugas-14-ci-example.yml   # Lengkapi TODO di sini
```

## Rubrik Penilaian (Tugas 14)

| Komponen | Bobot | Kriteria |
|---|---|---|
| Hasil scan Gitleaks & dokumentasinya | 25% | Laporan lengkap, temuan (jika ada) dijelaskan |
| Implementasi GitHub Secrets & workflow | 30% | Secret dipakai benar, tidak pernah tercetak plain text di log |
| Analisis Shared Responsibility Model | 30% | Pemetaan tanggung jawab spesifik ke skenario kebocoran, bukan definisi umum |
| Proses & kontribusi kelompok | 15% | `JURNAL.md`, commit history |

## Batasan Penggunaan AI (Level 2)

Kebijakan **Level 2 (AI Assisted Idea Generation & Structuring)** berlaku — lihat [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Boleh bertanya ke AI gambaran umum Shared Responsibility Model/IAM untuk brainstorming; **tidak boleh** meminta AI menuliskan isi `# TODO` di workflow atau analisis akhir. Catat pemakaian AI di "Log Penggunaan AI" pada `JURNAL.md`.

- `README.md` wajib menjelaskan mengapa GitHub bisa otomatis mem-mask nilai secret di log Actions (apa mekanismenya, dan apa keterbatasannya — mis. tetap bisa bocor jika secret di-decode/encode ulang dalam log).

---

## Pembagian Kontribusi Anggota

| Nama | NIM | Kontribusi Utama |
|---|---|---|
| **Nuevalen Refitra Alswando** | 103072430008 | Instalasi & eksekusi pemindaian `gitleaks` pada seluruh riwayat commit repositori (`88 commits`), verifikasi `bukti/gitleaks-report.json`, serta klasifikasi temuan |
| **Galang Herjuo Mulya** | 103072430006 | Pembuatan dan pengujian GitHub Secret `DUMMY_API_KEY` pada *Settings → Secrets and variables → Actions* serta pengujian pemicu `workflow_dispatch` |
| **Haniel Juanta Sembiring** | 103072400145 | Penyelesaian [`.github/workflows/tugas-14-ci-example.yml`](../.github/workflows/tugas-14-ci-example.yml) (validasi metadata & simulasi otorisasi API via `curl -v`), verifikasi hasil masking `***`, serta analisis mekanisme & batasan masking GitHub Actions |
| **Rochmatul Choirul Anam** | 103072400024 | Analisis *Shared Responsibility Model* pada kasus kebocoran *access key*, analisis peran `.gitignore` & `.env.example`, penjelasan *IAM Least Privilege*, serta penyusunan dokumentasi `README.md` dan `JURNAL.md` |

---

## Bagian 1 - Hasil Scan Gitleaks & Dokumentasi Temuan

Pemindaian dilakukan dari root repositori menggunakan **Gitleaks v8.30.1** dengan perintah:

```bash
gitleaks detect --source . --verbose --report-path tugas-14-keamanan-cloud/bukti/gitleaks-report.json
```

**Ringkasan Hasil Scan Aktual ([`bukti/gitleaks-report.json`](bukti/gitleaks-report.json)):**
- **Cakupan scan:** `88 commits scanned` (`~763.40 KB`, waktu eksekusi `727 ms`).
- **Jumlah temuan:** **`2 leaks found`** (exit code `1`).

| No | File & Baris | Commit | Rule ID & Entropy | Deskripsi & Klasifikasi | Tindak Lanjut |
|---|---|---|---|---|---|
| 1 | `tugas-13-saas-twelve-factor/app/bad_app.py` (baris 16) | `5bdf092f9d6d7fc84410907a34d7786e34d24132` | `stripe-access-token` (`Entropy: 4.327567`) | Menemukan variabel `PAYMENT_API_KEY = "sk_live_4f9a...2b3c"` *(disamarkan)*. Merupakan **dummy secret latihan** yang sengaja ditaruh di skeleton Tugas 13 sebagai contoh anti-pattern *hardcoded credentials* Twelve-Factor App, bukan kunci Stripe produksi asli. | Tidak aktif di layanan nyata; pada Tugas 13 implementasi bersih sudah memindahkan config ke `os.environ`. |
| 2 | `tugas-13-saas-twelve-factor/AUDIT-TEMPLATE.md` (baris 83) | `a7330ddb74fdf3132e42b6d853ecb39eb2c1af37` | `stripe-access-token` (`Entropy: 4.327567`) | Kutipan dokumentasi audit Tugas 13 yang membahas temuan `PAYMENT_API_KEY` pada `bad_app.py`. | Merupakan referensi dokumentasi dari temuan nomor 1; pelajaran pentingnya: secret yang pernah masuk riwayat Git tetap terlacak di commit lama meskipun sudah dihapus dari HEAD, sehingga kredensial nyata wajib di-*revoke/rotate* segera. |

---

## Bagian 2 - Praktik GitHub Secrets & Mekanisme Masking Log

### 2.1 Implementasi Workflow (`.github/workflows/tugas-14-ci-example.yml`)

Workflow pada [`../.github/workflows/tugas-14-ci-example.yml`](../.github/workflows/tugas-14-ci-example.yml) menggunakan trigger `workflow_dispatch` dan `push` khusus path `tugas-14-keamanan-cloud/**`:
1. Membaca secret `${{ secrets.DUMMY_API_KEY }}` sebagai environment variable `DUMMY_API_KEY`.
2. Memastikan secret tidak kosong (`[ -z "${DUMMY_API_KEY:-}" ]`), lalu hanya mencetak metadata aman berupa panjang karakter (`${#DUMMY_API_KEY}`) dan 12 karakter awal hash SHA-256 (`sha256sum | cut -c1-12`).
3. Menjalankan mock HTTP server Python lokal (`127.0.0.1:8765`) yang memvalidasi header `Authorization: Bearer <token>`, lalu mengirim request menggunakan `curl -sS -v -H "Authorization: Bearer ${DUMMY_API_KEY}" ...` dan memastikan status `200 OK` (`{"authenticated": true, "service": "foodgo-api"}`).
4. Karena `curl -v` menuliskan header request ke stderr, GitHub Actions otomatis menyensor nilai token pada baris `> Authorization: Bearer ***` di log workflow.

### 2.2 Bagaimana GitHub Actions Mem-Mask Secret & Keterbatasannya

**Mekanisme Masking Otomatis:**
1. Sebelum *step* dieksekusi, GitHub Actions runner mengambil daftar nilai `secrets.*` yang direferensikan oleh job dan mendaftarkannya ke **log masking filter** internal runner (mekanisme yang sama dengan perintah workflow `::add-mask::<nilai>`).
2. Seluruh stream `stdout` dan `stderr` yang dihasilkan oleh perintah di dalam runner dipindai baris per baris secara *real-time* sebelum dikirim ke backend log GitHub.
3. Setiap kemunculan *exact substring* yang cocok persis dengan nilai secret langsung diganti menjadi `***` (asterisk).

**Keterbatasan Mekanisme Masking (Mengapa Secret Tetap Bisa Bocor):**
1. **Transformasi, Encoding, atau Pemecahan String:** Jika perintah di workflow mengubah bentuk secret — misalnya men-encode dengan Base64 (`printf '%s' "$DUMMY_API_KEY" | base64`), hex, URL-encoding, membalik urutan huruf (`rev`), atau menyisipkan spasi per karakter — string baru tersebut tidak lagi cocok dengan filter exact-match runner dan **lolos tercetak di log**. Seseorang tinggal men-decode Base64 tersebut untuk memperoleh nilai aslinya.
2. **Secret Multi-Baris (*Multi-Line*):** Untuk kunci privat (`.pem` / SSH key) yang terdiri atas banyak baris, perbedaan karakter baris baru (`\n` vs `\r\n`) atau penggabungan ke format satu baris JSON dapat membuat sebagian isi secret gagal ter-mask.
3. **Secret Terlalu Pendek atau Nilai Umum:** Secret yang terlalu pendek (1–2 karakter) berisiko tidak aman atau memicu banyak bagian log tak terkait ikut tersensor menjadi `***`.
4. **Eksfiltrasi di Luar Log:** Masking hanya menyensor tampilan teks di UI GitHub Actions log. Skrip atau dependensi pihak ketiga yang disusupi tetap dapat mengirimkan nilai `$DUMMY_API_KEY` lewat jaringan (HTTP request keluar) atau menuliskannya ke file yang diunggah sebagai *workflow artifact*.

### 2.3 Daftar Bukti Screenshot di Folder `bukti/`

Setelah push ke GitHub, membuat secret `DUMMY_API_KEY`, dan menjalankan workflow, simpan 3 screenshot asli berikut ke [`bukti/`](bukti/):
- `bukti/01_gitleaks_scan.png` — Screenshot terminal hasil eksekusi `gitleaks detect --source . --verbose --report-path tugas-14-keamanan-cloud/bukti/gitleaks-report.json`.
- `bukti/02_github_secrets_settings.png` — Screenshot halaman **Settings → Secrets and variables → Actions** yang menampilkan nama secret `DUMMY_API_KEY` (tanpa menampilkan nilainya).
- `bukti/03_github_actions_workflow_log.png` — Screenshot log run **GitHub Actions** pada job `demo-secret-usage` yang membuktikan panjang key, hash SHA-256 parsial, status HTTP `200`, dan header `> Authorization: Bearer ***` ter-mask otomatis.

---

## Bagian 3 - Analisis Shared Responsibility Model, `.gitignore`, & IAM Least Privilege

### 3.1 Pemetaan Tanggung Jawab (*Shared Responsibility Model*) pada Kebocoran Access Key

Dalam arsitektur cloud (AWS/GCP/Azure), insiden kebocoran *access key* akibat ter-commit ke repositori GitHub publik dipetakan menggunakan kerangka **Shared Responsibility Model**:

| Domain Keamanan | Tanggung Jawab Penyedia Cloud (*Security OF the Cloud*) | Tanggung Jawab Pengguna / Developer (*Security IN the Cloud*) | Kaitannya dengan Kasus Kebocoran Access Key |
|---|---|---|---|
| **Infrastruktur Fisik & Layanan IAM** | Menjaga keamanan data center, hardware, hypervisor, enkripsi internal database IAM, serta ketersediaan endpoint autentikasi API & KMS. | — | Bukan penyebab kebocoran; sistem IAM cloud berfungsi sesuai desain karena kunci yang dipakai memang valid. |
| **Manajemen Kredensial & Rahasia** | Menyediakan fitur pembuatan/rotasi key, STS temporary credentials, serta layanan deteksi/notifikasi (mis. AWS GuardDuty / GitHub Secret Scanning). | Menyimpan access key di *secret manager* / `.env` lokal, **tidak** men-commit ke repo publik, serta melakukan rotasi dan *revoke* segera bila bocor. | **Akar masalah ada di sisi pengguna:** developer men-commit access key ke repositori publik sehingga bot pemindai menemukannya dalam hitungan menit. |
| **Konfigurasi Izin (IAM Policy)** | Menyediakan bahasa kebijakan granular (IAM Policy/Role) dan batas akun. | Menerapkan prinsip *least privilege*, membatasi izin key, dan mengaktifkan MFA. | Jika pengguna memberi izin admin (`*:*`) pada key yang bocor, dampak kerusakan menjadi maksimal — ini tanggung jawab pengguna. |
| **Audit & Respons Insiden** | Menyediakan log aktivitas API (mis. CloudTrail). | Memantau anomali penggunaan key, mencabut (*disable/delete*) key yang bocor, dan mengaudit resource yang terlanjur dibuat penyerang. | Pemblokiran darurat dan pembersihan dampak di akun cloud menjadi tugas tim developer/operator. |

### 3.2 Peran `.gitignore` dan `.env.example`

Pada pengembangan aplikasi (seperti yang dipraktikkan di Tugas 13), konfigurasi sensitif (`DUMMY_API_KEY`, `DATABASE_URL`) disimpan secara lokal di file `.env` agar terpisah dari kode sumber. Apabila file `.env` ikut ter-commit ke repositori publik, seluruh rahasia di dalamnya langsung terbuka ke internet.

File [`.gitignore`](.gitignore) di folder ini mencantumkan pola:
```gitignore
.env
*.pem
*.key
venv/
__pycache__/
```
Dengan aturan tersebut, Git mengabaikan file `.env`, sertifikat `.pem`, dan private key `.key` sehingga tidak pernah ikut masuk ke *staging area* saat menjalankan `git add .`. Sebagai gantinya, yang aman di-commit ke repositori hanyalah template [`.env.example`](.env.example) yang berisi nama variabel dengan nilai dummy/placeholder (`isi-nilai-asli-di-sini`) agar anggota tim lain tahu variabel apa saja yang perlu diisi di mesin masing-masing.

> **Catatan penting:** `.gitignore` hanya mencegah file baru (*untracked*) ter-commit. Jika sebuah file `.env` sudah terlanjur di-commit pada masa lalu, `.gitignore` tidak otomatis menghapusnya dari riwayat Git — harus dijalankan `git rm --cached .env`, pembersihan riwayat bila perlu, serta **rotasi kredensial** di penyedia layanan.

### 3.3 Konsep *Least Privilege* dalam IAM

**Principle of Least Privilege** berarti setiap identitas IAM (user, role, service account, maupun *access key* terprogram) hanya diberi **hak akses minimum yang mutlak diperlukan** untuk menyelesaikan tugasnya, pada resource yang spesifik, dan dalam jangka waktu sesingkat mungkin.

**Mengapa pembatasan izin access key jauh lebih aman dibanding akses penuh (admin/root):**
1. **Membatasi *Blast Radius* Saat Terjadi Kebocoran:** Jika sebuah *access key* untuk skrip pelaporan FoodGo hanya diberi izin *read-only* pada satu bucket S3 tertentu (`s3:GetObject` pada `arn:aws:s3:::foodgo-reports/*`) tanpa izin `s3:DeleteObject`, `ec2:*`, atau `iam:*`, maka apabila key tersebut bocor ke GitHub, penyerang **tidak dapat** menghapus data produksi, meluncurkan puluhan server EC2 mahal untuk *cryptomining*, maupun membuat akun IAM backdoor baru.
2. **Mencegah Eskalasi Hak Akses (*Privilege Escalation*):** Tanpa izin `iam:CreateAccessKey` atau `iam:AttachUserPolicy`, penyerang tidak dapat memperluas aksesnya ke layanan lain di akun cloud perusahaan.
3. **Mempermudah Audit & Kepatuhan:** Pembatasan per layanan dan per resource membuat setiap aktivitas API di log audit (CloudTrail) lebih mudah ditelusuri sumber dan tujuannya.

