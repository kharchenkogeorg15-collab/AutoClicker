@echo off
REM Build AutoClicker.exe (run on Windows, Python 3.9+ required)
python -m venv .venv
call .venv\Scripts\activate
pip install -r requirements-dev.txt
pyinstaller --onefile --noconsole --name AutoClicker autoclicker.py
echo.
echo Done: dist\AutoClicker.exe
pause
