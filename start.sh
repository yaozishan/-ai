#!/bin/sh
# 单端口启动脚本：后端 FastAPI(API_PORT=8001) + 前端 Next.js($PORT)
set -e
ROOT=/workspace/-ai
export API_PORT=8001
cd "$ROOT/apps/api"
"$ROOT/apps/api/.venv/bin/uvicorn" app.main:app --host 0.0.0.0 --port "$API_PORT" >/tmp/-ai-api.log 2>&1 &
cd "$ROOT/apps/web"
exec npx next dev -H 0.0.0.0 -p "${PORT:-3000}"
