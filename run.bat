@echo off
chcp 65001 >nul
echo ====================================
echo 小说短视频自动化项目
echo ====================================
echo.

echo 检查Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: Python未安装，请先安装Python 3.8+
    pause
    exit /b 1
)

echo 检查依赖...
python main.py --check
if errorlevel 1 (
    echo.
    echo 正在安装依赖...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo 错误: 依赖安装失败
        pause
        exit /b 1
    )
)

echo.
echo ====================================
echo 请选择操作:
echo ====================================
echo 1. 处理所有小说文件
echo 2. 处理单个小说文件
echo 3. 仅检查依赖
echo 4. 退出
echo ====================================
echo.

set /p choice="请输入选项 (1-4): "

if "%choice%"=="1" (
    echo.
    echo 开始处理所有小说文件...
    python main.py --all
) else if "%choice%"=="2" (
    echo.
    set /p filename="请输入小说文件路径: "
    echo 开始处理小说: %filename%
    python main.py -f "%filename%"
) else if "%choice%"=="3" (
    echo.
    echo 检查依赖完成
) else if "%choice%"=="4" (
    echo.
    echo 退出程序
    exit /b 0
) else (
    echo.
    echo 无效选项
)

echo.
pause