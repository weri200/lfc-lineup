@echo off
chcp 65001 >nul
cd /d "%~dp0"
set /p KO=Kickoff KST (YYYY-MM-DD HH:MM): 
py lineup.py watch --kickoff "%KO%"
start "" output
pause
