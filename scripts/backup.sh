#!/bin/bash
# Finventory - Database Backup Script
# Developer: Abdulaziz Alqudimi
# Company: Alqudimi Technology

set -e

# Configuration
BACKUP_DIR="${BACKUP_DIR:-./backups}"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="${BACKUP_DIR}/finventory_backup_${TIMESTAMP}.sql"
RETENTION_DAYS=${RETENTION_DAYS:-30}

# Create backup directory
mkdir -p "${BACKUP_DIR}"

# Perform backup
echo "Creating backup: ${BACKUP_FILE}"
docker-compose exec -T db pg_dump -U finventory_user finventory > "${BACKUP_FILE}"

# Compress backup
gzip "${BACKUP_FILE}"
echo "Backup compressed: ${BACKUP_FILE}.gz"

# Remove old backups
find "${BACKUP_DIR}" -name "finventory_backup_*.sql.gz" -mtime +${RETENTION_DAYS} -delete
echo "Old backups (>${RETENTION_DAYS} days) removed"

echo "Backup completed successfully!"
