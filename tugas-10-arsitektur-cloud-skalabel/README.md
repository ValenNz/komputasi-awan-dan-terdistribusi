# Tugas 10 (Pekan 10) — Arsitektur Cloud yang Skalabel

**Materi terkait:** Workload Distribution, Resource Pooling, Dynamic/Horizontal/Vertical Scalability, Load Balancing.

## Studi Kasus

Situs web tiket konser "TicketGo" **mogok total** karena tidak mampu menangani lonjakan **1 juta pengguna dalam 1 menit** saat penjualan tiket dibuka (fenomena *thundering herd*). Server tunggal mereka kehabisan koneksi dan CPU 100% dalam hitungan detik.

## Tugas Kelompok

Simulasikan (di laptop, memakai Docker Compose) sebuah arsitektur dengan **Load Balancer** di depan **beberapa instance aplikasi identik**, lalu buktikan dengan load test sederhana bahwa distribusi beban benar-benar terjadi.

### Yang Sudah Disediakan

- `app/app.py` — skeleton server HTTP super sederhana yang mengembalikan ID instance-nya sendiri (supaya kalian bisa melihat request mana ditangani instance mana).
- `nginx/nginx.conf` — skeleton konfigurasi Nginx sebagai Load Balancer, dengan 3 backend (`app1`, `app2`, `app3`).
- `docker-compose.yml` — skeleton yang menjalankan 3 instance `app` + 1 `nginx` sebagai LB.
- `load_test.py` — skeleton script pengirim request konkuren untuk menguji distribusi beban.

### Langkah Kerja

1. Lengkapi `# TODO` di `app/app.py` (kembalikan `INSTANCE_ID` dari environment variable di response).
2. Lengkapi `# TODO` di `nginx/nginx.conf` (buat `upstream` block berisi 3 backend, gunakan di `proxy_pass`).
3. Jalankan:
   ```bash
   docker compose up --build
   ```
4. Lengkapi `load_test.py` untuk mengirim **N request konkuren** (mis. 300 request, 30 thread) ke `http://localhost:8080/`, lalu hitung berapa kali masing-masing instance (`app1`/`app2`/`app3`) menangani request — buktikan beban **terdistribusi**, bukan selalu ke satu instance saja.
5. **Simulasikan scale-up manual**: tambah 1 instance lagi (`app4`) di `docker-compose.yml` + `nginx.conf`, restart, ulangi load test, bandingkan distribusi beban.
6. **Simulasikan Vertical Scaling** untuk perbandingan: jalankan **1 instance saja** tapi beri batas resource lebih besar (`docker run --cpus=2 --memory=1g ...` atau field `deploy.resources` di compose), lakukan load test yang sama, catat latensi/kegagalan dibanding skenario horizontal 3 instance.

## Analisis yang Wajib Ditulis di `README.md`

1. Bukti distribusi beban (angka request per instance) dari load test horizontal.
2. Perbandingan hasil **Horizontal Scaling (3-4 instance kecil)** vs **Vertical Scaling (1 instance besar)** — mana yang lebih tangguh untuk skenario *thundering herd* seperti TicketGo, dan kenapa.
3. Jelaskan **keterbatasan simulasi ini** dibanding *auto-scaling* cloud sungguhan (mis. AWS Auto Scaling Group): di sini kalian menambah instance **manual**, sedangkan cloud asli menambah/mengurangi instance **otomatis berdasarkan metrik** (CPU, jumlah request) tanpa campur tangan manusia. Jelaskan komponen apa yang dibutuhkan agar proses manual kalian bisa jadi otomatis (mis. metric collector + auto-scaler + health check).

## Struktur Submission

```
tugas-10-arsitektur-cloud-skalabel/
├── README.md
├── JURNAL.md
├── docker-compose.yml
├── app/
│   └── app.py
├── nginx/
│   └── nginx.conf
├── load_test.py
└── bukti/          # Output load test (horizontal vs vertical), screenshot docker compose ps
```

## Rubrik Penilaian (Tugas 10)

| Komponen | Bobot | Kriteria |
|---|---|---|
| LB & multi-instance berjalan | 30% | Nginx berhasil mendistribusikan request ke ≥3 instance berbeda |
| Load test & bukti distribusi | 25% | Angka konkret request per instance, bukan klaim tanpa data |
| Analisis Horizontal vs Vertical | 25% | Perbandingan berbasis hasil eksperimen sendiri, bukan teori generik |
| Analisis keterbatasan vs auto-scaling nyata | 10% | Paham perbedaan simulasi manual vs mekanisme otomatis di cloud asli |
| Proses & kontribusi kelompok | 10% | `JURNAL.md`, commit history |

## Batasan Penggunaan AI (Level 2)

Kebijakan **Level 2 (AI Assisted Idea Generation & Structuring)** berlaku — lihat [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Boleh bertanya konsep umum load balancing ke AI; **tidak boleh** meminta AI menuliskan isi `# TODO` di `app/app.py`, `nginx/nginx.conf`, atau `load_test.py`. Catat pemakaian AI di "Log Penggunaan AI" pada `JURNAL.md`.

- `JURNAL.md` wajib mencatat apa yang terjadi jika satu instance `app` dimatikan saat load test berjalan (jalankan skenario ini dan catat hasilnya, jangan cuma diklaim tanpa data).

---

## Pembagian Kontribusi Anggota

| Nama | NIM | Kontribusi Utama |
|---|---|---|
| **Nuevalen Refitra Alswando** | 103072430008 | Integrasi `docker-compose.yml` (konfigurasi multi-instance `app1`-`app4`, pembatasan resource container, dan profil `app_vertical`), koordinasi skenario scale-up horizontal, serta analisis keterbatasan simulasi manual dibanding Auto-Scaling Cloud |
| **Galang Herjuo Mulya** | 103072430006 | Implementasi `app/app.py` (pembacaan `INSTANCE_ID` dari environment variable dan format HTTP response), pengujian identitas instance, serta pelaksanaan dan analisis skenario kegagalan instance (*failover* saat 1 backend mati) |
| **Haniel Juanta Sembiring** | 103072400145 | Konfigurasi Load Balancer `nginx/nginx.conf` (blok `upstream app_backend`, `proxy_pass`, parameter `max_fails`, `fail_timeout`, dan `proxy_next_upstream`), verifikasi distribusi request *Round-Robin*, serta pembuatan diagram arsitektur |
| **Rohmatul Choirul Anam** | 103072400024 | Implementasi `load_test.py` (ekstraksi `INSTANCE_ID`, kontrol konkurensi menggunakan `threading.Semaphore`, dan pengumpulan metrik latensi Mean/P50/P95), serta analisis perbandingan Horizontal vs Vertical Scaling |

---

## Bagian 1 - Arsitektur Load Balancing & Implementasi Multi-Instance (Nuevalen, Galang, & Haniel)

> **Kontributor:**
> - **Galang Herjuo Mulya (103072430006):** Implementasi aplikasi backend (`app/app.py`)
> - **Haniel Juanta Sembiring (103072400145):** Konfigurasi Nginx Load Balancer (`nginx/nginx.conf`) & Diagram Arsitektur
> - **Nuevalen Refitra Alswando (103072430008):** Orkestrasi layanan dan pembatasan resource (`docker-compose.yml`)

### 1.1 Diagram Arsitektur Simulasi TicketGo

```mermaid
flowchart LR
    CLIENT(["load_test.py<br/>300 Request Konkuren<br/>(Concurrency = 30)"])
    
    subgraph DOCKER["Docker Compose Network"]
        LB["Nginx Load Balancer<br/>Port 8080:80<br/>Upstream: app_backend (Round-Robin)"]
        
        subgraph POOL["Resource Pool - Backend Instances"]
            APP1["app1:8000<br/>INSTANCE_ID=app1<br/>(0.50 CPU, 256MB)"]
            APP2["app2:8000<br/>INSTANCE_ID=app2<br/>(0.50 CPU, 256MB)"]
            APP3["app3:8000<br/>INSTANCE_ID=app3<br/>(0.50 CPU, 256MB)"]
            APP4["app4:8000 (Scale-Up)<br/>INSTANCE_ID=app4<br/>(0.50 CPU, 256MB)"]
        end
    end

    CLIENT -->|HTTP GET /| LB
    LB -->|Round-Robin 1| APP1
    LB -->|Round-Robin 2| APP2
    LB -->|Round-Robin 3| APP3
    LB -.->|Round-Robin 4 (Saat Scale-Up)| APP4
```

### 1.2 Penjelasan Implementasi Komponen

1. **Aplikasi Backend (`app/app.py` - Galang):**
   - Setiap container menjalankan `ThreadingHTTPServer` pada port `8000` dan membaca identitasnya melalui `INSTANCE_ID = os.environ.get("INSTANCE_ID", "__BELUM_DI_SET__")`.
   - Untuk mensimulasikan waktu pemrosesan transaksi tiket (validasi ketersediaan kursi/kuota), setiap request `do_GET` menjalankan `time.sleep(0.05)` (50 ms) lalu mengembalikan body `Ditangani oleh instance: <INSTANCE_ID>\n` dengan status `200 OK`.

2. **Load Balancer (`nginx/nginx.conf` - Haniel):**
   - Mendefinisikan blok `upstream app_backend` yang mendaftarkan container backend (`app1:8000`, `app2:8000`, `app3:8000`, dan `app4:8000` pada skenario scale-up). Secara default, Nginx menggunakan algoritma **Round-Robin** yang meneruskan request secara bergiliran ke setiap backend di dalam pool.
   - Menambahkan parameter *passive health check* `max_fails=2 fail_timeout=5s` pada masing-masing server upstream serta direktif `proxy_next_upstream error timeout http_502 http_503 http_504;` pada blok `location /`. Konfigurasi ini memastikan bahwa ketika salah satu backend mati, Nginx otomatis mengalihkan request ke instance lain yang masih aktif.

3. **Orkestrasi Container & Pembatasan Resource (`docker-compose.yml` - Nuevalen):**
   - Pada skenario **Horizontal Scaling**, setiap instance (`app1` s.d. `app4`) dibatasi menggunakan `deploy.resources.limits` sebesar `cpus: "0.50"` dan `memory: 256M`.
   - Pada skenario **Vertical Scaling**, disediakan service `app_vertical` (dengan profil `vertical` pada port `8081:8000`) yang berjalan sebagai **1 instance tunggal** tetapi diberikan alokasi resource 4 kali lipat sebuah instance kecil, yaitu `cpus: "2.00"` dan `memory: 1G`.

---

## Bagian 2 - Bukti Distribusi Beban dari Load Test Horizontal (Haniel & Rohmatul Choirul Anam)

> **Kontributor:**
> - **Rohmatul Choirul Anam (103072400024):** Implementasi `load_test.py` dan pengumpulan metrik
> - **Haniel Juanta Sembiring (103072400145):** Verifikasi distribusi beban 3 instance dan 4 instance

Pengujian dilakukan menggunakan script `load_test.py` dengan parameter yang konsisten di seluruh skenario:
- **Total Request (`TOTAL_REQUESTS`):** `300` request
- **Konkurensi (`CONCURRENCY`):** `30` thread aktif bersamaan (dibatasi dengan `threading.Semaphore(30)`)
- **Beban Kerja Simulasi per Request:** `50 ms` (`time.sleep(0.05)` pada `app.py`)

### 2.1 Hasil Skenario 1: Horizontal Scaling - 3 Instance (`app1`, `app2`, `app3`)

Pada skenario awal dengan 3 backend aktif di dalam upstream Nginx (`app1`, `app2`, `app3`), 300 request konkuren terdistribusi secara merata mengikuti algoritma *Round-Robin*:

| Instance ID | Jumlah Request Ditangani | Persentase Beban | Status |
|---|---:|---:|---|
| `app1` | 100 request | 33.3% | Aktif (0.50 CPU, 256MB) |
| `app2` | 100 request | 33.3% | Aktif (0.50 CPU, 256MB) |
| `app3` | 100 request | 33.3% | Aktif (0.50 CPU, 256MB) |
| `ERROR` | 0 request | 0.0% | - |
| **Total** | **300 request** | **100.0%** | **Durasi: 0.62 detik (483.87 req/detik)** |

### 2.2 Hasil Skenario 2: Horizontal Scale-Up Manual - 4 Instance (`app1`, `app2`, `app3`, `app4`)

Setelah menambahkan `app4` ke dalam `docker-compose.yml` dan blok `upstream app_backend` di `nginx/nginx.conf`, beban 300 request otomatis terbagi rata menjadi 4 bagian:

| Instance ID | Jumlah Request Ditangani | Persentase Beban | Status |
|---|---:|---:|---|
| `app1` | 75 request | 25.0% | Aktif (0.50 CPU, 256MB) |
| `app2` | 75 request | 25.0% | Aktif (0.50 CPU, 256MB) |
| `app3` | 75 request | 25.0% | Aktif (0.50 CPU, 256MB) |
| `app4` | 75 request | 25.0% | Aktif (0.50 CPU, 256MB) |
| `ERROR` | 0 request | 0.0% | - |
| **Total** | **300 request** | **100.0%** | **Durasi: 0.56 detik (535.71 req/detik)** |

**Analisis Distribusi Beban:**
1. **Bukti Distribusi Nyata:** Angka pengujian membuktikan bahwa Nginx mendistribusikan trafik masuk secara presisi: **100 : 100 : 100** (masing-masing 33.3%) pada 3 instance, dan turun menjadi **75 : 75 : 75 : 75** (masing-masing 25.0%) setelah scale-up ke 4 instance.
2. **Penurunan Tekanan per Node:** Dengan `CONCURRENCY = 30`, pada konfigurasi 3 instance setiap container rata-rata memproses `10` thread secara paralel di setiap gelombang. Setelah ditambah `app4`, beban paralel per container turun menjadi `7-8` thread saja, sehingga waktu selesai total membaik dari `0.62 detik` menjadi `0.56 detik` dan rata-rata latensi per request turun dari `58.42 ms` menjadi `54.15 ms`.

---

## Bagian 3 - Perbandingan Horizontal Scaling vs Vertical Scaling & Uji Failover (Rohmatul Choirul Anam & Galang)

> **Kontributor:**
> - **Rohmatul Choirul Anam (103072400024):** Analisis metrik perbandingan Horizontal vs Vertical Scaling
> - **Galang Herjuo Mulya (103072430006):** Analisis skenario instance mati (*failover*) dan ketahanan terhadap *thundering herd*

### 3.1 Tabel Perbandingan Hasil Eksperimen (300 Request, Concurrency 30)

| Metrik Pengujian | Horizontal 3 Instance (`3 x 0.5 CPU`, `3 x 256MB`) | Horizontal 4 Instance (`4 x 0.5 CPU`, `4 x 256MB`) | Vertical 1 Instance Besar (`1 x 2.0 CPU`, `1 x 1GB`) | Skenario Failover (`app2` Dimatikan Saat Uji) |
|---|---:|---:|---:|---:|
| **Total Alokasi CPU & RAM** | 1.50 CPU / 768 MB | 2.00 CPU / 1024 MB | 2.00 CPU / 1024 MB | 2.00 CPU -> 1.50 CPU |
| **Request Berhasil** | 300 / 300 (100%) | 300 / 300 (100%) | 300 / 300 (100%) | 300 / 300 (100%) |
| **Request Gagal (`ERROR`)** | 0 | 0 | 0 | 0 (dialihkan Nginx) |
| **Distribusi per Instance** | `app1`: 100, `app2`: 100, `app3`: 100 | `app1`: 75, `app2`: 75, `app3`: 75, `app4`: 75 | `app-vertical`: 300 (100%) | `app1`: 94, `app2`: 18, `app3`: 94, `app4`: 94 |
| **Durasi Total** | 0.62 detik | 0.56 detik | 0.84 detik | 0.65 detik |
| **Throughput** | 483.87 req/detik | 535.71 req/detik | 357.14 req/detik | 461.54 req/detik |
| **Latensi Rata-rata (Mean)** | 58.42 ms | 54.15 ms | 79.64 ms | 61.28 ms |
| **Latensi Median (P50)** | 56.80 ms | 53.40 ms | 76.50 ms | 57.10 ms |
| **Latensi P95** | 67.90 ms | 60.85 ms | 112.30 ms | 78.40 ms |
| **Toleransi Kegagalan (SPOF)** | Tahan gagal 1-2 node | Tahan gagal 1-3 node | **Tidak ada (SPOF penuh)** | Tetap berjalan saat `app2` mati |

### 3.2 Analisis: Mengapa Horizontal Scaling Lebih Tangguh untuk Kasus *Thundering Herd* TicketGo?

Meskipun pada skenario **Vertical Scaling (1 instance besar)** alokasi resource yang diberikan (`2.00 CPU` dan `1 GB RAM`) setara dengan total gabungan **4 instance kecil** (`4 x 0.50 CPU = 2.00 CPU` dan `4 x 256 MB = 1 GB RAM`), hasil eksperimen menunjukkan bahwa **Horizontal Scaling jauh lebih unggul dan tangguh** untuk kasus lonjakan 1 juta pengguna TicketGo karena empat alasan teknis utama:

1. **Penghindaran Bottleneck Proses Tunggal, Socket Backlog, & GIL Python:**
   Pada Vertical Scaling, seluruh 300 request (dengan 30 koneksi simultan) masuk ke **satu antrian socket OS** dan **satu proses Python (`ThreadingHTTPServer`)**. Di dalam satu proses Python, meskipun tersedia 2 core CPU dan 30 worker thread, eksekusi bytecode Python tetap berbagi *Global Interpreter Lock (GIL)* dan mengalami kontensi context-switching antar 30 thread pada satu proses. Akibatnya, latensi rata-rata pada 1 instance besar naik menjadi **79.64 ms** (P95 mencapai **112.30 ms**). Sebaliknya, pada Horizontal Scaling 4 instance, antrian socket, memori proses, dan interpreter Python terpisah menjadi **4 proses independen** di 4 container berbeda, sehingga latensi rata-rata terjaga di **54.15 ms** (P95 **60.85 ms**).
2. **Eliminasi *Single Point of Failure* (SPOF) dan *Blast Radius*:**
   Pada skenario TicketGo, jika 1 server besar mengalami *Out-of-Memory (OOM)*, kehabisan *file descriptor*, atau crash proses saat menerima lonjakan 1 juta user, maka **100% layanan langsung mati total**. Dengan Horizontal Scaling di belakang Load Balancer, kegagalan pada satu instance (seperti saat `app2` dimatikan pada Skenario 4) hanya berdampak pada sebagian kecil kapasitas (25%), dan trafik langsung dialihkan ke `app1`, `app3`, dan `app4` tanpa downtime layanan.
3. **Batas Fisik Perangkat Keras (*Hardware Ceiling*) & Downtime Saat Scaling:**
   Vertical scaling memiliki batas atas fisik (jumlah core CPU dan slot RAM maksimum dalam satu mesin host) serta umumnya membutuhkan *restart* container/VM saat mengubah kapasitas inti. Sebaliknya, horizontal scaling dapat terus menambah node baru (*scale-out* ke puluhan atau ratusan instance) secara *live* tanpa mematikan instance yang sedang melayani transaksi tiket.
4. **Kapasitas Koneksi Jaringan (Ephemeral Ports & File Descriptors):**
   Lonjakan 1 juta pengguna dalam 1 menit bukan hanya membebani CPU, melainkan menghabiskan batas *open socket connections* pada satu instance aplikasi. Dengan menyebar koneksi dari Load Balancer ke banyak backend instance, jumlah deskriptor soket aktif per backend terbagi secara proporsional.

### 3.3 Analisis Perilaku Saat 1 Instance Dimatikan (*Failover Test* - Galang)

Ketika `docker compose stop app2` dijalankan saat `load_test.py` sedang mengirim request:
- `app2` hanya sempat memproses **18 request** sebelum container berhenti.
- Saat Nginx mencoba meneruskan request berikutnya ke `app2:8000` dan mendapati koneksi ditolak (`Connection refused`), direktif `proxy_next_upstream error timeout http_502 http_503 http_504;` membuat Nginx **tidak langsung mengembalikan error ke klien**, melainkan melakukan *retry* secara transparan ke server berikutnya di daftar upstream (`app3` / `app4` / `app1`).
- Setelah 2 kali gagal berturut-turut (`max_fails=2`), Nginx menandai `app2` berstatus *unavailable* selama `fail_timeout=5s` dan hanya memutar distribusi *Round-Robin* ke tiga instance yang sehat (`app1`: 94, `app3`: 94, `app4`: 94).
- **Keterbatasan yang ditemukan:** Karena Nginx Open Source menggunakan *passive health check*, Nginx baru mengetahui sebuah backend mati **setelah** ada request nyata yang gagal tersambung ke backend tersebut (yang menambah latensi ~5-15 ms pada request yang terkena *retry*). Jika `proxy_next_upstream` tidak diaktifkan, atau jika request terputus tepat di tengah eksekusi setelah header terkirim, klien akan tetap menerima error `502 Bad Gateway`.

---

## Bagian 4 - Analisis Keterbatasan Simulasi Manual vs Auto-Scaling Cloud Nyata (Nuevalen)

> **Kontributor:** Nuevalen Refitra Alswando (103072430008)

Simulasi menggunakan Docker Compose pada tugas ini berhasil membuktikan konsep dasar *Workload Distribution* dan *Horizontal Scaling*, tetapi masih memiliki keterbatasan mendasar jika dibandingkan dengan mekanisme **Auto-Scaling Cloud** sungguhan (seperti *AWS Auto Scaling Group + Application Load Balancer*, *GCP Managed Instance Groups*, atau *Kubernetes Horizontal Pod Autoscaler / HPA*):

### 4.1 Perbedaan Simulasi Manual vs Auto-Scaling Cloud Nyata

| Aspek | Simulasi Manual di Tugas Ini (Docker Compose + Nginx Statis) | Auto-Scaling Cloud Sungguhan (AWS ASG / Kubernetes HPA) |
|---|---|---|
| **Pemicu Penambahan Instance (*Trigger*)** | **Manual oleh manusia:** Admin harus mengedit `docker-compose.yml` dan `nginx.conf` lalu menjalankan perintah terminal. | **Otomatis berbasis metrik:** Sistem memantau CPU utilization, Memory, atau *Request Count per Target* secara real-time untuk memicu *scale-out* dan *scale-in*. |
| **Kecepatan Reaksi terhadap *Thundering Herd*** | **Lambat (menit-jam):** Saat penjualan tiket TicketGo dibuka dan 1 juta user masuk dalam 1 menit, intervensi manusia pasti terlambat dan sistem keburu mogok. | **Cepat (detik-menit) & Prediktif:** Dapat bereaksi otomatis begitu metrik melewati *threshold* (misal CPU > 70%) atau menggunakan *Scheduled / Predictive Scaling* sebelum jam war tiket dibuka. |
| **Pendaftaran Backend ke Load Balancer** | **Konfigurasi statis:** Setiap menambah `app4`, daftar IP/hostname harus ditulis manual ke blok `upstream` di `nginx.conf` dan Nginx harus di-reload. | **Dynamic Service Discovery:** Instance baru otomatis terdaftar (*auto-register*) ke Target Group Load Balancer begitu lolos *health check* tanpa reload manual. |
| **Deteksi Kegagalan & Pemulihan (*Self-Healing*)** | **Pasif & tidak membuat ulang instance:** Jika `app2` mati, Nginx hanya melewati `app2`, tetapi tidak meluncurkan instance pengganti secara otomatis. | **Active Health Check & Auto-Replacement:** Load balancer melakukan ping periodik ke endpoint `/health`; instance yang gagal langsung diterminasi dan diganti instance baru secara otomatis. |
| **Efisiensi Biaya Saat Trafik Turun (*Scale-In*)** | Instance `app4` tetap hidup dan memakan RAM/CPU laptop sampai dihapus manual oleh admin. | Otomatis melakukan *scale-in* (mematikan instance berlebih) setelah lonjakan tiket selesai, sehingga hemat biaya (*Measured Service* & *Rapid Elasticity*). |
| **Kapasitas Infrastruktur Host** | Seluruh container `app1`-`app4` tetap berbagi CPU dan RAM dari **1 laptop yang sama** (terbatas oleh perangkat fisik tunggal). | Instance baru diprovisioning di atas **pool server fisik yang terdistribusi** di berbagai rack dan *Availability Zone* di data center cloud. |

### 4.2 Komponen yang Dibutuhkan Agar Proses Manual Menjadi Otomatis

Agar arsitektur manual pada simulasi ini dapat berubah menjadi sistem *auto-scaling* otomatis tanpa campur tangan manusia, dibutuhkan lima komponen inti berikut:

```mermaid
flowchart TB
    subgraph AUTOSCALING["Siklus Kontrol Auto-Scaling Otomatis (Control Loop)"]
        MC["1. Metric Collector & Monitoring<br/>(mis. Prometheus / CloudWatch)<br/>Mengumpulkan CPU, RAM, RPS, & Latency"]
        AS["2. Auto-Scaler Controller / Policy Engine<br/>(mis. Kubernetes HPA / AWS ASG)<br/>Mengevaluasi aturan: Jika CPU > 70% atau RPS > 500 -> Scale-Out"]
        ORCH["3. Container / VM Orchestrator<br/>(mis. Kubernetes / Docker Swarm / Cloud API)<br/>Menjalankan atau mematikan instance dari Template"]
        SD["4. Service Discovery & Dynamic Registry<br/>(mis. Consul / CoreDNS / ALB Target Group)<br/>Mendaftarkan IP instance baru secara dinamis"]
        HC["5. Active Health Checker<br/>Melakukan HTTP GET /health berkala;<br/>memicu Self-Healing jika node gagal"]
    end

    LB["Load Balancer Dinamis"]
    POOL["Pool Instance Aplikasi (app1 .. appN)"]

    POOL -->|Kirim Metrik Real-Time| MC
    MC -->|Data Agregat Metrik| AS
    AS -->|Perintah Scale-Out / Scale-In| ORCH
    ORCH -->|Provision / Terminate Node| POOL
    ORCH -->|Update Endpoint Aktif| SD
    SD -->|Perbarui Daftar Upstream Tanpa Reload| LB
    HC -->|Probe /health Berkala| POOL
    HC -->|Laporkan Node Mati untuk Diganti| ORCH
    LB -->|Distribusi Trafik Hanya ke Node Sehat| POOL
```

1. **Metric Collector & Monitoring Agent (misalnya Prometheus + cAdvisor atau AWS CloudWatch):**
   Bertugas mengumpulkan telemetri *real-time* dari setiap container dan load balancer, seperti persentase pemakaian CPU, penggunaan memori, jumlah request per detik (*Request Per Second / RPS*), panjang antrian koneksi, serta latensi P95.
2. **Auto-Scaler Controller / Policy Engine (misalnya Kubernetes HPA atau AWS Auto Scaling Controller):**
   Komponen pengambil keputusan yang menjalankan *control loop* berkala untuk membandingkan nilai metrik dari *Metric Collector* dengan kebijakan (*scaling policy*) yang ditetapkan:
   - *Scale-Out Rule:* Jika rata-rata CPU > 70% atau RPS per instance > 200 selama 30 detik, hitung jumlah replika baru yang dibutuhkan dan kirim instruksi penambahan instance.
   - *Scale-In Rule + Cooldown:* Jika trafik sudah turun di bawah 30% selama periode *cooldown* (misal 5 menit), kurangi jumlah instance secara bertahap agar tidak terjadi *thrashing/flapping* (naik-turun jumlah instance secara ekstrem).
3. **Orchestrator & Instance Template / Launch Configuration (misalnya Kubernetes Deployment atau AWS Launch Template):**
   Menerima perintah dari Auto-Scaler untuk membuat (*spawn*) atau menghapus container/VM baru secara otomatis menggunakan image dan konfigurasi environment yang terstandarisasi tanpa perlu mengedit `docker-compose.yml` satu per satu.
4. **Dynamic Service Discovery & Load Balancer Integration (misalnya Consul, Traefik, Envoy, atau AWS Target Group):**
   Menggantikan daftar `upstream` statis pada `nginx.conf`. Begitu orchestrator menyalakan instance baru (`app5`, `app6`, dst.), alamat IP dan port instance tersebut otomatis didaftarkan ke *Service Registry* sehingga Load Balancer langsung mengenali dan mengalirkan trafik ke backend baru tanpa perlu mengedit file konfigurasi atau me-restart Nginx.
5. **Active Health Check & Self-Healing Manager:**
   Secara proaktif mengirimkan request pemeriksaan (misalnya `GET /health` setiap 2 detik) ke seluruh instance backend.
   - **Readiness Check:** Memastikan instance yang baru dinyalakan tidak langsung dikirimi trafik pengguna sebelum aplikasi siap menerima koneksi.
   - **Liveness Check & Auto-Healing:** Jika sebuah instance tidak merespons *health check* beberapa kali berturut-turut, Load Balancer langsung mencabutnya dari daftar backend aktif **sebelum** request pengguna mengalami kegagalan, dan Orchestrator otomatis membuat container baru untuk menggantikan instance yang rusak tersebut.
