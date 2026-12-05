#!/bin/bash
# Tugas 11 - Script Otomasi Server Internal FoodGo (Simulasi User-Data IaaS)
#
# Skenario yang diimplementasikan secara terpadu:
#   1. Backup otomatis terjadwal (rsync + arsip tar.gz via cron)
#   2. Log rotation & cleanup (hapus log kadaluarsa > 7 hari via cron)
#   3. Health check periodik (cek HTTP service port 8000 via curl + cron)

set -euo pipefail

LOG_FILE="/opt/provision/provision.log"
SOURCE_DIR="/opt/foodgo/data"
BACKUP_DIR="/opt/foodgo/backup"
APP_LOG_DIR="/var/log/foodgo"
SERVICE_PORT=8000
RETENTION_DAYS=7

log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" | tee -a "$LOG_FILE"
}

mkdir -p /opt/provision "$SOURCE_DIR" "$BACKUP_DIR/latest" "$BACKUP_DIR/archives" "$APP_LOG_DIR"
touch "$LOG_FILE"

log "============================================================"
log "Provisioning dimulai - simulasi VM FoodGo baru menyala"
log "Hostname: $(hostname) | Kernel: $(uname -r)"

# 1. Siapkan data awal perusahaan & log simulasi jika belum tersedia
if [ ! -f "$SOURCE_DIR/orders_sample.csv" ]; then
    cat << 'EOF' > "$SOURCE_DIR/orders_sample.csv"
order_id,customer,item,total_idr,status
FG-1001,Andi,Nasi Goreng Spesial,32000,PAID
FG-1002,Budi,Ayam Geprek Sambal Matah,28000,PAID
FG-1003,Citra,Es Teh Tarik,12000,COMPLETED
EOF
    cat << 'EOF' > "$SOURCE_DIR/menu_catalog.json"
{"brand":"FoodGo","active_items":3,"currency":"IDR"}
EOF
    log "[INIT] Data operasional contoh dibuat di $SOURCE_DIR"
fi

if [ ! -f "$APP_LOG_DIR/app-current.log" ]; then
    echo "2026-12-05 INFO FoodGo API active" > "$APP_LOG_DIR/app-current.log"
    echo "2026-11-25 INFO Old log entry (10 days ago)" > "$APP_LOG_DIR/app-old-10d.log"
    echo "2026-11-27 INFO Old access log (8 days ago)" > "$APP_LOG_DIR/access-old-8d.log"
    touch -d "10 days ago" "$APP_LOG_DIR/app-old-10d.log"
    touch -d "8 days ago" "$APP_LOG_DIR/access-old-8d.log"
    log "[INIT] File log aktif & simulasi log lama (>7 hari) dibuat di $APP_LOG_DIR"
fi

# 2. Jalankan layanan HTTP internal FoodGo pada port 8000 (untuk target health check)
if ! pgrep -f "http.server $SERVICE_PORT" > /dev/null 2>&1; then
    nohup python3 -m http.server "$SERVICE_PORT" --directory "$SOURCE_DIR" \
        > "$APP_LOG_DIR/service.log" 2>&1 &
    sleep 1
    log "[SERVICE] Layanan internal FoodGo aktif pada port $SERVICE_PORT (PID: $!)"
fi

# 3. Buat script worker untuk masing-masing skenario otomasi
cat << 'EOF' > /opt/provision/backup_job.sh
#!/bin/bash
set -euo pipefail
LOG_FILE="/opt/provision/provision.log"
SOURCE_DIR="/opt/foodgo/data"
BACKUP_DIR="/opt/foodgo/backup"
TIMESTAMP="$(date '+%Y%m%d-%H%M%S')"
ARCHIVE_FILE="$BACKUP_DIR/archives/foodgo-backup-${TIMESTAMP}.tar.gz"

rsync -a --delete "$SOURCE_DIR/" "$BACKUP_DIR/latest/"
tar -czf "$ARCHIVE_FILE" -C "$SOURCE_DIR" .
SIZE_BYTES=$(stat -c%s "$ARCHIVE_FILE")
echo "$(date '+%Y-%m-%d %H:%M:%S') - [BACKUP] Sinkronisasi rsync & arsip selesai: $ARCHIVE_FILE (${SIZE_BYTES} bytes)" | tee -a "$LOG_FILE" /var/log/foodgo/backup.log
EOF

cat << 'EOF' > /opt/provision/cleanup_job.sh
#!/bin/bash
set -euo pipefail
LOG_FILE="/opt/provision/provision.log"
APP_LOG_DIR="/var/log/foodgo"
RETENTION_DAYS=7

OLD_FILES=$(find "$APP_LOG_DIR" -maxdepth 1 -type f -name "*.log" -mtime +"$RETENTION_DAYS")
if [ -n "$OLD_FILES" ]; then
    COUNT=$(echo "$OLD_FILES" | wc -l)
    echo "$OLD_FILES" | xargs rm -f
    echo "$(date '+%Y-%m-%d %H:%M:%S') - [CLEANUP] Menghapus $COUNT file log lebih dari $RETENTION_DAYS hari dari $APP_LOG_DIR" | tee -a "$LOG_FILE" /var/log/foodgo/cleanup.log
else
    echo "$(date '+%Y-%m-%d %H:%M:%S') - [CLEANUP] Tidak ada file log > $RETENTION_DAYS hari yang perlu dihapus" | tee -a "$LOG_FILE" /var/log/foodgo/cleanup.log
fi
EOF

cat << 'EOF' > /opt/provision/healthcheck_job.sh
#!/bin/bash
set -u
LOG_FILE="/opt/provision/provision.log"
TARGET_URL="http://localhost:8000/"

if curl -sf --max-time 3 "$TARGET_URL" > /dev/null; then
    echo "$(date '+%Y-%m-%d %H:%M:%S') - [HEALTHCHECK] OK: Service FoodGo ($TARGET_URL) merespons normal" | tee -a "$LOG_FILE" /var/log/foodgo/healthcheck.log
else
    echo "$(date '+%Y-%m-%d %H:%M:%S') - [HEALTHCHECK] PERINGATAN: Service FoodGo ($TARGET_URL) TIDAK MERESPONS!" | tee -a "$LOG_FILE" /var/log/foodgo/healthcheck.log
fi
EOF

chmod +x /opt/provision/backup_job.sh /opt/provision/cleanup_job.sh /opt/provision/healthcheck_job.sh
log "[SETUP] Worker scripts (backup_job.sh, cleanup_job.sh, healthcheck_job.sh) siap"

# 4. Eksekusi awal saat startup (menjamin efek langsung terlihat saat VM menyala)
/opt/provision/backup_job.sh
/opt/provision/cleanup_job.sh
/opt/provision/healthcheck_job.sh

# 5. Daftarkan jadwal otomasi ke cron daemon (/etc/cron.d/foodgo-automation)
# Catatan: diset per 1 menit (* * * * *) untuk simulasi & verifikasi di container.
# Pada lingkungan produksi, backup umumnya dijadwalkan harian (mis. 0 2 * * *).
cat << 'EOF' > /etc/cron.d/foodgo-automation
SHELL=/bin/bash
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin

* * * * * root /opt/provision/backup_job.sh >> /var/log/foodgo/cron.log 2>&1
* * * * * root /opt/provision/cleanup_job.sh >> /var/log/foodgo/cron.log 2>&1
* * * * * root /opt/provision/healthcheck_job.sh >> /var/log/foodgo/cron.log 2>&1
EOF
chmod 0644 /etc/cron.d/foodgo-automation

service cron start
log "[CRON] Daemon cron aktif dengan jadwal /etc/cron.d/foodgo-automation"
log "Provisioning selesai - container tetap berjalan memantau log otomasi"

# Jaga container tetap hidup sebagai PID 1 sambil mengalirkan log baru ke stdout
exec tail -n 0 -f "$LOG_FILE"
