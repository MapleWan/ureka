#!/bin/bash
set -euo pipefail

# ========== 服务器配置(按需修改) ==========
SERVER_USER="root"
SERVER_HOST="118.25.79.223"
SERVER_PORT="22"
REMOTE_DIR="/var/www/report"

# ==========================================

if [ $# -eq 0 ]; then
  echo "用法: ./deploy.sh <文件或目录...>"
  echo "示例: ./deploy.sh prototype/"
  echo "      ./deploy.sh prototype/ DESIGN.md docs/"
  exit 1
fi

FILES=("$@")

echo "=========================================="
echo "  目标服务器: ${SERVER_USER}@${SERVER_HOST}:${SERVER_PORT}"
echo "  远程路径:   ${REMOTE_DIR}"
echo "  上传文件:   ${FILES[*]}"
echo "=========================================="

echo "[1/3] 创建远程目录..."
ssh -p "${SERVER_PORT}" "${SERVER_USER}@${SERVER_HOST}" "mkdir -p ${REMOTE_DIR}"

echo "[2/3] 开始上传..."
for src in "${FILES[@]}"; do
  echo "  -> 上传: ${src}"
  scp -P "${SERVER_PORT}" -r "${src}" "${SERVER_USER}@${SERVER_HOST}:${REMOTE_DIR}/"
done

echo "[3/3] 重载 nginx..."
ssh -p "${SERVER_PORT}" "${SERVER_USER}@${SERVER_HOST}" "systemctl reload nginx"

echo "=========================================="
echo "  完成!"
echo "=========================================="
