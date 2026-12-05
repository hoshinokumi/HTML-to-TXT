@echo off
chcp 65001 >nul
setlocal
title HTML to TXT

set "SCRIPT=%~dp0html_to_txt.py"
if not exist "%SCRIPT%" (
  echo [ERROR] html_to_txt.py not found next to this .bat file.
  echo Keep convert.bat and html_to_txt.py in the same folder.
  pause
  exit /b 1
)

rem Find Python: prefer the py launcher, then python on PATH.
rem Advanced users can set HTML_TO_TXT_PYTHON to a specific python.exe.
set "PY="
if defined HTML_TO_TXT_PYTHON set "PY=%HTML_TO_TXT_PYTHON%"
if not defined PY (
  where py >nul 2>nul
  if not errorlevel 1 set "PY=py"
)
if not defined PY (
  where python >nul 2>nul
  if not errorlevel 1 set "PY=python"
)
if not defined PY (
  echo [ERROR] Python not found.
  echo Install Python 3.9+ from https://www.python.org/downloads/
  echo and enable "Add Python to PATH" during installation.
  pause
  exit /b 1
)

"%PY%" -c "import lxml" >nul 2>nul
if errorlevel 1 (
  echo [ERROR] lxml is not installed for this Python.
  echo Run:
  echo   %PY% -m pip install -r "%~dp0requirements.txt"
  pause
  exit /b 1
)

set "SRC=%~1"
if not defined SRC (
  echo.
  echo Drag a folder containing HTML files onto this .bat,
  echo or drag a single HTML file.
  echo You can also paste a path below and press Enter.
  echo.
  set /p "SRC=Path: "
)
if not defined SRC (
  echo No path given.
  pause
  exit /b 1
)

rem Remove surrounding quotes if the path was pasted as "D:\some folder".
set "SRC=%SRC:"=%"

echo.
echo Input:  %SRC%
echo Output: a "converted" subfolder next to the input.
echo.
rem Optional extra arguments after the path are passed to the Python script,
rem for example: convert.bat "D:\HTML" --strip-tag TAG
"%PY%" -X utf8 "%SCRIPT%" "%SRC%" %2 %3 %4 %5
set "RC=%ERRORLEVEL%"

echo.
if "%RC%"=="0" (
  echo Done.
) else (
  echo Some files failed. See the messages above.
)
pause
exit /b %RC%
