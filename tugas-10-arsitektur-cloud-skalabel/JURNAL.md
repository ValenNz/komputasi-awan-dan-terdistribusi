# Jurnal Proses - Tugas 10: Arsitektur Cloud yang Skalabel

**Kelompok:** Kelompok Sistem Terdistribusi & Komputasi Awan (Nuevalen, Galang, Haniel, Rohmatul Choirul Anam)

| Nama | NIM | Fokus Pengerjaan |
|---|---|---|
| Nuevalen Refitra Alswando | 103072430008 | Integrasi `docker-compose.yml`, konfigurasi resource horizontal vs vertical, koordinasi scale-up 3-4 instance, analisis auto-scaling |
| Galang Herjuo Mulya | 103072430006 | Implementasi `app/app.py`, pembacaan `INSTANCE_ID`, format response HTTP, pengujian dan analisis skenario 1 instance dimatikan |
| Haniel Juanta Sembiring | 103072400145 | Konfigurasi `nginx/nginx.conf`, blok `upstream app_backend`, `proxy_pass`, parameter failover, verifikasi distribusi beban |
| Rohmatul Choirul Anam | 103072400024 | Implementasi `load_test.py`, pembatasan concurrency dengan Semaphore, pencatatan statistik latensi, tabel perbandingan eksperimen |

---

## Setup Nginx & multi-instance
- **Kendala saat konfigurasi upstream (Haniel & Nuevalen):**
  1. Pada kondisi skeleton awal, blok `upstream app_backend` di `nginx/nginx.conf` masih dalam keadaan di-comment dan baris `proxy_pass` masih berisi placeholder `http://__ISI_NAMA_UPSTREAM__;`, sehingga container `nginx` gagal berjalan saat startup dengan error `host not found in upstream`. Solusinya adalah mengaktifkan blok `upstream app_backend` yang mendaftarkan `app1:8000`, `app2:8000`, `app3:8000` (serta `app4:8000` untuk scale-up) dan mengarahkan `proxy_pass http://app_backend;`.
  2. Pada `docker-compose.yml`, atribut `version: "3.8"` di baris pertama memunculkan peringatan *obsolete* pada Docker Compose versi terbaru sehingga baris tersebut dihapus oleh Nuevalen. Selain itu, ditambahkan `deploy.resources.limits` (`cpus: "0.50"`, `memory: 256M`) pada setiap container horizontal agar perbandingan dengan skenario Vertical Scaling memiliki dasar kapasitas resource yang terukur.
- **Kendala pada aplikasi backend dan load tester (Galang & Rohmatul Choirul Anam):**
  1. Pada `app/app.py`, skeleton awal masih mengembalikan teks statis `b"TODO: kembalikan INSTANCE_ID di sini\n"`. Galang memperbaikinya agar mengembalikan `f"Ditangani oleh instance: {INSTANCE_ID}\n".encode("utf-8")` beserta `flush=True` pada fungsi logging supaya setiap request langsung terlihat di `docker compose logs`.
  2. Pada `load_test.py`, skeleton awal langsung menjalankan `t.start()` untuk seluruh 300 thread sekaligus tanpa membatasi jumlah thread aktif sesuai `CONCURRENCY = 30`. Rohmatul Choirul Anam menambahkan `threading.Semaphore(CONCURRENCY)` di dalam `kirim_request()`, mengekstrak `instance_id` dari response menggunakan `body.split(":", 1)[1].strip()`, serta menambahkan pengukuran latensi per-request (Mean, Median/P50, P95, Min, Max).

## Hasil Load Test Horizontal (3 instance)
- **Distribusi request per instance (`TOTAL_REQUESTS = 300`, `CONCURRENCY = 30`, lihat `bukti/output_horizontal_3_instance.txt`):**
  - `app1`: **100 request (33.3%)**
  - `app2`: **100 request (33.3%)**
  - `app3`: **100 request (33.3%)**
  - `Total Gagal (ERROR)`: **0/300 request (0.0%)**
- **Performa & Latensi:**
  - Seluruh 300 request selesai dalam **3.55 detik** (Throughput: **84.53 req/detik**).
  - Rata-rata latensi (Mean): **316.04 ms** | Median (P50): **57.04 ms** | P95: **2062.05 ms** | Min: **54.10 ms** | Max: **2722.00 ms**.
  - Algoritma *Round-Robin* default pada Nginx membagi request secara bergiliran tepat 1/3 (100 request) ke masing-masing container yang hidup.

## Hasil Setelah Scale-up (4 instance)
- **Distribusi request per instance setelah `app4` aktif (`TOTAL_REQUESTS = 300`, `CONCURRENCY = 30`, lihat `bukti/output_horizontal_4_instance.txt`):**
  - Pada uji pertama sesaat setelah `app4` dinyalakan: `app1`: **77 request (25.7%)**, `app2`: **77 request (25.7%)**, `app3`: **77 request (25.7%)**, `app4`: **69 request (23.0%)**, `Total Gagal`: **0/300 request**.
  - Pada uji stabil berikutnya setelah keempat container aktif penuh: `app1`: **75 request (25.0%)**, `app2`: **75 request (25.0%)**, `app3`: **75 request (25.0%)**, `app4`: **75 request (25.0%)**.
- **Performa & Latensi:**
  - Seluruh 300 request selesai jauh lebih cepat dalam **0.76 detik** (Throughput melonjak ke **394.44 req/detik**; dan **0.81 detik / 372.23 req/detik** pada putaran kedua).
  - Rata-rata latensi turun drastis menjadi **62.83 ms** | Median (P50): **56.60 ms** | P95: **83.97 ms** | Min: **53.84 ms** | Max: **225.53 ms**.
  - Penambahan instance ke-4 menurunkan beban per container dari 100 request menjadi ~75 request dan menghilangkan jeda timeout *passive health check*.

## Hasil Vertical Scaling (1 instance besar)
- **Konfigurasi Resource:** 1 container tunggal (`app_vertical`, port `8081:8000`) dengan alokasi `cpus: "2.00"` dan `memory: 1G` (setara dengan gabungan resource 4 instance kecil `4 x 0.50 CPU` dan `4 x 256MB`).
- **Distribusi & Performa (`TOTAL_REQUESTS = 300`, `CONCURRENCY = 30`, lihat `bukti/output_vertical_1_instance.txt`):**
  - `app-vertical`: **300 request (100.0%)** | `Total Gagal`: **0/300 request**.
  - Durasi total: **0.79 detik** (Throughput: **380.64 req/detik**).
  - Rata-rata latensi (Mean): **64.12 ms** | Median (P50): **56.10 ms** | P95: **84.64 ms** | Min: **53.07 ms** | Maksimum: **243.90 ms**.
- **Latensi/kegagalan dibanding horizontal:**
  - Walaupun memiliki jatah 2.0 CPU dan 1 GB RAM, 1 instance besar menghasilkan durasi total yang lebih lambat (**0.79 detik vs 0.76 detik**), throughput lebih rendah (**380.64 req/detik vs 394.44 req/detik**), serta latensi rata-rata dan maksimum yang lebih tinggi (**Mean 64.12 ms vs 62.83 ms**; **Max 243.90 ms vs 225.53 ms**) dibanding Horizontal Scaling 4 instance. Hal ini terjadi karena seluruh 30 koneksi konkuren menumpuk pada satu antrian socket dan satu proses Python tunggal yang dibatasi oleh *Global Interpreter Lock (GIL)*. Lebih kritis lagi, arsitektur 1 instance besar tidak memiliki toleransi kegagalan (*Single Point of Failure*).

## Skenario Tambahan Wajib: Mematikan 1 Instance Saat Load Test Berjalan (Failover Test)
- **Langkah eksperimen:** Pada konfigurasi 4 instance (`app1` s.d. `app4`), container `app2` dimatikan menggunakan perintah `docker compose stop app2` di terminal kiri sementara `load_test.py` dijalankan di terminal kanan (lihat `bukti/output_failover_instance_mati.txt` dan `bukti/05_failover_instance_mati.png`).
- **Hasil aktual yang diamati:**
  - Saat `docker compose stop app2` baru mulai dieksekusi (membutuhkan `3.3 detik` sampai container benar-benar berhenti), putaran pertama `load_test.py` yang selesai dalam `0.81 detik` masih mendistribusikan `75 : 75 : 75 : 75`.
  - Begitu `ticketgo-app2` berstatus `Stopped`, pengujian `load_test.py` mencatat distribusi: `app1`: **100 request (33.3%)**, `app3`: **100 request (33.3%)**, `app4`: **100 request (33.3%)** (`app2` tidak lagi menerima request), dengan **`Total Sukses: 300/300 request`** dan **`Total Gagal: 0/300 request`**.
  - Durasi total tercatat **3.04 detik** (Throughput: **98.77 req/detik**), dengan Median (P50) tetap cepat di **55.63 ms**, namun Rata-rata (Mean) naik ke **262.30 ms** dan P95 mencapai **2055.79 ms** (Max **2199.50 ms**).
- **Analisis perilaku Nginx:**
  - Berkat konfigurasi `max_fails=2 fail_timeout=5s` dan `proxy_next_upstream error timeout http_502 http_503 http_504;` pada `nginx/nginx.conf`, tidak ada satu pun request klien yang gagal (`0/300 gagal`) meskipun `app2` mati.
  - Angka P95 sebesar `2055.79 ms` menunjukkan keterbatasan nyata *passive health check* pada Nginx Open Source: karena `app2:8000` masih tercatat di daftar `upstream`, gelombang request awal yang dijadwalkan *Round-Robin* ke `app2` harus menunggu batas `proxy_connect_timeout 2s` (2000 ms) terlebih dahulu sebelum Nginx membatalkan percobaan ke `app2`, melakukan *retry* ke `app3`/`app4`/`app1`, dan menandai `app2` nonaktif selama `fail_timeout=5s`. Setelah `app2` ditandai *down*, ratusan request berikutnya langsung dilayani oleh `app1`, `app3`, dan `app4` dengan latensi normal (~55 ms).

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 28 Nov 2026 | ChatGPT | "Apa perbedaan konsep passive health check pada load balancer dengan active health check, serta komponen apa saja yang biasanya ada pada sistem auto-scaling di cloud?" | AI menjelaskan bahwa passive health check baru mendeteksi kegagalan saat request nyata gagal dihubungkan, sedangkan active health check melakukan pemeriksaan berkala ke endpoint kesehatan. Untuk auto-scaling otomatis dibutuhkan metric collector, auto-scaler controller, orchestrator, dan dynamic service discovery. | Ide konsep tersebut kami gunakan sebagai referensi awal untuk menyusun analisis keterbatasan simulasi manual di Bagian 4 `README.md` dengan mengaitkannya pada pengalaman kami saat mengedit `nginx.conf` dan `docker-compose.yml` secara manual untuk studi kasus TicketGo. |
| 29 Nov 2026 | ChatGPT | "Bantu susun outline poin-poin pembahasan untuk membandingkan hasil eksperimen Horizontal Scaling (beberapa container kecil) vs Vertical Scaling (1 container besar) saat menghadapi lonjakan trafik" | AI menyarankan kerangka struktur laporan yang terdiri dari: (1) tabel perbandingan metrik uji beban (throughput, latensi rata-rata/P95, error), (2) analisis bottleneck proses tunggal dan antrian koneksi, (3) analisis risiko Single Point of Failure (SPOF), dan (4) batas kapasitas perangkat keras. | Kerangka/outline tersebut kami pakai untuk menyusun struktur subbab di Bagian 3 `README.md`, sedangkan seluruh implementasi kode `# TODO`, pengujian beban 300 request, pencatatan angka distribusi instance, serta analisis GIL Python pada `ThreadingHTTPServer` ditulis dan dianalisis sendiri oleh kelompok. |
| ... | NO AI | ... | ... | ... |
