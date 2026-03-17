Write-Host "========================================" -ForegroundColor Cyan
Write-Host "正在启动基金估值系统 (FVS)" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# Function to check command availability
function Test-Command {
    param($Command)
    try {
        Get-Command $Command -ErrorAction Stop | Out-Null
        return $true
    } catch {
        return $false
    }
}

# 尝试激活 Conda 环境
Write-Host "正在尝试激活 Conda 环境: For_Money..." -ForegroundColor Yellow
try {
    conda activate For_Money
} catch {
    Write-Host "[提示] PowerShell 中直接激活可能失败，尝试在后续命令中显式激活。" -ForegroundColor DarkGray
}

if (-not (Test-Command "python")) {
    Write-Error "错误: 未检测到 Python，请确认已安装并添加到 PATH 环境变量。"
    # 不退出，因为可能在子进程中 conda 能工作
}

if (-not (Test-Command "npm")) {
    Write-Error "错误: 未检测到 Node.js/NPM，请确认已安装并添加到 PATH 环境变量。"
    exit
}

# Get script root
$ScriptRoot = $PSScriptRoot

Write-Host "`n[1/2] 正在启动后端服务 (FastAPI)..." -ForegroundColor Yellow
# 使用 cmd /k 来确保 conda activate 能在子 shell 中正确执行
Start-Process -FilePath "cmd" -ArgumentList "/k conda activate For_Money && python -m uvicorn backend.fvs_app:app --reload --host 0.0.0.0 --port 8000" -WorkingDirectory $ScriptRoot

Write-Host "`n[2/2] 正在启动前端开发服务 (Vite)..." -ForegroundColor Yellow
$FrontendPath = Join-Path $ScriptRoot "frontend"

if (-not (Test-Path (Join-Path $FrontendPath "node_modules"))) {
    Write-Host "首次运行，正在安装前端依赖..." -ForegroundColor Green
    Push-Location $FrontendPath
    npm install
    Pop-Location
}

Start-Process -FilePath "cmd" -ArgumentList "/k npm run dev" -WorkingDirectory $FrontendPath

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "系统启动中！" -ForegroundColor Green
Write-Host "后端 API 文档: http://localhost:8000/docs"
Write-Host "前端访问地址: http://localhost:5173"
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "`n按任意键关闭此窗口..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
