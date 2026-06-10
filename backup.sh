#!/bin/bash

# PD Cloud Personal - Backup Script
# Run this daily or manually to backup your data

set -e

BACKUP_DIR="/opt/pdcloud/backups"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/pdcloud_backup_$DATE.tar.gz"

echo "🔄 Creating backup..."
mkdir -p "$BACKUP_DIR"

# Backup data directory
tar -czf "$BACKUP_FILE" -C /opt/pdcloud data/

# Get backup size
SIZE=$(du -h "$BACKUP_FILE" | cut -f1)
echo "✓ Backup created: $BACKUP_FILE ($SIZE)"

# Keep only last 30 backups
echo "🧹 Cleaning old backups..."
ls -t "$BACKUP_DIR"/pdcloud_backup_*.tar.gz 2>/dev/null | tail -n +31 | xargs -r rm
echo "✓ Old backups cleaned"

echo "✓ Backup completed successfully!"
