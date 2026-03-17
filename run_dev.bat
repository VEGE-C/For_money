@echo off
setlocal

echo ========================================
echo 正在启动基金估值系统 (FVS)
echo ========================================

:: 尝试激活 Conda 环境
echo 正在尝试激活 Conda 环境: For_Money...
call conda activate For_Money
if %errorlevel% neq 0 (
    echo [提示] 无法直接激活 Conda 环境，尝试调用 activate.bat...
    :: 尝试查找常见的 Anaconda/Miniconda 安装路径
    if exist "%USERPROFILE%\anaconda3\Scripts\activate.bat" (
        call "%USERPROFILE%\anaconda3\Scripts\activate.bat" For_Money
    ) else if exist "%USERPROFILE%\miniconda3\Scripts\activate.bat" (
        call "%USERPROFILE%\miniconda3\Scripts\activate.bat" For_Money
    ) else (
        echo [警告] 未找到 Conda 激活脚本，请确保已手动激活环境或将 Conda 添加到 PATH。
        echo 继续尝试使用当前环境运行...
    )
)

:: Check for Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误: 未检测到 Python，请确认已安装并添加到 PATH 环境变量。
    pause
    exit /b 1
)

:: Check for NPM
call npm --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误: 未检测到 Node.js/NPM，请确认已安装并添加到 PATH 环境变量。
    pause
    exit /b 1
)

echo.
echo [1/2] 正在启动后端服务 (FastAPI)...
start "FVS 后端服务" cmd /k "conda activate For_Money && python -m uvicorn backend.fvs_app:app --reload --host 0.0.0.0 --port 8000"

echo.
echo [2/2] 正在启动前端开发服务 (Vite)...
cd frontend
if not exist "node_modules" (
    echo 首次运行，正在安装前端依赖...
    call npm install
)
start "FVS 前端服务" cmd /k "npm run dev"

echo.
echo ========================================
echo 系统启动中！
echo 后端 API 文档: http://localhost:8000/docs
echo 前端访问地址: http://localhost:5173
echo ========================================
echo.
pause
