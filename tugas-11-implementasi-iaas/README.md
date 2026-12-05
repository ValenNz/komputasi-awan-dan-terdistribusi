# Tugas 11 (Pekan 11) — Implementasi IaaS

**Materi terkait:** Infrastructure as a Service (IaaS).

## Studi Kasus

Sebuah perusahaan butuh **server Linux kustom** untuk menjalankan script otomasi internal (mis. backup rutin, pembersihan log, health check) dengan **biaya minimal**.

## Kenapa Docker, Bukan AWS/Azure Free Tier?

Materi IaaS biasanya diajarkan dengan provisioning VM sungguhan di AWS EC2/Azure Free Tier. Di kelas ini, kita **sengaja mengganti dengan Docker container** sebagai simulasi VM, supaya:
- Tidak ada risiko tidak sengaja kena biaya (VM cloud tetap bisa menagih walau "free tier" jika lupa dimatikan, kena data transfer, dsb).
- Tidak perlu kartu kredit/verifikasi identitas untuk daftar akun cloud.
- Semua bisa dikerjakan offline di laptop, kapan saja, tanpa kuota internet besar.

**Konsekuensi yang harus kalian sadari dan analisis** (bagian penting dari penilaian tugas ini): container Docker **bukan virtualisasi penuh** seperti VM sungguhan — container berbagi kernel dengan host, sedangkan VM (baik on-premise via VirtualBox maupun di cloud) punya kernel sendiri yang terisolasi penuh lewat hypervisor. Ini akan kalian bahas di bagian analisis.

## Tugas Kelompok

1. Buat `Dockerfile` yang mensimulasikan "VM Linux kustom" — mulai dari base image OS penuh (bukan `-slim`/`-alpine`), lalu install tools yang dibutuhkan skrip otomasi kalian (mis. `cron`, `rsync`, `curl`).
2. Tulis `provision.sh` — script Bash otomasi **perusahaan** yang benar-benar berguna, pilih salah satu skenario (atau buat versi kalian sendiri, jelaskan di README):
   - **Backup otomatis**: mem-backup sebuah folder ke folder lain terjadwal (pakai `cron`).
   - **Log rotation & cleanup**: menghapus/mengompres log lebih dari N hari.
   - **Health check**: mengecek periodik apakah sebuah service (mis. port tertentu) masih hidup, dan mencatat ke file log jika mati.
3. `Dockerfile` harus meng-copy `provision.sh` ke dalam image dan menjalankannya sebagai bagian dari startup container (simulasi: begitu "VM" menyala, otomasi langsung aktif — seperti *user data script* di EC2).
4. Buktikan otomasi benar-benar berjalan di dalam container (mis. tunjukkan file backup baru muncul, atau log rotation terjadi, atau health check mendeteksi service mati) — screenshot/log di `bukti/`.

## Cara Menjalankan

```bash
docker build -t foodgo-custom-vm .
docker run --rm -it foodgo-custom-vm
```

## Analisis yang Wajib Ditulis di `README.md`

1. Jelaskan mengapa skenario ini termasuk **IaaS** (bukan PaaS/SaaS) — kaitkan dengan siapa yang bertanggung jawab mengelola apa (OS, runtime, aplikasi) di model IaaS.
2. Jelaskan **perbedaan Docker container vs VM sungguhan** (isolasi kernel, overhead, use case mana yang lebih cocok untuk container vs VM) — dan kapan simulasi Docker ini **tidak cukup** merepresentasikan IaaS asli (mis. jika perusahaan butuh kernel Linux custom atau OS berbeda dari host).
3. Estimasi kasar: jika ini benar-benar di-deploy ke VM cloud (mis. AWS EC2 t2.micro Free Tier), instance seperti apa yang dibutuhkan dan berapa biayanya jika keluar dari batas free tier?

## Struktur Submission

```
tugas-11-implementasi-iaas/
├── README.md      # Analisis IaaS + perbedaan Docker vs VM
├── JURNAL.md
├── Dockerfile
├── provision.sh
└── bukti/          # Bukti otomasi berjalan (log, screenshot)
```

## Rubrik Penilaian (Tugas 11)

| Komponen | Bobot | Kriteria |
|---|---|---|
| `Dockerfile` valid & ter-build | 20% | Image berhasil dibangun dari base OS penuh |
| Script otomasi benar-benar berfungsi | 35% | Bukti nyata (log/screenshot) otomasi berjalan sesuai skenario dipilih |
| Analisis IaaS & keterbatasan simulasi Docker | 30% | Paham perbedaan container vs VM, bukan sekadar definisi |
| Proses & kontribusi kelompok | 15% | `JURNAL.md`, commit history |

## Batasan Penggunaan AI (Level 2)

Kebijakan **Level 2 (AI Assisted Idea Generation & Structuring)** berlaku — lihat [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Boleh bertanya opsi skenario otomasi apa saja yang umum dipakai; **tidak boleh** meminta AI menuliskan isi `provision.sh` atau `Dockerfile` secara lengkap. Catat pemakaian AI di "Log Penggunaan AI" pada `JURNAL.md`.

- `JURNAL.md` wajib menjelaskan fungsi tiap bagian `provision.sh` yang kalian tulis, termasuk apa yang terjadi jika salah satu baris dihapus (coba sendiri dan catat hasilnya).

---

## Pembagian Kontribusi Anggota

| Nama | NIM | Kontribusi Utama |
|---|---|---|
| **Nuevalen Refitra Alswando** | 103072430008 | Desain `Dockerfile` berbasis OS penuh (`ubuntu:22.04`), instalasi paket sistem (`cron`, `rsync`, `curl`, `python3`, `procps`, `tzdata`), konfigurasi zona waktu WIB dan `ENTRYPOINT`, serta analisis batas simulasi Docker vs VM |
| **Galang Herjuo Mulya** | 103072430006 | Implementasi & pengujian skenario utama backup otomatis terjadwal (`backup_job.sh` dengan `rsync`, arsip `tar.gz`, dan jadwal `cron`) pada `provision.sh` serta verifikasi pertambahan ukuran arsip saat ada file baru |
| **Haniel Juanta Sembiring** | 103072400145 | Implementasi & pengujian skenario pendukung log rotation/cleanup (`cleanup_job.sh` dengan `find -mtime +7`) dan health check HTTP port `8000` (`healthcheck_job.sh` dengan `curl`), termasuk pengujian kondisi layanan mati |
| **Rohmatul Choirul Anam** | 103072400024 | Integrasi end-to-end, eksperimen penghapusan baris `provision.sh`, pengumpulan log bukti di `bukti/`, penyusunan analisis model IaaS, perbandingan Docker vs VM, dan estimasi biaya AWS EC2 |

---

## Bagian 1 - Implementasi VM Linux Kustom & Otomasi Server FoodGo (Nuevalen, Galang, & Haniel)

> **Kontributor:**
> - **Nuevalen Refitra Alswando (103072430008):** Desain `Dockerfile` dan startup container
> - **Galang Herjuo Mulya (103072430006):** Skenario backup otomatis (`backup_job.sh`)
> - **Haniel Juanta Sembiring (103072400145):** Skenario log cleanup (`cleanup_job.sh`) dan health check (`healthcheck_job.sh`)

### 1.1 Arsitektur Simulasi Server IaaS

```mermaid
flowchart TB
    HOST["Host Laptop (Windows + Docker Desktop / WSL2 Kernel 6.18.58.1)"]

    subgraph VM["Simulasi VM Linux Kustom: Container foodgo-custom-vm (Ubuntu 22.04)"]
        ENTRY["ENTRYPOINT ./provision.sh (Simulasi EC2 User-Data)"]
        SVC["Mock Internal HTTP Service<br/>python3 -m http.server 8000"]
        CRON["Daemon cron (/etc/cron.d/foodgo-automation)<br/>Jadwal setiap 1 menit (demo)"]

        subgraph JOBS["Worker Scripts (/opt/provision/)"]
            BKP["backup_job.sh<br/>rsync + tar.gz -> /opt/foodgo/backup/"]
            CLN["cleanup_job.sh<br/>find -mtime +7 -> hapus log lama"]
            HC["healthcheck_job.sh<br/>curl http://localhost:8000/"]
        end

        LOG["/opt/provision/provision.log<br/>(dialirkan via tail -f oleh PID 1)"]
    end

    HOST -.->|Berbagi Kernel Host| VM
    ENTRY --> SVC
    ENTRY --> JOBS
    ENTRY --> CRON
    CRON -->|Eksekusi Berkala| JOBS
    HC -->|Cek Port 8000| SVC
    BKP --> LOG
    CLN --> LOG
    HC --> LOG
```

### 1.2 Desain `Dockerfile` (Base Image OS Penuh)

Sesuai ketentuan tugas, [`Dockerfile`](Dockerfile) memakai base image sistem operasi penuh **`ubuntu:22.04`** (bukan `ubuntu:22.04-slim` maupun `alpine`), karena pada model IaaS tim infrastruktur bertanggung jawab menyiapkan sendiri paket dan utilitas sistem operasi Linux dari awal.

Paket yang diinstal di dalam image:
1. **`cron`**: daemon penjadwalan tugas berkala Linux (`/etc/cron.d/foodgo-automation`).
2. **`rsync`**: utilitas sinkronisasi direktori secara inkremental dari `/opt/foodgo/data` ke `/opt/foodgo/backup/latest`.
3. **`curl`**: klien HTTP CLI untuk mengecek status endpoint layanan internal pada `http://localhost:8000/`.
4. **`python3`**: menjalankan layanan HTTP internal sederhana (`python3 -m http.server 8000`) sebagai target uji skenario *health check*.
5. **`procps` & `tzdata`**: utilitas pengecekan proses (`ps`, `pgrep`, `pkill`) dan pengaturan zona waktu `Asia/Jakarta` (WIB).

File `provision.sh` disalin ke `/opt/provision`, dibersihkan karakter CRLF-nya (`sed -i 's/\r$//' provision.sh` agar tidak error saat diedit dari Windows), diberi izin eksekusi (`chmod +x`), lalu dijalankan otomatis melalui `ENTRYPOINT ["./provision.sh"]` sebagai simulasi *user-data script* saat VM baru dinyalakan.

### 1.3 Skenario Otomasi Terpadu di `provision.sh`

Untuk memenuhi kebutuhan server otomasi internal FoodGo dengan biaya minimal, [`provision.sh`](provision.sh) menggabungkan **tiga skenario otomasi** yang berjalan sekali saat startup container lalu dieksekusi rutin oleh `cron` setiap 1 menit (pada server produksi jadwalnya cukup diubah menjadi harian, mis. `0 2 * * *`):

1. **Backup Otomatis Terjadwal (`backup_job.sh` - skenario utama):**
   - Menyinkronkan data operasional (`/opt/foodgo/data/orders_sample.csv` dan `menu_catalog.json`) ke `/opt/foodgo/backup/latest/` memakai `rsync -a --delete`.
   - Membuat arsip terkompresi bertimestamp `/opt/foodgo/backup/archives/foodgo-backup-YYYYMMDD-HHMMSS.tar.gz`.
2. **Log Rotation & Cleanup (`cleanup_job.sh` - skenario pendukung):**
   - Memindai `/var/log/foodgo/` menggunakan `find ... -name "*.log" -mtime +7` lalu menghapus log yang usianya lebih dari 7 hari (`app-old-10d.log`, `access-old-8d.log`), sementara log aktif (`app-current.log`) tetap dipertahankan.
3. **Health Check Periodik (`healthcheck_job.sh` - skenario pendukung):**
   - Mengecek ketersediaan layanan internal pada `http://localhost:8000/` memakai `curl -sf --max-time 3`. Jika merespons HTTP 200, tercatat status `OK`; jika proses layanan berhenti, tercatat `PERINGATAN: Service FoodGo (http://localhost:8000/) TIDAK MERESPONS!`.

### 1.4 Hasil Pengujian & Bukti Otomasi Berjalan

Pengujian dijalankan langsung menggunakan Docker (`docker build -t foodgo-custom-vm .` dan `docker run -d --name foodgo-vm-test foodgo-custom-vm`). Seluruh bukti log dan tangkapan layar terminal tersimpan di folder [`bukti/`](bukti/):

1. **Build Image Sukses ([`bukti/01_docker_build.txt`](bukti/01_docker_build.txt)):**
   Image `foodgo-custom-vm:latest` berhasil dibangun dari `ubuntu:22.04` beserta seluruh paket pendukung tanpa error.
2. **Eksekusi Startup & Siklus Cron Normal ([`bukti/02_container_logs_normal_dan_failure.txt`](bukti/02_container_logs_normal_dan_failure.txt)):**
   - Pada `22:28:50` (startup container), provisioning membuat data contoh, membersihkan `2` file log lama (`>7 hari`), mencatat health check `OK`, dan membuat arsip backup perdana `foodgo-backup-20261205-222850.tar.gz` (`364 bytes`).
   - Daemon `cron` berjalan otomatis pada `22:29:01`, `22:30:01`, dan `22:31:01` s.d. `22:31:02`, menghasilkan arsip baru tiap menit (`222901`, `223001`, `223101`).
3. **Uji Perubahan Data, Log Kadaluarsa Baru, dan Kegagalan Layanan ([`bukti/03_verifikasi_file_backup_dan_log.txt`](bukti/03_verifikasi_file_backup_dan_log.txt)):**
   - Pada pukul `22:31`, ditambahkan file data baru `/opt/foodgo/data/orders_new.csv`, dibuat log lama `/var/log/foodgo/expired-test.log` (diatur mundur lebih dari 7 hari dengan `touch -d`), lalu proses `python3 -m http.server 8000` (PID 31) dimatikan dengan `kill 31`.
   - Pada siklus `cron` berikutnya (`22:32:01`), ketiga skenario langsung bereaksi:
     - `[HEALTHCHECK] PERINGATAN: Service FoodGo (http://localhost:8000/) TIDAK MERESPONS!` (muncul kembali pada `22:33:01`).
     - `[CLEANUP] Menghapus 1 file log lebih dari 7 hari dari /var/log/foodgo` (`expired-test.log` terhapus, sedangkan `app-current.log` tetap aman).
     - `[BACKUP] Sinkronisasi rsync & arsip selesai: .../foodgo-backup-20261205-223201.tar.gz (421 bytes)` - ukuran arsip naik dari `364 bytes` menjadi `421 bytes` dan `orders_new.csv` ikut tersalin ke `/opt/foodgo/backup/latest/`.

---

## Bagian 2 - Analisis Mengapa Skenario Ini Termasuk Model IaaS (Rohmatul Choirul Anam)

> **Kontributor:** Rohmatul Choirul Anam (103072400024)

Berdasarkan model **Shared Responsibility**, batas antara **IaaS**, **PaaS**, dan **SaaS** ditentukan oleh lapisan mana yang dikelola penyedia cloud dan lapisan mana yang menjadi tanggung jawab perusahaan (FoodGo):

| Lapisan Sistem | On-Premise | **IaaS (Skenario Tugas Ini)** | PaaS | SaaS |
|---|---|---|---|---|
| **Data & Konfigurasi Operasional** (`/opt/foodgo/data`, jadwal retensi) | Pengguna | **Pengguna** | Pengguna | Pengguna (terbatas UI) |
| **Aplikasi & Skrip Otomasi** (`provision.sh`, `backup_job.sh`, `healthcheck_job.sh`) | Pengguna | **Pengguna** | Pengguna | Penyedia |
| **Runtime & Tools OS** (`python3`, `rsync`, `curl`, `cron`) | Pengguna | **Pengguna** | Penyedia | Penyedia |
| **Sistem Operasi & Konfigurasi** (`Ubuntu 22.04`, `/etc/cron.d`, `tzdata`, permission) | Pengguna | **Pengguna** | Penyedia | Penyedia |
| **Virtualisasi / Hypervisor** | Pengguna | Penyedia | Penyedia | Penyedia |
| **Server Fisik, Storage, & Jaringan Data Center** | Pengguna | Penyedia | Penyedia | Penyedia |

**Alasan skenario ini termasuk IaaS (bukan PaaS maupun SaaS):**
1. **Kendali langsung di level Sistem Operasi:** Di skenario ini kita memilih sendiri distribusi Linux (`ubuntu:22.04`), mengatur zona waktu (`Asia/Jakarta`), menjalankan `apt-get update`, dan menginstal paket OS (`cron`, `rsync`, `curl`). Pada **PaaS** (seperti Heroku, Render, atau Cloud Run), pengguna tidak mengelola sistem operasi, tidak menginstal paket `apt`, dan tidak bisa mengatur daemon OS seperti `/etc/cron.d/foodgo-automation`.
2. **Pengelolaan direktori lokal, permission, dan proses Linux:** Perusahaan mengatur sendiri lokasi direktori (`/opt/foodgo/data`, `/opt/foodgo/backup`, `/var/log/foodgo`), izin file (`chmod +x`, `chmod 0644`), serta siklus hidup daemon (`service cron start` dan proses background port `8000`).
3. **Bukan SaaS:** Perusahaan tidak menyewa aplikasi backup atau layanan monitoring siap pakai dari vendor, melainkan menyiapkan server Linux kustom sendiri agar skrip otomasi internal dapat diatur bebas dengan biaya seminimal mungkin.

---

## Bagian 3 - Perbandingan Docker Container vs VM Sungguhan & Keterbatasan Simulasi (Nuevalen & Rohmatul Choirul Anam)

> **Kontributor:** Nuevalen Refitra Alswando (103072430008) & Rohmatul Choirul Anam (103072400024)

### 3.1 Perbandingan Teknis Container vs Virtual Machine

| Aspek | Docker Container (Simulasi di Tugas Ini) | Virtual Machine (VM IaaS Sungguhan, mis. AWS EC2 / KVM) |
|---|---|---|
| **Lapisan Isolasi** | **OS-level virtualization**: memanfaatkan Linux *namespaces* (PID, Net, Mount, UTS) dan *cgroups* untuk memisahkan proses di atas satu OS host. | **Hardware-level virtualization**: *hypervisor* (Xen/KVM/Nitro) mengemulasi perangkat keras virtual sehingga tiap VM memiliki Guest OS dan kernel terpisah. |
| **Kernel** | **Berbagi kernel dengan host.** Terlihat langsung dari log container kami: `Kernel: 6.18.58.1-microsoft-standard-WSL2` (container Ubuntu 22.04 memakai kernel Linux milik host WSL2, bukan kernel Ubuntu sendiri). | **Memiliki kernel sendiri yang terisolasi penuh.** VM dapat menjalankan versi kernel Linux berbeda atau bahkan OS lain seperti Windows Server di atas host Linux. |
| **Overhead & Ukuran** | Lebih ringan karena hanya membawa *user-space* OS + dependensi; pemakaian RAM saat idle hanya puluhan MB. | Lebih berat karena menjalankan kernel lengkap + daemon OS penuh (*systemd*, driver virtual); RAM minimal ratusan MB hingga beberapa GB. |
| **Waktu Boot** | **Sekitar 1-2 detik** (langsung menjalankan `ENTRYPOINT ./provision.sh`). | **Puluhan detik hingga beberapa menit** (melewati BIOS/UEFI virtual, bootloader GRUB, inisialisasi kernel, dan *systemd*). |
| **Keamanan & *Blast Radius*** | Isolasi lebih tipis: celah *kernel exploit* dari satu container berisiko berdampak ke host maupun container lain di kernel yang sama. | Isolasi lebih kuat: lapisan hypervisor memisahkan ruang memori dan kernel antar-tenant secara tegas. |
| **Use Case Paling Cocok** | Microservice *stateless*, CI/CD runner, environment development yang seragam, dan orkestrasi auto-scaling cepat. | Beban kerja multi-tenant yang butuh isolasi ketat, aplikasi *legacy* dengan kernel/OS khusus, atau server dengan konfigurasi *kernel hardening*. |

### 3.2 Kapan Simulasi Docker Tidak Cukup Merepresentasikan IaaS Asli

Meskipun `foodgo-custom-vm` cukup baik untuk menyimulasikan *user-data script* di level *user-space* Ubuntu, simulasi Docker ini **tidak cukup** menggantikan VM IaaS sungguhan pada situasi berikut:

1. **Kebutuhan custom kernel atau modul kernel tertentu:** Jika perusahaan memerlukan versi kernel Linux spesifik, memuat modul kernel (`modprobe`, misalnya modul filesystem khusus atau WireGuard/eBPF di level kernel), atau mengubah parameter `sysctl` tingkat host, container tidak dapat melakukannya secara terpisah karena berbagi kernel dengan host.
2. **Kebutuhan sistem operasi dengan kernel berbeda dari host:** Container Linux standar tidak bisa menjalankan VM FreeBSD atau Windows Server penuh di atas kernel Linux host; kasus seperti ini memerlukan hypervisor VM sungguhan.
3. **Manajemen `systemd`, partisi disk, dan jaringan VPC nyata:** Di Docker standar, PID 1 adalah `./provision.sh` (`tail -f`) dan bukan `systemd`, sehingga unit `.service` maupun *systemd timers* tidak berjalan alami seperti pada EC2. Selain itu, simulasi ini belum mencakup pengelolaan *block storage* (`LVM`, `mkfs`, `mount` disk EBS terpisah), *Security Group* firewall cloud, dan *Elastic IP*.
4. **Persistensi penyimpanan secara default:** Saat container dijalankan dengan `docker run --rm`, seluruh file backup di `/opt/foodgo/backup` langsung hilang ketika container dihapus kecuali dipasang *Docker volume*. Pada VM IaaS, root/data volume (EBS) bersifat persisten secara default walau VM dimatikan (*stopped*).

---

## Bagian 4 - Estimasi Spesifikasi & Biaya Jika Di-Deploy ke Cloud Asli (AWS EC2) (Rohmatul Choirul Anam)

> **Kontributor:** Rohmatul Choirul Anam (103072400024)

Jika server otomasi internal FoodGo ini di-deploy ke layanan IaaS publik seperti **AWS EC2**:

### 4.1 Spesifikasi Instance yang Dibutuhkan
Beban skrip otomasi ini ringan karena hanya menjalankan `cron`, `rsync`, `tar`, `find`, `curl`, dan satu layanan HTTP kecil (pemakaian RAM di container hanya belasan MB). Karena itu, tipe instance terkecil sudah memadai:
- **Tipe Instance:** **`t2.micro`** (1 vCPU, 1 GiB RAM) atau **`t3.micro`** (2 vCPU *burstable*, 1 GiB RAM).
- **Storage:** **Amazon EBS `gp3` 20-30 GiB** untuk root OS Ubuntu Server 22.04 LTS, folder `/opt/foodgo/backup`, dan `/var/log/foodgo`.
- **Region:** `ap-southeast-3` (Jakarta) atau `ap-southeast-1` (Singapore) agar latensi ke layanan internal perusahaan di Indonesia rendah.

### 4.2 Estimasi Biaya di Luar Batas AWS Free Tier

Pada 12 bulan pertama akun baru, AWS Free Tier umumnya menanggung **750 jam/bulan** `t2.micro`/`t3.micro` dan **30 GiB** EBS. Jika sudah keluar dari batas Free Tier dan VM menyala **24/7 (730 jam/bulan)**:

| Komponen Biaya AWS | Asumsi Pemakaian (1 Bulan) | Estimasi Tarif Referensi (On-Demand) | Estimasi Biaya / Bulan |
|---|---|---|---|
| **Compute: EC2 `t2.micro` (Linux)** | 730 jam (24/7) | ~USD 0.0116/jam (`us-east-1`) s.d. ~USD 0.0146/jam (Asia Pasifik) | **USD 8.47 - USD 10.66** *(atau ~USD 7.59-9.64 untuk `t3.micro`)* |
| **Storage: EBS `gp3`** | 30 GiB | ~USD 0.08 - USD 0.096 / GiB-bulan | **USD 2.40 - USD 2.88** |
| **EBS Snapshot / Arsip S3 + Egress Ringan** | ~5-10 GB arsip backup & transfer keluar minimal | ~USD 0.023-0.05/GB storage + egress ~USD 0.09-0.12/GB | **USD 0.50 - USD 2.00** |
| **Total Estimasi Kasar / Bulan** | VM aktif non-stop 24/7 | | **~USD 11.40 - USD 15.50 / bulan** *(sekitar Rp180.000 - Rp250.000/bulan)* |

> **Catatan efisiensi biaya:** Apabila server pada praktiknya hanya dipakai untuk *batch backup* harian (tidak perlu nyala 24 jam) atau menggunakan skema **1-Year Savings Plan / Reserved Instance**, biaya komputasi EC2 dapat ditekan sekitar 30-40% menjadi kisaran **USD 6-9/bulan** total.

