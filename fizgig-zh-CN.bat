@echo off
setlocal
chcp 65001 >nul
set "PYTHONUTF8=1"
set "script=%~dp0patch_cn.py"
if exist "%~dp0..\venv\Scripts\python.exe" (
    "%~dp0..\venv\Scripts\python.exe" -B "%script%" %*
    goto finish
)
where py >nul 2>&1
if not errorlevel 1 (
    py -3 -B "%script%" %*
    goto finish
)
python --version >nul 2>&1
if not errorlevel 1 (
    python -B "%script%" %*
    goto finish
)
where uv >nul 2>&1
if not errorlevel 1 (
    uv run --no-project --offline --no-python-downloads python -B "%script%" %*
    goto finish
)
echo Python 3 not found. Install Python 3 or use a Fizgig venv.
cmd /c exit 1
:finish
set "status=%errorlevel%"
if "%~1"=="" pause
exit /b %status%
