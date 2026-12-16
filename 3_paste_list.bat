@echo off
chcp 65001 >nul
cd /d "%~dp0"
notepad list.txt
py lineup.py text list.txt
start "" output
pause
