@echo off
chcp 65001 >nul
echo ================================
echo   小说转视频 Web 应用启动脚本
echo ================================
echo.

:: Start backend server
echo [1/2] Starting backend server...
cd /d %~dp0server
start "Backend Server" cmd /k "npm install && node index.js"

:: Wait for backend to start
timeout /t 3 /nobreak >nul

:: Start frontend dev server
echo [2/2] Starting frontend dev server...
cd /d %~dp0frontend
start "Frontend Dev Server" cmd /k "npm install && npm run dev"

echo.
echo ================================
echo   Backend: http://localhost:3001
echo   Frontend: http://localhost:5173
echo ================================
echo.
pause
