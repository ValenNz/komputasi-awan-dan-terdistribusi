# Jurnal Proses — Tugas 14: Keamanan Cloud

**Kelompok:** Kelompok Sistem Terdistribusi & Komputasi Awan
**Anggota:**
- Nuevalen Refitra Alswando (`103072430008`)
- Galang Herjuo Mulya (`103072430006`)
- Haniel Juanta Sembiring (`103072400145`)
- Rohmatul Choirul Anam (`103072400024`)

---

## Hasil Scan Gitleaks

- **Tool & Versi:** `Gitleaks v8.30.1` (diinstal secara lokal via `winget install Gitleaks.Gitleaks`).
- **Perintah yang dijalankan:**
  ```bash
  gitleaks detect --source . --verbose --report-path tugas-14-keamanan-cloud/bukti/gitleaks-report.json
  ```
- **Ringkasan Eksekusi:**
  - Memindai **88 commit** (`~763.40 KB`) dalam `727 ms`.
  - Total temuan: **2 leaks found** (tersimpan di [`bukti/gitleaks-report.json`](bukti/gitleaks-report.json)).
- **Temuan & Tindak Lanjut:**
  1. **`tugas-13-saas-twelve-factor/app/bad_app.py` (baris 16, commit `5bdf092f9d6d7fc84410907a34d7786e34d24132`):**
     Terdeteksi rule `stripe-access-token` pada baris `PAYMENT_API_KEY = "sk_live_4f9a...2b3c"`. Setelah diverifikasi, ini adalah **dummy secret latihan** yang memang sengaja disiapkan pada skeleton `bad_app.py` Tugas 13 sebagai contoh kode yang melanggar prinsip Twelve-Factor Config.
  2. **`tugas-13-saas-twelve-factor/AUDIT-TEMPLATE.md` (baris 83, commit `a7330ddb74fdf3132e42b6d853ecb39eb2c1af37`):**
     Terdeteksi rule `stripe-access-token` karena dokumen template audit mengutip string `PAYMENT_API_KEY` dari `bad_app.py`.
  - **Tindak lanjut:** Kedua temuan diklasifikasikan sebagai *intentional dummy credential / non-production reference* (bukan kunci aktif), didokumentasikan dengan nilai tersamar di `README.md` tanpa menyebarkan nilai penuh pada laporan naratif.

---

## Kendala Setup GitHub Secrets / Actions & Solusi

| Tahap | Kendala | Penyebab | Solusi |
|---|---|---|---|
| **Instalasi Gitleaks di Windows** | `gitleaks` belum terpasang di laptop dan belum dikenali di `PATH` sesi PowerShell lama. | Baru diinstal via `winget install --id Gitleaks.Gitleaks`. | Menjalankan `gitleaks` dari path WinGet / membuka terminal baru setelah instalasi agar `PATH` ter-refresh. |
| **Exit code `1` saat `gitleaks detect`** | Perintah `gitleaks detect` mengembalikan exit code `1`. | Perilaku standar Gitleaks ketika menemukan minimal 1 temuan di riwayat commit (`leaks found: 2`), bukan kegagalan program; file `gitleaks-report.json` tetap berhasil dibuat. | Memeriksa isi `bukti/gitleaks-report.json` dan memverifikasi bahwa kedua temuan memang dummy secret latihan Tugas 13. |
| **Pengujian Secret di Workflow Tanpa `echo $DUMMY_API_KEY`** | Harus membuktikan secret benar-benar dipakai sebagai environment variable dan otomatis di-mask oleh GitHub Actions tanpa melanggar aturan "jangan `echo $DUMMY_API_KEY`". | Mencetak secret mentah dengan `echo` bukan praktik aman, sedangkan membuktikan masking membutuhkan kemunculan terkelola atau metadata. | Menjalankan mock API server Python lokal di runner dan memanggilnya lewat `curl -v -H "Authorization: Bearer ${DUMMY_API_KEY}"`, serta mencatat panjang karakter & 12 hex awal SHA-256. Header pada output verbose `curl` otomatis dimask oleh GitHub menjadi `Bearer ***`. |
| **Validasi Sebelum Secret Dibuat di Repo** | Jika workflow terpicu sebelum `DUMMY_API_KEY` dibuat di *Settings → Secrets and variables → Actions*, variabel akan bernilai kosong. | GitHub Actions mengisi string kosong `""` untuk secret yang belum didefinisikan. | Menambahkan pengecekan eksplisit `if [ -z "${DUMMY_API_KEY:-}" ]` agar job memberi pesan error yang jelas dan meminta pengguna mengisi secret terlebih dahulu lalu memicu ulang `workflow_dispatch`. |

---

## Checklist Bukti Screenshot (di `bukti/`)

- [x] `bukti/gitleaks-report.json` — Laporan scan Gitleaks lengkap (`88 commits`, `2 leaks`).
- [ ] `bukti/01_gitleaks_scan.png` — Screenshot terminal menjalankan `gitleaks detect`.
- [ ] `bukti/02_github_secrets_settings.png` — Screenshot halaman *Settings → Secrets and variables → Actions* (hanya nama `DUMMY_API_KEY`, tanpa nilai).
- [ ] `bukti/03_github_actions_workflow_log.png` — Screenshot log run *GitHub Actions* (`demo-secret-usage`) yang memperlihatkan status `200 OK` dan masking `***`.

---

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 29 Des 2026 | Tidak memakai AI / Brainstorming struktur | — | Kelompok melakukan instalasi dan pemindaian Gitleaks secara lokal, menyusun workflow GitHub Actions dengan mock API lokal untuk menguji `DUMMY_API_KEY`, serta menganalisis *Shared Responsibility Model*, `.gitignore`, dan *IAM Least Privilege*. | Seluruh hasil scan `gitleaks-report.json`, konfigurasi `.github/workflows/tugas-14-ci-example.yml`, serta analisis pada `README.md` dan `JURNAL.md` disusun dan diverifikasi langsung oleh kelompok. |
