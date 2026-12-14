@echo off
rem Builds dist\SparkleKeys.exe. Double-click, or used by Visual Studio Release builds.
cd /d "%~dp0"
set PY=
where py >nul 2>nul && set PY=py -3
if not defined PY where python >nul 2>nul && set PY=python
if not defined PY (
  echo Python 3 was not found. Install it from https://www.python.org/downloads/
  if not "%1"=="--no-pause" pause
  exit /b 1
)
%PY% build_exe.py
set RC=%ERRORLEVEL%
if not "%1"=="--no-pause" pause
exit /b %RC%
