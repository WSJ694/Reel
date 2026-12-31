@echo off
setlocal
chcp 65001 >nul
"%~dp0程序\python\python.exe" -I -B -X utf8 "%~dp0程序\fangmu.py" %*
set "rc=%errorlevel%"
if "%~1"=="" pause
exit /b %rc%
