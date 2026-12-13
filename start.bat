@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    py -3.13 -m venv .venv || py -3.12 -m venv .venv || goto error
)
set "PY=.venv\Scripts\python.exe"
"%PY%" -c "import uvicorn, fastapi, sklearn, pandas" 2>nul || "%PY%" -m pip install -r backend\requirements.txt || goto error
if not exist "frontend\node_modules\.bin\vite.cmd" (
    call npm.cmd --prefix frontend ci || goto error
)
call npm.cmd --prefix frontend run build || goto error
"%PY%" -m backend.launch || goto error
exit /b 0
:error
echo Startup failed. Check the messages above and the README prerequisites.
pause
exit /b 1
