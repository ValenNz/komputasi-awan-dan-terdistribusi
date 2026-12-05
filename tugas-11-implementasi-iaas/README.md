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

Kebijakan Level 2 (AI Assisted Idea Generation & Structuring) berlaku — lihat ../RUBRIK-UMUM.md. Boleh bertanya opsi skenario otomasi apa saja yang umum dipakai; tidak boleh meminta AI menuliskan isi provision.sh atau Dockerfile secara lengkap. Catat pemakaian AI di "Log Penggunaan AI" pada JURNAL.md.

- `JURNAL.md` wajib menjelaskan fungsi tiap bagian `provision.sh` yang kalian tulis, termasuk apa yang terjadi jika salah satu baris dihapus (coba sendiri dan catat hasilnya).

---

## Pembagian Kontribusi Anggota

| Nama | NIM | Kontribusi Utama |
|---|---|---|
| **Nuevalen Refitra Alswando** | 103072430008 | Desain `Dockerfile` berbasis OS penuh (`ubuntu:22.04`), instalasi paket sistem (`cron`, `rsync`, `curl`, `python3`, `procps`, `tzdata`), konfigurasi zona waktu WIB dan `ENTRYPOINT`, serta analisis batas simulasi Docker vs VM |
| **Galang Herjuo Mulya** | 103072430006 | Implementasi & pengujian skenario utama backup otomatis terjadwal (`backup_job.sh` dengan `rsync`, arsip `tar.gz`, dan jadwal `cron`) pada `provision.sh` serta verifikasi pertambahan ukuran arsip saat ada file baru |
| **Haniel Juanta Sembiring** | 103072400145 | Implementasi & pengujian skenario pendukung log rotation/cleanup (`cleanup_job.sh` dengan `find -mtime +7`) dan health check HTTP port `8000` (`healthcheck_job.sh` dengan `curl`), termasuk pengujian kondisi layanan mati |
| **Rohmatul Choirul Anam** | 103072400024 | Integrasi end-to-end, eksperimen penghapusan baris `provision.sh`, pengumpulan seluruh log bukti di `bukti/`, penyusunan analisis model IaaS, perbandingan Docker vs VM, dan estimasi biaya AWS EC2 |

---

## Bagian 1 - Implementasi VM Linux Kustom & Otomasi Server FoodGo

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

Sesuai ketentuan tugas, [`Dockerfile`](Dockerfile) menggunakan base image sistem operasi penuh **`ubuntu:22.04`** (bukan `ubuntu:22.04-slim` maupun `alpine`), karena pada model IaaS administrator mengelola lingkungan sistem operasi Linux yang lengkap beserta utilitas manajemen sistemnya.

Paket yang diinstal di dalam image:
1. **`cron`**: daemon penjadwalan tugas berkala Linux (`/etc/cron.d/foodgo-automation`).
2. **`rsync`**: utilitas sinkronisasi direktori secara inkremental dari `/opt/foodgo/data` ke `/opt/foodgo/backup/latest`.
3. **`curl`**: klien HTTP CLI untuk memeriksa kesehatan endpoint layanan internal pada `http://localhost:8000/`.
4. **`python3`**: menjalankan layanan HTTP internal simulasi FoodGo (`python3 -m http.server 8000`) sebagai target nyata untuk skenario *health check*.
5. **`procps` & `tzdata`**: utilitas pemantauan proses (`ps`, `pgrep`, `pkill`) dan pengaturan zona waktu `Asia/Jakarta` (WIB).

File `provision.sh` disalin ke `/opt/provision`, dinormalisasi line ending-nya (`sed -i 's/\r$//' provision.sh` agar aman bila disunting di Windows), diberi izin eksekusi (`chmod +x`), lalu dijalankan otomatis melalui `ENTRYPOINT ["./provision.sh"]` sebagai simulasi *user-data script* ketika VM cloud baru dinyalakan.

### 1.3 Skenario Otomasi Terpadu di `provision.sh`

Untuk memenuhi kebutuhan operasional server internal FoodGo dengan biaya minimal, [`provision.sh`](provision.sh) mengimplementasikan **tiga otomasi terpadu** yang langsung dijalankan satu kali saat *startup* dan kemudian dijadwalkan ulang oleh `cron` setiap 1 menit (untuk keperluan pembuktian di container; pada server produksi umumnya dijadwalkan harian mis. `0 2 * * *`):

1. **Backup Otomatis Terjadwal (`backup_job.sh` — skenario utama):**
   - Menyinkronkan data operasional contoh (`/opt/foodgo/data/orders_sample.csv` dan `menu_catalog.json`) ke `/opt/foodgo/backup/latest/` menggunakan `rsync -a --delete`.
   - Membuat arsip terkompresi bertimestamp `/opt/foodgo/backup/archives/foodgo-backup-YYYYMMDD-HHMMSS.tar.gz`.
2. **Log Rotation & Cleanup (`cleanup_job.sh` — skenario pendukung):**
   - Memindai `/var/log/foodgo/` menggunakan `find ... -name "*.log" -mtime +7` dan menghapus file log yang berumur lebih dari 7 hari (`app-old-10d.log`, `access-old-8d.log`), sementara log aktif hari ini (`app-current.log`) tetap dipertahankan.
3. **Health Check Periodik (`healthcheck_job.sh` — skenario pendukung):**
   - Menguji ketersediaan layanan internal FoodGo pada `http://localhost:8000/` menggunakan `curl -sf --max-time 3`. Jika merespons HTTP 200, tercatat status `OK`; jika proses layanan mati, tercatat pesan `PERINGATAN: Service FoodGo (http://localhost:8000/) TIDAK MERESPONS!`.

### 1.4 Hasil Pengujian & Bukti Otomasi Berjalan

Pengujian dijalankan langsung menggunakan Docker (`docker build -t foodgo-custom-vm .` dan `docker run -d --name foodgo-vm-test foodgo-custom-vm`). Seluruh log asli tersimpan di folder [`bukti/`](bukti/):

1. **Build Image Sukses ([`bukti/01_docker_build.txt`](bukti/01_docker_build.txt)):**
   Image `foodgo-custom-vm:latest` berhasil dibangun dari `ubuntu:22.04` dengan instalasi seluruh paket pendukung tanpa error.
2. **Eksekusi Awal & Jadwal Cron Normal ([`bukti/02_container_logs_normal_dan_failure.txt`](bukti/02_container_logs_normal_dan_failure.txt)):**
   - Pada `22:28:50` (startup container), provisioning membuat data contoh, membersihkan `2` file log lama (`>7 hari`), mencatat health check `OK`, dan menghasilkan arsip backup perdana `foodgo-backup-20261205-222850.tar.gz` (`364 bytes`).
   - Daemon `cron` aktif dan mengeksekusi ketiga skenario secara otomatis pada `22:29:01`, `22:30:01`, dan `22:31:01`–`22:31:02`, menghasilkan arsip baru tiap menit (`222901`, `223001`, `223101`).
3. **Uji Perubahan Data, Log Kadaluarsa Baru, dan Kegagalan Service ([`bukti/03_verifikasi_file_backup_dan_log.txt`](bukti/03_verifikasi_file_backup_dan_log.txt)):**
   - Pada pukul `22:31`, disuntikkan file data baru `/opt/foodgo/data/orders_new.csv`, log kadaluarsa `/var/log/foodgo/expired-test.log` (timestamp Nov 24, 2025), serta proses `python3 -m http.server 8000` (PID 31) dimatikan dengan `kill 31`.
   - Pada siklus `cron` berikutnya (`22:32:01`), otomasi langsung bereaksi nyata:
     - `[HEALTHCHECK] PERINGATAN: Service FoodGo (http://localhost:8000/) TIDAK MERESPONS!` (berulang lagi pada `22:33:01`).
     - `[CLEANUP] Menghapus 1 file log lebih dari 7 hari dari /var/log/foodgo` (`expired-test.log` terhapus, sedangkan `app-current.log` tetap aman).
     - `[BACKUP] Sinkronisasi rsync & arsip selesai: .../foodgo-backup-20261205-223201.tar.gz (421 bytes)` — ukuran arsip naik dari `364 bytes` menjadi `421 bytes` dan `orders_new.csv` ikut tersinkron ke `/opt/foodgo/backup/latest/`.

---

## Bagian 2 - Analisis Mengapa Skenario Ini Termasuk Model IaaS

Berdasarkan model **Shared Responsibility** pada komputasi awan, perbedaan **IaaS**, **PaaS**, dan **SaaS** ditentukan oleh lapisan mana yang dikelola penyedia cloud dan lapisan mana yang menjadi tanggung jawab pengguna (perusahaan FoodGo):

| Lapisan Sistem | On-Premise | **IaaS (Skenario Tugas Ini)** | PaaS | SaaS |
|---|---|---|---|---|
| **Data & Konfigurasi Operasional** (`/opt/foodgo/data`, jadwal retensi) | Pengguna | **Pengguna** | Pengguna | Pengguna (terbatas UI) |
| **Aplikasi & Skrip Otomasi** (`provision.sh`, `backup_job.sh`, `healthcheck_job.sh`) | Pengguna | **Pengguna** | Pengguna | Penyedia |
| **Runtime & Tools OS** (`python3`, `rsync`, `curl`, `cron`) | Pengguna | **Pengguna** | Penyedia | Penyedia |
| **Sistem Operasi & Konfigurasi** (`Ubuntu 22.04`, `/etc/cron.d`, `tzdata`, permission) | Pengguna | **Pengguna** | Penyedia | Penyedia |
| **Virtualisasi / Hypervisor** | Pengguna | Penyedia | Penyedia | Penyedia |
| **Server Fisik, Storage, & Jaringan Data Center** | Pengguna | Penyedia | Penyedia | Penyedia |

**Alasan skenario ini adalah IaaS (bukan PaaS maupun SaaS):**
1. **Kendali penuh di level Sistem Operasi:** Pada skenario ini, tim harus memilih distribusi OS dasar (`ubuntu:22.04`), mengatur zona waktu sistem (`Asia/Jakarta`), memperbarui repositori paket (`apt-get update`), serta menentukan sendiri paket level sistem yang diinstal (`cron`, `rsync`, `curl`). Pada **PaaS** (misalnya Heroku, Vercel, atau Cloud Run), pengguna tidak mengelola OS, tidak menginstal paket `apt`, dan tidak bisa mengonfigurasi daemon OS seperti `/etc/cron.d/foodgo-automation` secara langsung.
2. **Pengelolaan penyimpanan lokal, struktur direktori, dan permission Linux:** Perusahaan bertanggung jawab merancang tata letak direktori sistem (`/opt/foodgo/data`, `/opt/foodgo/backup`, `/var/log/foodgo`), hak akses (`chmod +x`, `chmod 0644`), serta siklus hidup proses/daemon (`service cron start`, proses background port `8000`).
3. **Bukan SaaS:** Perusahaan tidak memakai aplikasi pihak ketiga siap pakai (mis. layanan backup SaaS atau monitoring SaaS eksternal), melainkan membangun server Linux kustom sendiri untuk menjalankan skrip Bash internal secara fleksibel dengan biaya minimal.

---

## Bagian 3 - Perbandingan Docker Container vs VM Sungguhan & Keterbatasan Simulasi

### 3.1 Perbandingan Teknis Container vs Virtual Machine

| Aspek | Docker Container (Simulasi di Tugas Ini) | Virtual Machine (VM IaaS Sungguhan, mis. AWS EC2 / KVM) |
|---|---|---|
| **Lapisan Isolasi** | **OS-level virtualization**: menggunakan Linux *namespaces* (PID, Net, Mount, UTS) dan *cgroups* untuk mengisolasi proses di atas satu OS host. | **Hardware-level virtualization**: *hypervisor* (Xen/KVM/Nitro) mengemulasi perangkat keras virtual sehingga setiap VM memiliki Guest OS dan kernel terpisah. |
| **Kernel** | **Berbagi kernel dengan host.** Terbukti langsung di log container kami: `Kernel: 6.18.58.1-microsoft-standard-WSL2` — container Ubuntu 22.04 memakai kernel Linux milik host WSL2, bukan kernel Ubuntu sendiri. | **Memiliki kernel sendiri yang terisolasi penuh.** VM bisa menjalankan versi kernel Linux berbeda atau bahkan OS berbeda (mis. Windows Server di atas host Linux). |
| **Overhead & Ukuran** | Sangat ringan (hanya memaketkan *user-space* OS + dependensi); ukuran layer minimal dan pemakaian RAM puluhan MB saat idle. | Lebih berat karena menjalankan seluruh kernel + daemon OS penuh (*systemd*, driver virtual); RAM minimal ratusan MB–GB. |
| **Waktu Boot** | **Sub-detik hingga ~1–2 detik** (langsung menjalankan `ENTRYPOINT ./provision.sh`). | **Puluhan detik hingga beberapa menit** (melewati BIOS/UEFI virtual, bootloader GRUB, inisialisasi kernel, dan *systemd*). |
| **Keamanan & *Blast Radius*** | Isolasi lebih tipis: kerentanan *kernel exploit* pada satu container berpotensi berdampak ke host dan container lain di kernel yang sama. | Isolasi lebih kuat: batas hypervisor memisahkan ruang memori dan kernel antar-tenant secara keras. |
| **Use Case Paling Cocok** | Microservice *stateless*, CI/CD runner, environment dev yang konsisten, orkestrasi Kubernetes/auto-scaling cepat. | Beban kerja multi-tenant tidak tepercaya, aplikasi *legacy* butuh OS/kernel khusus, database sensitif dengan *kernel hardening*, atau server otomasi terisolasi penuh. |

### 3.2 Kapan Simulasi Docker Tidak Cukup Merepresentasikan IaaS Asli

Meskipun `foodgo-custom-vm` berhasil mensimulasikan pengalaman provisioning *user-data* di level *user-space* Ubuntu, simulasi Docker ini **tidak cukup** merepresentasikan IaaS asli pada kondisi berikut:

1. **Kebutuhan modifikasi kernel atau modul kernel khusus:** Jika perusahaan membutuhkan kernel Linux versi spesifik, memuat modul kernel (`modprobe`, misalnya modul filesystem khusus atau eBPF/WireGuard tingkat kernel), atau mengubah parameter `sysctl` tertentu di level host, container tidak dapat melakukannya secara independen karena berbagi kernel dengan host.
2. **Kebutuhan sistem operasi dengan kernel berbeda dari host:** Tidak mungkin menjalankan VM FreeBSD atau Windows Server penuh di atas kernel Linux host menggunakan container Linux standar — diperlukan hypervisor IaaS sungguhan.
3. **Pengelolaan `systemd`, *disk partitioning*, dan jaringan VPC nyata:** Di Docker container standar, PID 1 bukan `systemd` melainkan `./provision.sh` (`tail -f`), sehingga unit `.service` dan *systemd timers* tidak berjalan alami seperti pada VM EC2; selain itu simulasi ini belum mencakup manajemen *block storage* (`LVM`, `mkfs`, `mount` disk EBS terpisah), *Security Group* cloud, maupun *Elastic IP*.
4. **Ketahanan persistensi secara default:** Pada simulasi ini (`docker run --rm`), saat container dimatikan seluruh file backup di `/opt/foodgo/backup` ikut hilang kecuali dipasang *Docker volume*, sedangkan VM IaaS secara bawaan memakai root/data volume persisten (EBS) yang tetap bertahan saat VM di-*stop*.

---

## Bagian 4 - Estimasi Spesifikasi & Biaya Jika Di-Deploy ke Cloud Asli (AWS EC2)

Jika server otomasi internal FoodGo ini benar-benar di-deploy ke infrastruktur IaaS publik seperti **AWS EC2**:

### 4.1 Spesifikasi Instance yang Dibutuhkan
Beban kerja pada skrip ini sangat ringan: hanya menjalankan `cron`, `rsync`, `tar`, `find`, `curl`, dan satu proses HTTP kecil (pemakaian RAM saat pengujian di container hanya belasan MB). Oleh karena itu, instance kelas terkecil sudah lebih dari cukup:
- **Tipe Instance:** **`t2.micro`** (1 vCPU, 1 GiB RAM) atau generasi lebih baru **`t3.micro`** (2 vCPU *burstable*, 1 GiB RAM).
- **Storage:** **Amazon EBS `gp3` 20–30 GiB** untuk root OS Ubuntu Server 22.04 LTS + direktori `/opt/foodgo/backup` + `/var/log/foodgo`.
- **Region:** `ap-southeast-3` (Jakarta) atau `ap-southeast-1` (Singapore) agar latensi ke layanan internal perusahaan di Indonesia rendah.

### 4.2 Estimasi Biaya di Luar Batas AWS Free Tier

Selama 12 bulan pertama akun baru, AWS Free Tier umumnya mencakup **750 jam/bulan** `t2.micro`/`t3.micro` dan **30 GiB** EBS. Apabila sudah melewati masa Free Tier (atau menggunakan akun reguler) dan VM dinyalakan **24/7 (730 jam/bulan)**:

| Komponen Biaya AWS | Asumsi Pemakaian (1 Bulan) | Estimasi Tarif Referensi (On-Demand) | Estimasi Biaya / Bulan |
|---|---|---|---|
| **Compute: EC2 `t2.micro` (Linux)** | 730 jam (24/7) | ~USD 0.0116/jam (`us-east-1`) s.d. ~USD 0.0146/jam (Asia Pasifik) | **USD 8.47 – USD 10.66** *(atau ~USD 7.59–9.64 untuk `t3.micro`)* |
| **Storage: EBS `gp3`** | 30 GiB | ~USD 0.08 – USD 0.096 / GiB-bulan | **USD 2.40 – USD 2.88** |
| **EBS Snapshot / Arsip S3 + Egress Ringan** | ~5–10 GB arsip backup & transfer keluar minimal | ~USD 0.023–0.05/GB storage + egress ~USD 0.09–0.12/GB | **USD 0.50 – USD 2.00** |
| **Total Estimasi Kasar / Bulan** | VM aktif non-stop 24/7 | | **~USD 11.40 – USD 15.50 / bulan** *(sekitar Rp180.000 – Rp250.000/bulan)* |

> **Catatan optimasi biaya:** Jika pada praktik nyata server hanya dipakai untuk *batch backup* terjadwal (bukan *health check* 24 jam) atau dapat memakai skema **1-Year Savings Plan / Reserved Instance**, biaya komputasi EC2 dapat ditekan sekitar 30–40% menjadi sekitar **USD 6–9/bulan** total.

