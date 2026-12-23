@echo off
rem Starts the Big Data Client. The first start installs three small packages and needs the internet.
title Big Data Client
cd /d "%~dp0"
rem outside OneDrive on purpose: it holds thousands of small files
set "ENVDIR=%LOCALAPPDATA%\BigDataClient\venv"
set "PYEXE=%ENVDIR%\Scripts\python.exe"
if exist "%PYEXE%" goto check
where py >nul 2>nul && (set "FIND=py -3") || (set "FIND=python")
%FIND% -c "import sys; sys.exit(sys.version_info < (3, 9))" 2>nul
if errorlevel 1 (
  echo Python 3.9 or newer was not found. Install it from https://www.python.org/downloads/ and tick "Add to PATH".
  pause
  exit /b 1
)
echo Preparing the first start...
%FIND% -m venv "%ENVDIR%"
:check
"%PYEXE%" -c "import flask, flask_sock, requests" 2>nul
if not errorlevel 1 goto start
"%PYEXE%" -m pip install --quiet --disable-pip-version-check -r requirements.txt
if errorlevel 1 (
  echo The packages could not be installed. Check the internet connection and try again.
  pause
  exit /b 1
)
:start
"%PYEXE%" app.py %*
pause
