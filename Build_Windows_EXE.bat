@echo off
cd /d "%~dp0"
echo This optional build installs PyInstaller from PyPI. Internet is required for this step only.
choice /M "Continue"
if errorlevel 2 exit /b
where py >nul 2>&1
if not errorlevel 1 (set "PY=py -3") else (set "PY=python")
%PY% -m venv .buildvenv
if errorlevel 1 goto fail
.buildvenv\Scripts\python.exe -m pip install pyinstaller Pillow
if errorlevel 1 goto fail
.buildvenv\Scripts\python.exe -m PyInstaller --noconfirm --clean --onefile --windowed --name LifeOS lifeos.py
if errorlevel 1 goto fail
echo Built: dist\LifeOS.exe
pause
exit /b 0
:fail
echo Build failed. Read the error above. You can still use Launch_LifeOS.bat.
pause
exit /b 1
