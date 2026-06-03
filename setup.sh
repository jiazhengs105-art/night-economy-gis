#!/usr/bin/env bash
set -e

echo "============================================"
echo "  城市夜经济脉搏 - 后端环境初始化"
echo "============================================"
echo ""

# 检查 Python
if ! command -v python3 &> /dev/null && ! command -v python &> /dev/null; then
    echo "[错误] 未找到 Python，请先安装 python.org 版本！"
    echo "下载地址: https://www.python.org/downloads/"
    exit 1
fi

PYTHON=$(command -v python3 || command -v python)
echo "[1/3] 使用 $PYTHON 创建虚拟环境 venv ..."
$PYTHON -m venv venv

echo "[2/3] 激活虚拟环境并安装依赖 ..."
source venv/Scripts/activate  # Windows Git Bash
# source venv/bin/activate    # macOS / Linux 用这行
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

echo "[3/3] 验证安装 ..."
python -c "import fastapi, uvicorn, asyncpg, pydantic; print('所有依赖导入成功！')"

echo ""
echo "============================================"
echo "  初始化完成！运行以下命令启动服务:"
echo "  source venv/Scripts/activate"
echo "  uvicorn main:app --reload --host 0.0.0.0 --port 8000"
echo "============================================"
