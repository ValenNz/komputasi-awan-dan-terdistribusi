# Jurnal Proses - Tugas 13

Kelompok: Sistem Terdistribusi & Komputasi Awan
Anggota:
- Nuevalen Refitra Alswando (103072430008)
- Galang Herjuo Mulya (103072430006)
- Haniel Juanta Sembiring (103072400145)
- Rohmatul Choirul Anam (103072400024)

## Proses audit

### Yang langsung ketemu di awal
Waktu baca `app/bad_app.py` masing-masing sebelum diskusi, beberapa pelanggaran langsung kelihatan jelas:
- Baris 12 ada `import requests`, tapi di folder `app/` sama sekali belum ada `requirements.txt` atau daftar versi paketnya (dicatat Galang).
- Baris 14 dan 15, `DATABASE_URL` (ada password `SuperSecret123`) sama `PAYMENT_API_KEY` (`sk_live_...`) ditulis langsung di dalam kode (dicatat Haniel).
- Baris 17, `LOG_PATH = "/Users/developer-a/foodgo/logs/app.log"` jelas path macOS punya satu laptop doang. Pas dicoba jalanin di Windows sudah ketebak bakal error.

### Yang baru ketemu pas diskusi ulang & baca baris per baris
Setelah dicek bareng lagi dari atas sampai bawah, ternyata masih ada yang sempat kelewat di awal:
- Di baris 23, URL `"https://api.paymentgateway.example.com/v1/notify"` di dalam fungsi `kirim_notifikasi_pembayaran` juga hardcoded. Awalnya cuma fokus ke variabel besar di atas file, jadi yang di dalam fungsi sempat tidak kehitung.
- Baris 36 (`print(f"Menghubungkan ke database: {DATABASE_URL}")`) ternyata nge-print password database mentah-mentah ke terminal. Jadi walau nanti dipindah ke env var, di `fixed_app.py` passwordnya tetap perlu disamarkan biar tidak bocor ke log.
- Baris 22, `requests.post(...)` belum dikasih `timeout`. Kalau server payment gateway lagi lambat, request bisa ngegantung lama.
- Nuevalen juga ngingetin kalau config yang nempel di kode itu nyambung ke Factor I (Codebase): kalau begini bentuknya, kode tidak bisa dipakai bareng buat `development`, `staging`, sama `production` tanpa edit file atau bikin branch beda.

## Proses perbaikan

Catatan beberapa kendala waktu nyoba `bad_app.py` dan bikin `fixed_app.py`:
- **Uji `bad_app.py` di `venv` baru:** Pas dicoba jalanin di `venv_clean` (belum install apa-apa), langsung kena `ModuleNotFoundError: No module named 'requests'`. Begitu `requests` di-install, error lagi di baris 31 kena `FileNotFoundError` karena folder `/Users/developer-a/foodgo/logs/app.log` tidak ada di Windows. Dua error ini kami simpan jadi screenshot bukti kondisi awal (`bukti/01_before_bad_app_error.png`).
- **Command `python` di Windows:** Di PowerShell laptop pengujian, perintah `python` tidak kebaca karena Python 3.12.9 terpasang lewat launcher `py`. Jadi pembuatan venv pakai `py -m venv venv` dan eksekusinya lewat `.\venv\Scripts\python.exe`.
- **Sempat bingung pakai `python-dotenv` atau tidak:** Awalnya kepikiran tambah `python-dotenv` di `requirements.txt` biar gampang baca `.env`. Tapi setelah dicek lagi, di server/container env var biasanya sudah langsung diset lewat OS, jadi kami biarkan `requirements.txt` fokus ke `requests` + dependensi bawaannya saja (`certifi`, `charset-normalizer`, `idna`, `urllib3`). Buat baca `.env` lokal opsional, cukup bikin fungsi kecil `load_local_env_file()` pakai stdlib Python yang tidak menimpa env var OS (`setdefault`).
- **Urusan `LOG_PATH`:** Daripada ganti ke path Windows baru (yang nanti malah error di Linux/Mac), default log di `fixed_app.py` diarahkan ke `stdout` pakai modul `logging`. Kalau memang butuh simpan ke file, baru pakai env var opsional `LOG_PATH` yang otomatis bikin foldernya lewat `pathlib.Path`.
- **Cek silang antar anggota:** Setelah `fixed_app.py` jalan di mode `development` dan `staging` (termasuk tes error fail-fast saat env var kosong), kami cek bareng lagi: Nuevalen ngecek `requirements.txt` cocok dengan `pip freeze`, Galang cek temuan Factor III dan penjelasan env var di `AUDIT-TEMPLATE.md`, Haniel cek `.env.example` dan `.gitignore`, lalu Anam cek `git diff -- bad_app.py` biar yakin `bad_app.py` tidak kesentuh sama sekali.

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline, bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 20 Des 2026 | ChatGPT | "Jelaskan secara singkat beda Factor I (Codebase), Factor II (Dependencies), dan Factor III (Config) di Twelve-Factor App biar gampang dipakai buat checklist audit." | Menjelaskan ringkas prinsip 1 codebase untuk banyak deploy, deklarasi + isolasi paket dengan versi terkunci, dan pemisahan config ke environment variable. | Dipakai sebagai patokan checklist awal saja. Semua temuan baris di `bad_app.py`, kode `fixed_app.py`, isi `requirements.txt`, dan uji di `venv` dikerjakan dan dites sendiri di laptop. |
| 20 Des 2026 | ChatGPT | "Kasih poin-poin outline saja kenapa config di env var lebih bagus daripada hardcoded di kode, tanpa tulis paragrafnya." | Memberi poin kerangka: keamanan repo publik, pemisahan dev/staging/prod, portabilitas beda OS, dan rotasi password/API key. | Poin kerangka itu dikembangkan sendiri di `AUDIT-TEMPLATE.md` dengan contoh skenario gagal yang langsung dihubungkan ke hasil error `bad_app.py` waktu dites. |
