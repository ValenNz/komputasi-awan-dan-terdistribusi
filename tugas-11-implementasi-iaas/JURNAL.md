# Jurnal Proses - Tugas 11: Implementasi IaaS

**Kelompok:** Kelompok Sistem Terdistribusi & Komputasi Awan
**Anggota:**
- Nuevalen Refitra Alswando (`103072430008`)
- Galang Herjuo Mulya (`103072430006`)
- Haniel Juanta Sembiring (`103072400145`)
- Rohmatul Choirul Anam (`103072400024`)

---

## Pemilihan Skenario Otomasi & Alasan

Kami memilih **skenario terpadu otomasi server internal FoodGo** dengan **Backup Otomatis Terjadwal (`cron` + `rsync` + `tar.gz`)** sebagai skenario utama (Galang), ditambah dua skenario pendukung yang terhubung dalam satu proses provisioning (Haniel): **Log Rotation & Cleanup** (hapus log lebih dari 7 hari) dan **Health Check HTTP** (cek layanan internal di port `8000`).

**Alasan pemilihan:**
1. Backup otomatis memakai `rsync` dan `cron` adalah kebutuhan yang paling sering dipakai di server Linux IaaS perusahaan untuk mengamankan data transaksi harian dengan biaya rendah.
2. Menggabungkan *log cleanup* dan *health check* mempermudah pembagian tugas pengujian antar anggota sekaligus membuktikan kondisi normal dan kondisi gagal (saat layanan HTTP port `8000` dihentikan, *health check* langsung mencatat peringatan).
3. Jadwal `cron` diset per 1 menit (`* * * * *`) supaya hasil otomatisasinya bisa langsung diamati dalam beberapa menit pengujian container; di lingkungan produksi jadwal ini tinggal diganti menjadi harian (misalnya `0 2 * * *`).

---

## Kendala Saat Build / Run & Solusi

| Kendala | Penyebab | Solusi yang Dilakukan |
|---|---|---|
| **Line ending CRLF (`\r\n`) dari Windows** (Nuevalen) | File `provision.sh` sempat diedit di Windows sehingga berisiko muncul error `#!/bin/bash^M: bad interpreter` di Ubuntu. | Menambahkan `sed -i 's/\r$//' provision.sh` di `Dockerfile` sebelum `chmod +x provision.sh` dan menyimpan file dengan format LF. |
| **Prompt interaktif `tzdata` & jam log masih UTC** (Nuevalen) | Saat `apt-get install tzdata` di `ubuntu:22.04`, installer meminta input zona waktu dan jam bawaannya UTC. | Menambahkan `ENV DEBIAN_FRONTEND=noninteractive` dan `ENV TZ=Asia/Jakarta` di `Dockerfile`, lalu symlink `/etc/localtime` ke `Asia/Jakarta` supaya timestamp log sesuai WIB. |
| **Aturan file cron di `/etc/cron.d/`** (Galang & Haniel) | File di `/etc/cron.d/` tidak jalan jika tidak diberi permission `0644`, tidak ada kolom user (`root`), `PATH` kosong, atau nama filenya pakai ekstensi bertitik. | Menamai file `/etc/cron.d/foodgo-automation` (tanpa titik), menulis `SHELL` dan `PATH` eksplisit di baris atas, lalu menjalankan `chmod 0644`. |
| **Baris startup tercetak ganda oleh `tail -f`** (Rohmatul Choirul Anam) | Jika `tail -f` membaca dari awal file log setelah startup selesai, log startup muncul dua kali di stdout container. | Memakai `tee -a "$LOG_FILE"` pada saat startup lalu menjalankan `exec tail -n 0 -f "$LOG_FILE"` di baris terakhir agar hanya baris baru dari `cron` yang dialirkan. |

---

## Penjelasan Fungsi Tiap Bagian `provision.sh`

| Baris | Potongan / Bagian Kode | Fungsi |
|---|---|---|
| `1-9` | `#!/bin/bash` dan `set -euo pipefail` | Menentukan interpreter Bash dan mengaktifkan mode ketat (`-e`: berhenti jika ada perintah gagal, `-u`: error jika variabel belum diisi, `-o pipefail`: mendeteksi error di dalam pipeline). |
| `11-16` | Variabel konfigurasi (`LOG_FILE`, `SOURCE_DIR`, `BACKUP_DIR`, `APP_LOG_DIR`, `SERVICE_PORT`, `RETENTION_DAYS`) | Menyimpan lokasi folder sumber (`/opt/foodgo/data`), folder backup (`/opt/foodgo/backup`), log aplikasi (`/var/log/foodgo`), port service (`8000`), dan batas umur log (`7` hari). |
| `18-20` | Fungsi `log()` | Menambahkan timestamp `YYYY-MM-DD HH:MM:SS` lalu mencetak pesan ke terminal sekaligus menyimpannya ke `/opt/provision/provision.log` lewat `tee -a`. |
| `22-27` | `mkdir -p ...`, `touch "$LOG_FILE"`, dan log identitas VM | Memastikan semua folder kerja sudah terbuat sebelum dipakai, serta mencatat hostname container dan versi kernel (`uname -r`) saat startup. |
| `30-50` | Inisialisasi data sampel & log simulasi (`orders_sample.csv`, `menu_catalog.json`, `app-current.log`, `app-old-10d.log`, `access-old-8d.log`) | Membuat data transaksi awal FoodGo dan 2 file log lama berumur 8 dan 10 hari memakai `touch -d` agar backup dan cleanup langsung memiliki data uji. |
| `53-58` | `nohup python3 -m http.server "$SERVICE_PORT" ... &` | Menjalankan layanan HTTP sederhana FoodGo di background pada port `8000` (dicek dulu dengan `pgrep` agar tidak dobel) sebagai target pengecekan *health check*. |
| `61-74` | Pembuatan `/opt/provision/backup_job.sh` | Membuat skrip worker backup yang menjalankan `rsync -a --delete` ke `latest/`, mengompres isi folder data menjadi file `.tar.gz` bertimestamp di `archives/`, dan mencatat ukurannya dalam byte. |
| `76-91` | Pembuatan `/opt/provision/cleanup_job.sh` | Membuat skrip worker pembersih log yang mencari file `*.log` berumur lebih dari `RETENTION_DAYS` (`-mtime +7`) dan menghapusnya dengan `xargs rm -f`, atau mencatat jika belum ada log lama. |
| `93-104` | Pembuatan `/opt/provision/healthcheck_job.sh` | Membuat skrip worker *health check* yang memanggil `curl -sf --max-time 3 http://localhost:8000/` lalu mencatat status `OK` atau `PERINGATAN` jika tidak merespons. |
| `106-107` | `chmod +x /opt/provision/backup_job.sh ...` | Memberi izin eksekusi ke ketiga skrip worker yang baru ditulis memakai heredoc `cat << 'EOF'`. |
| `110-112` | Eksekusi awal ketiga worker script | Menjalankan backup, cleanup, dan health check pertama kali tepat saat container baru menyala (*user-data provisioning*). |
| `117-125` | Penulisan `/etc/cron.d/foodgo-automation` dan `chmod 0644` | Mendaftarkan jadwal eksekusi tiap 1 menit (`* * * * *`) untuk ketiga skrip worker lengkap dengan `SHELL`, `PATH`, dan permission `0644` agar dibaca `cron`. |
| `127-129` | `service cron start` | Menyalakan daemon `cron` di background agar jadwal pada `/etc/cron.d/foodgo-automation` dieksekusi tiap menit. |
| `132` | `exec tail -n 0 -f "$LOG_FILE"` | Mengganti proses shell menjadi `tail -f` sebagai proses foreground PID 1 supaya container tetap hidup dan log baru dari `cron` terus tampil di stdout container. |

---

## Hasil Eksperimen Penghapusan Baris pada `provision.sh`

Untuk membuktikan peran tiap bagian skrip secara langsung, kami melakukan **3 percobaan** dengan me-mount salinan `provision.sh` yang salah satu barisnya dihapus ke container `foodgo-custom-vm` (log lengkap ada di [`bukti/04_eksperimen_hapus_baris.txt`](bukti/04_eksperimen_hapus_baris.txt)):

1. **Eksperimen 1 - Menghapus baris 132 (`exec tail -n 0 -f "$LOG_FILE"`):**
   - **Hasil yang diamati:** Tahap startup tetap berjalan sampai akhir (`[BACKUP]`, `[CLEANUP]`, `[HEALTHCHECK]`, dan `* Starting periodic command scheduler cron ...done.`), namun tepat setelah baris terakhir selesai, `docker ps -a` menunjukkan status **`Exited (0) Less than a second ago`**.
   - **Penjelasan:** Di Docker, begitu proses PID 1 (`provision.sh`) selesai tanpa ada proses foreground yang menahan, container langsung berhenti dan seluruh proses background (`cron` serta `http.server`) ikut mati sebelum cron menit pertama sempat jalan.

2. **Eksperimen 2 - Menghapus baris 127 (`service cron start`):**
   - **Hasil yang diamati:** Container tetap berjalan karena `tail -n 0 -f` aktif sebagai PID 1 dan eksekusi awal 1 kali tetap berhasil. Namun saat dicek memakai `docker exec exp2-test ps aux`, proses `/usr/sbin/cron` tidak ada, dan `docker exec exp2-test service cron status` mengeluarkan **`* cron is not running`** (exit code 1).
   - **Penjelasan:** File jadwal `/etc/cron.d/foodgo-automation` tetap terbuat, tetapi tanpa menyalakan daemon `cron`, seluruh skrip terjadwal per menit tidak akan pernah dieksekusi.

3. **Eksperimen 3 - Menghapus baris 106 (`chmod +x /opt/provision/backup_job.sh /opt/provision/cleanup_job.sh /opt/provision/healthcheck_job.sh`):**
   - **Hasil yang diamati:** Begitu skrip sampai di baris 110 (`/opt/provision/backup_job.sh`), proses langsung gagal dengan error **`./provision.sh: line 110: /opt/provision/backup_job.sh: Permission denied`** dan container keluar dengan status **`Exited (126) Less than a second ago`**.
   - **Penjelasan:** File yang dibuat via `cat << 'EOF'` memiliki permission bawaan `644` (bukan *executable*). Karena `set -euo pipefail` aktif di baris 9, kegagalan tersebut langsung membatalkan sisa proses provisioning.

---

## Bukti Otomasi Berjalan

Ringkasan pengujian nyata pada container `foodgo-vm-test` (file bukti lengkap ada di folder [`bukti/`](bukti/)):

- **Startup & Siklus Cron Normal ([`bukti/02_container_logs_normal_dan_failure.txt`](bukti/02_container_logs_normal_dan_failure.txt)):**
  - Startup `22:28:50` langsung membuat arsip `foodgo-backup-20261205-222850.tar.gz` (`364 bytes`), menghapus `2` log lama (`app-old-10d.log` dan `access-old-8d.log`), dan mencatat `[HEALTHCHECK] OK`.
  - Cron berjalan otomatis berturut-turut pada `22:29:01`, `22:30:01`, dan `22:31:01` s.d. `22:31:02`, menghasilkan arsip baru di `/opt/foodgo/backup/archives/`.
- **Uji Injeksi Perubahan Data, Log Lama Baru, dan Layanan Mati ([`bukti/03_verifikasi_file_backup_dan_log.txt`](bukti/03_verifikasi_file_backup_dan_log.txt)):**
  - Setelah menambah `/opt/foodgo/data/orders_new.csv`, membuat `/var/log/foodgo/expired-test.log` berumur lebih dari 7 hari (`touch -d`), dan mematikan layanan port `8000` (`kill 31`), siklus cron `22:32:01` mencatat:
    - `[HEALTHCHECK] PERINGATAN: Service FoodGo (http://localhost:8000/) TIDAK MERESPONS!` (berulang lagi pada `22:33:01`).
    - `[CLEANUP] Menghapus 1 file log lebih dari 7 hari dari /var/log/foodgo` (`expired-test.log` terhapus, `app-current.log` tetap aman).
    - `[BACKUP]` membuat `foodgo-backup-20261205-223201.tar.gz` dengan ukuran naik dari **`364 bytes` menjadi `421 bytes`**, dan `orders_new.csv` tersinkron ke `/opt/foodgo/backup/latest/`.

---

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 04 Des 2026 | ChatGPT | "Apa saja skenario otomasi internal Linux yang umum dipakai pada server IaaS perusahaan, dan hal apa yang perlu diperhatikan saat memakai `/etc/cron.d/` di Ubuntu?" | AI memberikan opsi skenario umum seperti backup terjadwal (`rsync` + `tar`), pembersihan log lama (`find -mtime`), dan pengecekan layanan (`curl`), serta mengingatkan aturan permission `0644`, kolom user, dan variabel `PATH` pada file di `/etc/cron.d/`. | Saran opsi tersebut kami pilih dan rancang sendiri menjadi skenario terpadu FoodGo di `Dockerfile` dan `provision.sh`, lalu kami uji langsung dengan Docker di laptop termasuk uji hapus baris di `JURNAL.md`. |
| 05 Des 2026 | ChatGPT | "Bantu susun outline poin-poin perbandingan antara Docker container dan VM IaaS sungguhan serta komponen biaya utama jika deploy server kecil di AWS EC2" | AI menyarankan kerangka perbandingan berdasarkan lapisan isolasi, kernel, overhead, waktu boot, kasus di mana container tidak cukup, serta komponen biaya EC2 (compute per jam, EBS storage, dan snapshot/egress). | Outline tersebut kami pakai untuk menyusun subbab Bagian 2, 3, dan 4 di `README.md`, lalu isinya kami tulis sendiri dengan mengaitkan temuan kernel host aktual (`WSL2`) dari log container dan hitungan tarif EC2 `t2.micro`/`t3.micro`. |
| ... | NO AI | ... | ... | ... |
