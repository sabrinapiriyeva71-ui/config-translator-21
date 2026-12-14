@echo off
setlocal
set "PYTHONPATH=%~dp0src;%PYTHONPATH%"
if exist "%~dp0.venv\Scripts\python.exe" (
    "%~dp0.venv\Scripts\python.exe" -m conf21 %*
) else (
    py -3 -m conf21 %*
)
exit /b %errorlevel%
