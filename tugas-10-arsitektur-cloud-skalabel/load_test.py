"""
Tugas 10 - Load Test Sederhana

Mengirim banyak request konkuren ke Load Balancer (http://localhost:8080)
dan menghitung berapa kali masing-masing instance app menangani request,
untuk membuktikan distribusi beban.
"""

import sys
import urllib.request
import threading
import time
import statistics
from collections import Counter

TARGET_URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8080/"
TOTAL_REQUESTS = int(sys.argv[2]) if len(sys.argv) > 2 else 300
CONCURRENCY = int(sys.argv[3]) if len(sys.argv) > 3 else 30

hasil = Counter()
latencies_ms = []
lock = threading.Lock()
semaphore = threading.Semaphore(CONCURRENCY)


def kirim_request():
    # TODO 1: lakukan GET request ke TARGET_URL, baca body response
    # (yang berisi INSTANCE_ID dari app/app.py), lalu update `hasil`
    # (Counter) dengan lock supaya thread-safe.
    with semaphore:
        req_start = time.perf_counter()
        try:
            with urllib.request.urlopen(TARGET_URL, timeout=5) as resp:
                body = resp.read().decode("utf-8").strip()
                elapsed_ms = (time.perf_counter() - req_start) * 1000.0
                # TODO 2: ekstrak instance_id dari `body` sesuai format response
                # yang kalian buat di app.py, lalu:
                # with lock:
                #     hasil[instance_id] += 1
                if ":" in body:
                    instance_id = body.split(":", 1)[1].strip()
                else:
                    instance_id = body or "UNKNOWN"

                with lock:
                    hasil[instance_id] += 1
                    latencies_ms.append(elapsed_ms)
        except Exception:
            elapsed_ms = (time.perf_counter() - req_start) * 1000.0
            with lock:
                hasil["ERROR"] += 1
                latencies_ms.append(elapsed_ms)


def main():
    print(f"Target URL      : {TARGET_URL}")
    print(f"Mengirim {TOTAL_REQUESTS} request dengan concurrency {CONCURRENCY} ...")
    start = time.perf_counter()

    threads = []
    for _ in range(TOTAL_REQUESTS):
        t = threading.Thread(target=kirim_request)
        threads.append(t)
        t.start()
        # TODO 3: batasi jumlah thread aktif bersamaan sesuai CONCURRENCY
        # (mis. dengan semaphore, atau proses batch per CONCURRENCY thread).

    for t in threads:
        t.join()

    durasi = time.perf_counter() - start
    total_error = hasil.get("ERROR", 0)
    total_sukses = TOTAL_REQUESTS - total_error
    throughput = TOTAL_REQUESTS / durasi if durasi > 0 else 0.0

    print(f"\nSelesai dalam {durasi:.2f} detik (Throughput: {throughput:.2f} req/detik)")
    print(f"Total Sukses    : {total_sukses}/{TOTAL_REQUESTS} request")
    print(f"Total Gagal     : {total_error}/{TOTAL_REQUESTS} request")
    print("\nDistribusi beban per instance:")
    for instance_id, jumlah in sorted(hasil.items()):
        persen = (jumlah / TOTAL_REQUESTS) * 100.0
        print(f"  {instance_id}: {jumlah} request ({persen:.1f}%)")

    if latencies_ms:
        sorted_lat = sorted(latencies_ms)
        p95_idx = min(int(len(sorted_lat) * 0.95), len(sorted_lat) - 1)
        print("\nStatistik Latensi per Request:")
        print(f"  Rata-rata (Mean) : {statistics.mean(sorted_lat):.2f} ms")
        print(f"  Median (P50)     : {statistics.median(sorted_lat):.2f} ms")
        print(f"  P95              : {sorted_lat[p95_idx]:.2f} ms")
        print(f"  Minimum          : {sorted_lat[0]:.2f} ms")
        print(f"  Maksimum         : {sorted_lat[-1]:.2f} ms")


if __name__ == "__main__":
    main()
