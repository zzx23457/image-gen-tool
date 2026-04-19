@echo off
echo ====================================
echo   Image Generation Tool Builder
echo ====================================
echo.

echo Creating venv...
python -m venv venv

echo.
echo Activating venv and installing deps...
venv\Scripts\pip install requests pyinstaller

echo.
echo Building exe...
venv\Scripts\pyinstaller --onefile --console --name "ImageGenTool" app_terminal.py

echo.
echo ====================================
echo   Build Complete!
echo   Exe: dist\ImageGenTool.exe
echo ====================================
pause
