@echo off
setlocal
set "LACIKA_ROOT=%~dp0.."
where py >nul 2>nul
if not errorlevel 1 (
  py -3 "%LACIKA_ROOT%\cli\lacika.py" %*
  exit /b %errorlevel%
)
where python >nul 2>nul
if not errorlevel 1 (
  python "%LACIKA_ROOT%\cli\lacika.py" %*
  exit /b %errorlevel%
)
echo [LACIKA] Python 3.10 or newer was not found.
echo Install Python from https://www.python.org/downloads/ and try again.
exit /b 9009
