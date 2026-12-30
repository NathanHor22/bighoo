@echo off
cd /d "%~dp0"
uv run --no-project --offline --python 3.12 desktop.py
if errorlevel 1 pause
