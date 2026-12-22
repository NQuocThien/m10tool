@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
title Vat Chanh Cong Nghe Studio
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" app.py
) else (
  python app.py
)
if errorlevel 1 pause
