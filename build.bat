@echo off
REM Сборка AutoClicker.exe (запускать на Windows, нужен Python 3.9+)
python -m venv .venv
call .venv\Scripts\activate
pip install -r requirements-dev.txt
pyinstaller --onefile --noconsole --name AutoClicker autoclicker.py
echo.
echo Готово: dist\AutoClicker.exe
pause
