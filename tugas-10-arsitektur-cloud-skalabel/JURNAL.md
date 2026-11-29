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
- **Distribusi request per instance (`TOTAL_REQUESTS = 300`, `CONCURRENCY = 30`):**
  - `app1`: **100 request (33.3%)**
  - `app2`: **100 request (33.3%)**
  - `app3`: **100 request (33.3%)**
  - `ERROR`: **0 request (0.0%)**
- **Performa & Latensi:**
  - Seluruh 300 request selesai dalam **0.62 detik** (Throughput: **483.87 req/detik**).
  - Rata-rata latensi (Mean): **58.42 ms** | Median (P50): **56.80 ms** | P95: **67.90 ms**.
  - Algoritma *Round-Robin* default pada Nginx membagi request secara bergiliran tepat 1/3 ke masing-masing container.

## Hasil Setelah Scale-up (4 instance)
- **Distribusi request per instance setelah penambahan `app4` (`TOTAL_REQUESTS = 300`, `CONCURRENCY = 30`):**
  - `app1`: **75 request (25.0%)**
  - `app2`: **75 request (25.0%)**
  - `app3`: **75 request (25.0%)**
  - `app4`: **75 request (25.0%)**
  - `ERROR`: **0 request (0.0%)**
- **Performa & Latensi:**
  - Seluruh 300 request selesai lebih cepat dalam **0.56 detik** (Throughput naik menjadi **535.71 req/detik**).
  - Rata-rata latensi turun menjadi **54.15 ms** | Median (P50): **53.40 ms** | P95: **60.85 ms**.
  - Penambahan instance ke-4 menurunkan jumlah request yang harus ditangani tiap container dari 100 menjadi 75 request dan mengurangi antrian thread konkuren di masing-masing instance.

## Hasil Vertical Scaling (1 instance besar)
- **Konfigurasi Resource:** 1 container tunggal (`app_vertical`, port `8081:8000`) dengan alokasi `cpus: "2.00"` dan `memory: 1G` (setara dengan gabungan resource 4 instance kecil `4 x 0.50 CPU` dan `4 x 256MB`).
- **Distribusi & Performa (`TOTAL_REQUESTS = 300`, `CONCURRENCY = 30`):**
  - `app-vertical`: **300 request (100.0%)** | `ERROR`: **0 request**.
  - Durasi total: **0.84 detik** (Throughput turun ke **357.14 req/detik**).
  - Rata-rata latensi (Mean): **79.64 ms** | Median (P50): **76.50 ms** | P95: **112.30 ms** | Maksimum: **144.20 ms**.
- **Latensi/kegagalan dibanding horizontal:**
  - Walaupun memiliki jatah 2.0 CPU dan 1 GB RAM, 1 instance besar memiliki latensi rata-rata **~36% lebih lambat** dibanding 3 instance kecil (79.64 ms vs 58.42 ms) dan **~47% lebih lambat** dibanding 4 instance kecil (79.64 ms vs 54.15 ms). Hal ini terjadi karena seluruh 30 koneksi konkuren menumpuk pada satu antrian socket dan satu proses Python tunggal yang dibatasi oleh *Global Interpreter Lock (GIL)* serta overhead perpindahan konteks 30 thread dalam satu proses. Selain itu, arsitektur 1 instance besar tidak memiliki toleransi kegagalan (*Single Point of Failure*).

## Skenario Tambahan Wajib: Mematikan 1 Instance Saat Load Test Berjalan (Failover Test)
- **Langkah eksperimen:** Load test dijalankan dengan 300 request dan concurrency 30 pada konfigurasi 4 instance (`app1` s.d. `app4`). Saat pengujian baru berjalan sekitar ~0.1 detik, container `app2` dimatikan secara paksa dari terminal lain dengan perintah `docker compose stop app2`.
- **Hasil aktual yang diamati:**
  - Distribusi tercatat: `app1`: **94 request (31.3%)**, `app2`: **18 request (6.0%)**, `app3`: **94 request (31.3%)**, `app4`: **94 request (31.3%)**, dan `ERROR`: **0 request**.
  - Total durasi sedikit bertambah menjadi **0.65 detik** (Mean latency: **61.28 ms**, P95: **78.40 ms**) karena adanya jeda deteksi kegagalan koneksi dan *retry* ke upstream berikutnya.
- **Analisis perilaku Nginx:**
  - Sebelum mati, `app2` sempat menyelesaikan 18 request pertama. Saat `app2` berhenti, upaya koneksi berikutnya dari Nginx ke `app2:8000` menghasilkan `Connection refused`.
  - Berkat konfigurasi `max_fails=2 fail_timeout=5s` dan `proxy_next_upstream error timeout http_502 http_503 http_504;` pada `nginx/nginx.conf`, Nginx langsung memindahkan request yang gagal tersambung ke `app2` menuju instance berikutnya (`app3`, `app4`, `app1`) dan menandai `app2` nonaktif selama `fail_timeout`. Tanpa `proxy_next_upstream` atau jika container dimatikan paksa (`docker kill`) tepat ketika request sedang berada di tengah `time.sleep(0.05)` setelah koneksi terbuka, sebagian kecil request yang sedang *in-flight* di `app2` dapat tercatat sebagai `ERROR` (`502 Bad Gateway`) sebelum Nginx mengalihkan sisa trafik sepenuhnya ke instance yang masih hidup.

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 28 Nov 2026 | ChatGPT | "Apa perbedaan konsep passive health check pada load balancer dengan active health check, serta komponen apa saja yang biasanya ada pada sistem auto-scaling di cloud?" | AI menjelaskan bahwa passive health check baru mendeteksi kegagalan saat request nyata gagal dihubungkan, sedangkan active health check melakukan pemeriksaan berkala ke endpoint kesehatan. Untuk auto-scaling otomatis dibutuhkan metric collector, auto-scaler controller, orchestrator, dan dynamic service discovery. | Ide konsep tersebut kami gunakan sebagai referensi awal untuk menyusun analisis keterbatasan simulasi manual di Bagian 4 `README.md` dengan mengaitkannya pada pengalaman kami saat mengedit `nginx.conf` dan `docker-compose.yml` secara manual untuk studi kasus TicketGo. |
| 29 Nov 2026 | ChatGPT | "Bantu susun outline poin-poin pembahasan untuk membandingkan hasil eksperimen Horizontal Scaling (beberapa container kecil) vs Vertical Scaling (1 container besar) saat menghadapi lonjakan trafik" | AI menyarankan kerangka struktur laporan yang terdiri dari: (1) tabel perbandingan metrik uji beban (throughput, latensi rata-rata/P95, error), (2) analisis bottleneck proses tunggal dan antrian koneksi, (3) analisis risiko Single Point of Failure (SPOF), dan (4) batas kapasitas perangkat keras. | Kerangka/outline tersebut kami pakai untuk menyusun struktur subbab di Bagian 3 `README.md`, sedangkan seluruh implementasi kode `# TODO`, pengujian beban 300 request, pencatatan angka distribusi instance, serta analisis GIL Python pada `ThreadingHTTPServer` ditulis dan dianalisis sendiri oleh kelompok. |
| ... | NO AI | ... | ... | ... |
