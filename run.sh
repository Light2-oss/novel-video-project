#!/bin/bash

echo "===================================="
echo "小说短视频自动化项目"
echo "===================================="
echo ""

# 检查Python
echo "检查Python环境..."
if ! command -v python3 &> /dev/null; then
    echo "错误: Python未安装，请先安装Python 3.8+"
    exit 1
fi

# 检查依赖
echo "检查依赖..."
python3 main.py --check
if [ $? -ne 0 ]; then
    echo ""
    echo "正在安装依赖..."
    pip3 install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "错误: 依赖安装失败"
        exit 1
    fi
fi

echo ""
echo "===================================="
echo "请选择操作:"
echo "===================================="
echo "1. 处理所有小说文件"
echo "2. 处理单个小说文件"
echo "3. 仅检查依赖"
echo "4. 退出"
echo "===================================="
echo ""

read -p "请输入选项 (1-4): " choice

case $choice in
    1)
        echo ""
        echo "开始处理所有小说文件..."
        python3 main.py --all
        ;;
    2)
        echo ""
        read -p "请输入小说文件路径: " filename
        echo "开始处理小说: $filename"
        python3 main.py -f "$filename"
        ;;
    3)
        echo ""
        echo "检查依赖完成"
        ;;
    4)
        echo ""
        echo "退出程序"
        exit 0
        ;;
    *)
        echo ""
        echo "无效选项"
        ;;
esac

echo ""