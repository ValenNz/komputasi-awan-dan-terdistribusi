# Jurnal Proses — Tugas 11: Implementasi IaaS

**Kelompok:** Kelompok Sistem Terdistribusi & Komputasi Awan
**Anggota:**
- Nuevalen Refitra Alswando (`103072430008`)
- Galang Herjuo Mulya (`103072430006`)
- Haniel Juanta Sembiring (`103072400145`)
- Rohmatul Choirul Anam (`103072400024`)

---

## Pemilihan Skenario Otomasi & Alasan

Kelompok memilih **skenario terpadu otomasi server internal FoodGo** dengan **Backup Otomatis Terjadwal (`cron` + `rsync` + `tar.gz`)** sebagai skenario utama, dilengkapi dua skenario pendukung yang terintegrasi dalam satu siklus provisioning: **Log Rotation & Cleanup** (menghapus log lebih dari 7 hari) dan **Health Check HTTP** (memantau layanan internal pada port `8000`).

**Alasan pemilihan:**
1. Skenario backup otomatis dengan `rsync` dan `cron` merepresentasikan kebutuhan paling umum pada server Linux IaaS perusahaan yang harus menjaga keamanan data transaksi harian dengan biaya minimal.
2. Menggabungkan *log cleanup* dan *health check* memungkinkan seluruh anggota kelompok menguji variasi otomasi yang berbeda sekaligus membuktikan kondisi normal maupun kondisi kegagalan nyata (layanan HTTP port `8000` dimatikan dan terdeteksi otomatis oleh *health check*).
3. Interval `cron` diset per 1 menit (`* * * * *`) agar efek terjadwal dapat diamati langsung dalam beberapa menit pengujian container, sementara pada server produksi jadwalnya cukup diubah menjadi harian (misalnya `0 2 * * *`).

---

## Kendala Saat Build / Run & Solusi

| Kendala | Penyebab | Solusi yang Dilakukan |
|---|---|---|
| **Risiko line ending CRLF (`\r\n`) dari Windows** | Skrip `provision.sh` disunting di Windows sehingga berpotensi memicu error `#!/bin/bash^M: bad interpreter` di container Ubuntu. | Menambahkan langkah normalisasi `sed -i 's/\r$//' provision.sh` pada `Dockerfile` sebelum `chmod +x provision.sh` dan memastikan file disimpan dalam format LF. |
| **Prompt interaktif paket `tzdata` & zona waktu log UTC** | Instalasi `tzdata` pada `ubuntu:22.04` secara default meminta input wilayah geografis saat `apt-get install`, dan log default memakai waktu UTC. | Menetapkan `ENV DEBIAN_FRONTEND=noninteractive` dan `ENV TZ=Asia/Jakarta` pada `Dockerfile` serta menyambungkan `/etc/localtime` ke `Asia/Jakarta` agar timestamp log sesuai WIB. |
| **Aturan ketat daemon `cron` di `/etc/cron.d/`** | File cron di `/etc/cron.d/` wajib memiliki permission `0644`, menyertakan kolom user (`root`), memiliki variabel `PATH` memadai, dan tidak boleh memiliki ekstensi bertitik (`.sh`/`.cron`). | Memberi nama file `/etc/cron.d/foodgo-automation` (tanpa titik), menetapkan `PATH` eksplisit di bagian atas file cron, dan menjalankan `chmod 0644`. |
| **Duplikasi output log saat startup vs streaming `tail -f`** | Jika worker script menulis ke `provision.log` dan `tail -f` membaca ulang dari awal, baris startup dapat tercetak ganda. | Memisahkan log startup ke `tee -a "$LOG_FILE"` lalu menutup proses PID 1 dengan `exec tail -n 0 -f "$LOG_FILE"` agar hanya baris baru dari `cron` yang dialirkan ke stdout. |

---

## Penjelasan Fungsi Tiap Bagian `provision.sh`

| Baris | Potongan / Bagian Kode | Fungsi |
|---|---|---|
| `1–9` | `#!/bin/bash` dan `set -euo pipefail` | Menentukan interpreter Bash dan mengaktifkan mode ketat (`-e`: berhenti jika ada perintah gagal, `-u`: error jika variabel belum didefinisikan, `-o pipefail`: deteksi error di dalam pipeline). |
| `11–16` | Variabel konfigurasi (`LOG_FILE`, `SOURCE_DIR`, `BACKUP_DIR`, `APP_LOG_DIR`, `SERVICE_PORT`, `RETENTION_DAYS`) | Memusatkan path direktori sumber (`/opt/foodgo/data`), tujuan backup (`/opt/foodgo/backup`), log aplikasi (`/var/log/foodgo`), port layanan (`8000`), dan batas retensi log (`7` hari). |
| `18–20` | Fungsi `log()` | Menambahkan stempel waktu `YYYY-MM-DD HH:MM:SS` pada setiap pesan lalu menampilkannya ke stdout sekaligus menyimpannya ke `/opt/provision/provision.log` lewat `tee -a`. |
| `22–27` | `mkdir -p ...`, `touch "$LOG_FILE"`, dan log identitas VM | Menjamin seluruh direktori kerja tersedia sebelum digunakan serta mencatat hostname container dan kernel host (`uname -r`) saat booting. |
| `30–50` | Inisialisasi data sampel & log simulasi (`orders_sample.csv`, `menu_catalog.json`, `app-current.log`, `app-old-10d.log`, `access-old-8d.log`) | Membuat data transaksi awal FoodGo dan menyimulasikan dua file log lama berumur 8 dan 10 hari menggunakan `touch -d` agar skenario backup dan cleanup langsung memiliki objek uji nyata. |
| `53–58` | `nohup python3 -m http.server "$SERVICE_PORT" ... &` | Menyalakan layanan HTTP internal simulasi FoodGo di latar belakang pada port `8000` (dicek dulu dengan `pgrep` agar idempoten) untuk diuji oleh *health check*. |
| `61–74` | Pembuatan `/opt/provision/backup_job.sh` | Menuliskan skrip worker backup yang menjalankan `rsync -a --delete` ke folder `latest/`, mengompres seluruh isi data sumber menjadi arsip `.tar.gz` bertimestamp di `archives/`, lalu mencatat ukuran file dalam byte. |
| `76–91` | Pembuatan `/opt/provision/cleanup_job.sh` | Menuliskan skrip worker pembersihan log yang mencari file `*.log` berumur lebih dari `RETENTION_DAYS` (`-mtime +7`) dan menghapusnya via `xargs rm -f`, atau mencatat jika tidak ada log kadaluarsa. |
| `93–104` | Pembuatan `/opt/provision/healthcheck_job.sh` | Menuliskan skrip worker pengecekan layanan yang memanggil `curl -sf --max-time 3 http://localhost:8000/` dan mencatat status `OK` atau `PERINGATAN` jika gagal merespons. |
| `106–107` | `chmod +x /opt/provision/backup_job.sh ...` | Memberikan hak akses eksekusi pada ketiga skrip worker yang baru dibuat lewat heredoc `cat << 'EOF'`. |
| `110–112` | Eksekusi awal ketiga worker script | Menjalankan backup, cleanup, dan health check pertama kali tepat saat container menyala (*user-data provisioning*). |
| `117–125` | Penulisan `/etc/cron.d/foodgo-automation` dan `chmod 0644` | Mendaftarkan jadwal eksekusi otomatis tiap 1 menit (`* * * * *`) untuk ketiga skrip worker dengan `SHELL` dan `PATH` lengkap, serta permission `0644` agar diterima oleh `cron`. |
| `127–129` | `service cron start` | Mengaktifkan daemon `cron` di latar belakang agar jadwal `/etc/cron.d/foodgo-automation` berjalan otomatis setiap menit. |
| `132` | `exec tail -n 0 -f "$LOG_FILE"` | Menggantikan proses shell dengan `tail -f` sebagai proses foreground PID 1 sehingga container tetap hidup dan terus mengalirkan log baru dari `cron` ke output container. |

---

## Hasil Eksperimen Penghapusan Baris pada `provision.sh`

Untuk membuktikan fungsi nyata setiap bagian skrip, kami melakukan **3 uji coba langsung** dengan memasang salinan `provision.sh` yang salah satu barisnya dihapus ke container dari image `foodgo-custom-vm` (log lengkap di [`bukti/04_eksperimen_hapus_baris.txt`](bukti/04_eksperimen_hapus_baris.txt)):

1. **Eksperimen 1 — Menghapus baris 132 (`exec tail -n 0 -f "$LOG_FILE"`):**
   - **Hasil yang diamati:** Seluruh tahap awal tetap berjalan (`[BACKUP]`, `[CLEANUP]`, `[HEALTHCHECK]`, dan `* Starting periodic command scheduler cron ...done.`), namun sesaat setelah baris terakhir selesai, `docker ps -a` mencatat status **`Exited (0) Less than a second ago`**.
   - **Analisis:** Karena di Docker tidak ada proses PID 1 yang memblokir di foreground setelah `provision.sh` selesai, container langsung berhenti dan seluruh proses background (`cron` dan `http.server`) ikut mati sebelum jadwal menit pertama sempat berjalan.

2. **Eksperimen 2 — Menghapus baris 127 (`service cron start`):**
   - **Hasil yang diamati:** Container tetap hidup (`tail -n 0 -f` berjalan sebagai PID 1) dan eksekusi awal 1 kali tetap berhasil. Namun saat dicek menggunakan `docker exec exp2-test ps aux`, tidak ada proses `/usr/sbin/cron`, dan perintah `docker exec exp2-test service cron status` menghasilkan **`* cron is not running`** (exit code 1).
   - **Analisis:** File `/etc/cron.d/foodgo-automation` memang terbuat, tetapi tanpa daemon `cron` yang dinyalakan, seluruh pekerjaan terjadwal tiap menit tidak pernah dijalankan.

3. **Eksperimen 3 — Menghapus baris 106 (`chmod +x /opt/provision/backup_job.sh /opt/provision/cleanup_job.sh /opt/provision/healthcheck_job.sh`):**
   - **Hasil yang diamati:** Saat skrip mencapai baris 110 (`/opt/provision/backup_job.sh`), eksekusi langsung gagal dengan pesan error **`./provision.sh: line 110: /opt/provision/backup_job.sh: Permission denied`** dan container berhenti dengan status **`Exited (126) Less than a second ago`**.
   - **Analisis:** File baru yang dibuat melalui `cat << 'EOF'` memiliki permission default `644` (tidak *executable*). Karena mode ketat `set -euo pipefail` aktif di baris 9, kegagalan eksekusi langsung menghentikan proses provisioning seluruh container.

---

## Bukti Otomasi Berjalan

Ringkasan hasil pengujian aktual pada container `foodgo-vm-test` (detail lengkap ada di folder [`bukti/`](bukti/)):

- **Startup & Siklus Cron Normal ([`bukti/02_container_logs_normal_dan_failure.txt`](bukti/02_container_logs_normal_dan_failure.txt)):**
  - Startup `22:28:50` langsung membuat arsip `foodgo-backup-20261205-222850.tar.gz` (`364 bytes`), menghapus `2` log kadaluarsa (`app-old-10d.log` dan `access-old-8d.log`), dan mencatat `[HEALTHCHECK] OK`.
  - Cron otomatis berjalan berturut-turut pada `22:29:01`, `22:30:01`, dan `22:31:01`–`22:31:02`, masing-masing menghasilkan arsip baru di `/opt/foodgo/backup/archives/`.
- **Uji Injeksi Perubahan Data, Log Lama Baru, dan Layanan Mati ([`bukti/03_verifikasi_file_backup_dan_log.txt`](bukti/03_verifikasi_file_backup_dan_log.txt)):**
  - Setelah menambahkan `/opt/foodgo/data/orders_new.csv`, membuat `/var/log/foodgo/expired-test.log` bertanggal `Nov 24 2025`, dan menghentikan layanan port `8000` (`kill 31`), siklus cron `22:32:01` mencatat:
    - `[HEALTHCHECK] PERINGATAN: Service FoodGo (http://localhost:8000/) TIDAK MERESPONS!` (muncul kembali pada `22:33:01`).
    - `[CLEANUP] Menghapus 1 file log lebih dari 7 hari dari /var/log/foodgo` (`expired-test.log` hilang, `app-current.log` tetap ada).
    - `[BACKUP]` menghasilkan `foodgo-backup-20261205-223201.tar.gz` dengan ukuran meningkat dari **`364 bytes` menjadi `421 bytes`**, serta `orders_new.csv` tersinkron ke `/opt/foodgo/backup/latest/`.

---

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 05 Des 2026 | Tidak memakai AI / Brainstorming struktur | — | Kelompok merancang sendiri struktur `Dockerfile`, skrip `provision.sh`, eksperimen penghapusan baris, serta analisis IaaS berdasarkan dokumentasi Ubuntu/Docker dan pengujian langsung di terminal. | Seluruh kode, hasil eksperimen Docker, file bukti, analisis di `README.md`, dan pencatatan di `JURNAL.md` disusun serta diverifikasi langsung oleh anggota kelompok. |
