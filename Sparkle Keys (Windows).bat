@echo off
rem Double-click to start Sparkle Keys on Windows.
cd /d "%~dp0"
where pythonw >nul 2>nul && (start "" pythonw run_sparklekeys.py & exit /b)
where pyw >nul 2>nul && (start "" pyw -3 run_sparklekeys.py & exit /b)
python run_sparklekeys.py || (echo. & echo Please install Python 3 from https://www.python.org/downloads/ & pause)
