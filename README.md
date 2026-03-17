# 基金估值系统 (FVS)

一个基于 FastAPI 和 Vite/TypeScript 的实时基金估值系统。

## 🚀 快速开始

### 1. 安装依赖
**后端 (Backend)**

如果您使用 Conda 环境 (推荐):
```bash
conda create -n For_Money python=3.11
conda activate For_Money
pip install -r backend/requirements.txt
```

**前端 (Frontend)**
```bash
cd frontend
npm install
cd ..
```

### 2. 运行应用
你可以使用一条命令同时启动后端和前端服务。脚本会自动尝试激活名为 `For_Money` 的 Conda 环境。

**Windows (Batch 批处理)**
双击 `run_dev.bat` 或在 CMD 中运行：
```cmd
run_dev.bat
```

**Windows (PowerShell)**
右键点击 `run_dev.ps1` -> "使用 PowerShell 运行" 或在终端中执行：
```powershell
./run_dev.ps1
```

系统访问地址：
- **前端界面**: http://localhost:5173
- **后端 API 文档**: http://localhost:8000/docs

## 📁 项目结构

- `backend/`: FastAPI 后端服务
  - `fvs_app.py`: 应用入口点
  - `valuation_engine.py`: 核心估值逻辑
  - `market_provider.py`: 数据获取服务
- `frontend/`: Vite + TypeScript 前端
  - `src/app_bootstrap.ts`: 前端入口点
