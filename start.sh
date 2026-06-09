#!/bin/bash

echo "=============================="
echo "  小说转视频 Web 应用启动脚本"
echo "=============================="
echo ""

# Start backend server
echo "[1/2] Starting backend server..."
cd "$(dirname "$0")/server"
npm install
node index.js &
BACKEND_PID=$!

# Wait for backend to start
sleep 3

# Start frontend dev server
echo "[2/2] Starting frontend dev server..."
cd "$(dirname "$0")/frontend"
npm install
npm run dev &
FRONTEND_PID=$!

echo ""
echo "=============================="
echo "  Backend: http://localhost:3001"
echo "  Frontend: http://localhost:5173"
echo "=============================="
echo ""
echo "Press Ctrl+C to stop all servers"

# Wait for both processes
wait
