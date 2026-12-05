# Simulasi "VM Linux kustom" - memakai base image OS penuh (bukan slim/alpine)
# agar mendekati pengalaman provisioning server Linux di IaaS.
FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=Asia/Jakarta

# Install paket yang dibutuhkan skenario otomasi internal FoodGo:
# - cron     : penjadwalan tugas berkala (backup, log cleanup, health check)
# - rsync    : sinkronisasi folder data ke direktori backup
# - curl     : pengecekan endpoint HTTP layanan internal (health check)
# - python3  : menjalankan mock HTTP service internal pada port 8000
# - procps   : utilitas inspeksi proses (ps, pgrep, pkill) untuk pengujian
# - tzdata   : zona waktu Asia/Jakarta agar timestamp log sesuai WIB
RUN apt-get update && apt-get install -y \
    cron \
    rsync \
    curl \
    python3 \
    procps \
    tzdata \
    && ln -snf /usr/share/zoneinfo/${TZ} /etc/localtime \
    && echo ${TZ} > /etc/timezone \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /opt/provision

COPY provision.sh .
RUN sed -i 's/\r$//' provision.sh && chmod +x provision.sh

EXPOSE 8000

# Jalankan provision.sh otomatis saat container start
# (simulasi user-data script saat VM IaaS pertama kali dinyalakan).
ENTRYPOINT ["./provision.sh"]
