@echo off
rem SPDX-License-Identifier: GPL-3.0-only
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0" || exit /b 1
set "PY=.venv\Scripts\python.exe"
if exist "%PY%" if exist ".venv\ready.txt" goto run
set "UVEXE="
for %%U in (".tools\uv.exe" "%USERPROFILE%\.local\bin\uv.exe" "%USERPROFILE%\.cargo\bin\uv.exe" "%LOCALAPPDATA%\Microsoft\WinGet\Links\uv.exe" "%USERPROFILE%\scoop\shims\uv.exe") do if not defined UVEXE if exist "%%~fU" set "UVEXE=%%~fU"
if not defined UVEXE for %%U in (uv.exe) do set "UVEXE=%%~$PATH:U"
if defined UVEXE goto setup
echo Downloading uv from Astral into the local .tools folder...
set "UV_UNMANAGED_INSTALL=%CD%\.tools"
powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -Command "$ErrorActionPreference='Stop'; [Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; Invoke-RestMethod -Uri 'https://astral.sh/uv/install.ps1' | Invoke-Expression"
if not exist ".tools\uv.exe" goto missing
set "UVEXE=%CD%\.tools\uv.exe"
:setup
"%UVEXE%" --version
if errorlevel 1 goto failure
if exist "%PY%" goto deps
"%UVEXE%" venv --python 3.12 .venv
if errorlevel 1 goto failure
:deps
"%UVEXE%" pip install --python "%PY%" -r requirements.txt
if errorlevel 1 goto failure
"%PY%" -c "import numpy, PIL.ImageCms, PySide6.QtWidgets"
if errorlevel 1 goto failure
echo installed > ".venv\ready.txt"
:run
"%PY%" app.py
if errorlevel 1 goto failure
popd
exit /b 0
:missing
echo Could not install uv. Check internet access or place uv.exe in .tools
echo Official installer: https://docs.astral.sh/uv/getting-started/installation/
:failure
echo Focus Proof stopped. See the error above.
popd
pause
exit /b 1
