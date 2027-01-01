@echo off
setlocal
chcp 65001 >nul
pushd "%~dp0" || exit /b 1
set "CSC=%WINDIR%\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
if not exist "%CSC%" (
  echo 需要 64 位 Windows 和 .NET Framework 4.8。
  pause
  popd
  exit /b 1
)
if not exist dist mkdir dist
"%CSC%" /nologo /t:winexe /platform:x64 /codepage:65001 /utf8output /optimize+ /debug- /r:System.Drawing.dll /r:System.Windows.Forms.dll /r:System.IO.Compression.dll /r:System.Web.Extensions.dll /win32icon:desktop\FrameDesk.ico /win32manifest:desktop\desktop.manifest /resource:distribution\Reel-2.1.4-Full.json,reel.index /resource:distribution\Reel-2.1.7-update.zip,reel.update /resource:installer\fangmu.py,reel.fang /resource:installer\Fangmu.cmd,reel.cmd /out:dist\Install-Reel.exe installer\Install.cs installer\Setup.cs
if errorlevel 1 (
  echo 编译失败，请检查是否完整解压源码。
  pause
  popd
  exit /b 1
)
if /i not "%~1"=="--build-only" start "" "%CD%\dist\Install-Reel.exe"
popd
exit /b 0
