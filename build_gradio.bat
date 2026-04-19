@echo off
echo ====================================
echo   ImageGenTool Gradio Builder
echo ====================================
echo.

echo Creating venv...
python -m venv venv

echo.
echo Installing dependencies...
venv\Scripts\pip install gradio pyinstaller

echo.
echo Patching safehttpx for PyInstaller...
venv\Scripts\python -c "
import site, os
site_pkg = site.getsitepackages()[0]
init_file = os.path.join(site_pkg, 'safehttpx', '__init__.py')
backup = init_file + '.bak'
with open(init_file, 'r', encoding='utf-8') as f:
    content = f.read()
with open(backup, 'w', encoding='utf-8') as f:
    f.write(content)
# Replace the version read to avoid file path issues at runtime
content = content.replace(
    \"version_file = Path(__file__).parent / 'version.txt'\",
    \"version_file = Path(r'%GRADIO_SITE%\safehttpx') / 'version.txt'\".replace('%GRADIO_SITE%', site_pkg.replace('\\\\', '\\\\\\\\'))
)
with open(init_file, 'w', encoding='utf-8') as f:
    f.write(content)
print('Patched safehttpx init')
"

echo.
echo Building exe (onedir mode)...
venv\Scripts\pyinstaller --onedir --console --name "ImageGenTool_Gradio" app.py

echo.
echo Restoring safehttpx...
venv\Scripts\python -c "
import site, os, shutil
site_pkg = site.getsitepackages()[0]
init_file = os.path.join(site_pkg, 'safehttpx', '__init__.py')
backup = init_file + '.bak'
if os.path.exists(backup):
    shutil.copy(backup, init_file)
    os.remove(backup)
    print('Restored')
"

echo.
echo ====================================
echo   Build Complete!
echo   Run: ImageGenTool_Gradio.exe (in dist folder)
echo ====================================
pause
