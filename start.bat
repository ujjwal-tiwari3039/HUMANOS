@echo off
setlocal enabledelayedexpansion

title HUMANOS Launcher

echo ======================================================================
echo   HUMANOS: An Artificial Civilization Simulation
echo ======================================================================
echo.

cd /d "%~dp0"

:: 1. Check Python
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH.
    echo Please install Python 3.10+ and add it to your PATH.
    pause
    exit /b 1
)

:: 2. Check Node & npm
where npm >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Node.js / npm is not installed or not in PATH.
    echo Please install Node.js 18+ and add it to your PATH.
    pause
    exit /b 1
)

echo [1/4] Checking Python backend dependencies...
cd /d "%~dp0backend"
python -m pip install -r requirements.txt --quiet
cd /d "%~dp0"

echo [2/4] Checking Frontend dependencies...
cd /d "%~dp0frontend"
if not exist "node_modules\" (
    echo Installing node_modules...
    call npm install
)
cd /d "%~dp0"

echo [3/4] Launching FastAPI Backend on http://127.0.0.1:8000 ...
start "HUMANOS Backend API" cmd /k "cd /d ""%~dp0backend"" && python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"

timeout /t 2 /nobreak >nul

echo [4/4] Launching React Dashboard on http://localhost:5173 ...
start "HUMANOS Frontend" cmd /k "cd /d ""%~dp0frontend"" && npm run dev"

timeout /t 2 /nobreak >nul

echo.
echo ======================================================================
echo   HUMANOS IS RUNNING!
echo ======================================================================
echo.
echo   - Web Dashboard:     http://localhost:5173/
echo   - FastAPI Backend:   http://127.0.0.1:8000/
echo   - OpenAPI Docs:      http://127.0.0.1:8000/docs
echo.
echo   To stop all servers, run stop.bat or close the opened windows.
echo ======================================================================
echo.

start http://localhost:5173/
