#!/bin/bash
# =========================================================
# Script: run_compose_with_logs.sh
# Purpose: Start Docker Compose, check containers,
#          and pipe logs into daily files (per container).
# =========================================================

set -euo pipefail

# ---- Config ----
COMPOSE_FILE="/home/ag-admin/docker_logs/sudarshan_data_analysis/docker-compose1.yml"
LOG_BASE="/home/ag-admin/docker_logs"

# ---- Step 1: Start Docker Compose ----
echo "[INFO] Starting services from $COMPOSE_FILE ..."
if ! docker compose -f "$COMPOSE_FILE" up -d; then
    echo "[ERROR] Failed to start docker compose."
    exit 1
fi

# ---- Step 2: Check running containers ----
echo "[INFO] Checking running containers..."
docker ps --format "table {{.Names}}\t{{.Image}}\t{{.Status}}"

# ---- Step 3: Setup log directories & start loggers ----
docker ps --format "{{.Names}}:{{.Image}}" | while IFS=: read -r CONTAINER_NAME IMAGE_NAME; do
    # Use container name for folder
    SAFE_CONTAINER_NAME=$(echo "$CONTAINER_NAME" | tr '/:' '_')
    LOG_DIR="$LOG_BASE/$SAFE_CONTAINER_NAME"

    mkdir -p "$LOG_DIR"

    echo "[INFO] Setting up log capture for container: $CONTAINER_NAME"

    # Kill existing log follower for this container if any
    pkill -f "docker logs -f $CONTAINER_NAME" 2>/dev/null || true

    # Start log capture with daily rotation (yyyy-mm-dd)
    nohup docker logs -f "$CONTAINER_NAME" 2>&1 | \
        cronolog "$LOG_DIR/%Y-%m-%d.log" >> /dev/null 2>&1 &
done

echo "[INFO] All containers are up, logs are being saved daily under $LOG_BASE."

