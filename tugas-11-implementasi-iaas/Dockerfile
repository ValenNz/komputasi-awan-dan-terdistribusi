# Simulasi "VM Linux kustom" - pakai base image OS penuh, BUKAN slim/alpine,
# supaya mendekati pengalaman provisioning VM (banyak tool tersedia).
FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=Asia/Jakarta

# TODO 1: install tool yang dibutuhkan script otomasi kalian.
# Contoh (sesuaikan dengan skenario yang dipilih):
#   RUN apt-get update && apt-get install -y cron rsync curl && rm -rf /var/lib/apt/lists/*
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

# TODO 2: tentukan entrypoint yang menjalankan provision.sh saat container start
# (simulasi user-data script yang jalan otomatis saat VM cloud pertama kali menyala).
ENTRYPOINT ["./provision.sh"]
