@echo off
REM ---------------------------------------------------------------------------
REM Build apvd.exe and pack it into apvd-windows-x86_64.zip.
REM
REM Run this on Windows, from this folder, with Python 3.8+ installed.
REM Everything it makes lands in dist\ , build\ and apvd-windows-x86_64.zip .
REM ---------------------------------------------------------------------------
setlocal

echo.
echo === APVD: building the Windows executable ===
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo ERROR: Python is not on PATH. Install Python 3.8 or newer from python.org
    echo        and tick "Add python.exe to PATH" during setup, then run this again.
    exit /b 1
)

python -c "import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)"
if errorlevel 1 (
    echo ERROR: Python 3.8 or newer is required.
    python --version
    exit /b 1
)

echo --- Installing PyInstaller (and pytest, to check the build first) ---
python -m pip install --upgrade pip pyinstaller pytest
if errorlevel 1 goto :failed

echo.
echo --- Running the test suite before freezing ---
python -m pytest -q
if errorlevel 1 (
    echo ERROR: the tests failed, so the build was not started.
    exit /b 1
)

echo.
echo --- Freezing with PyInstaller ---
python -m PyInstaller apvd.spec --noconfirm
if errorlevel 1 goto :failed
if not exist dist\apvd.exe (
    echo ERROR: PyInstaller finished but dist\apvd.exe is missing.
    exit /b 1
)

echo.
echo --- Smoke-testing the executable ---
dist\apvd.exe --version
if errorlevel 1 goto :failed
dist\apvd.exe --example-panel panel.tsv --species cat
if errorlevel 1 goto :failed
dist\apvd.exe --panel panel.tsv --want darker --design-from-panel 1 --out out
if errorlevel 1 goto :failed

echo.
echo --- Packing apvd-windows-x86_64.zip ---
if exist package rmdir /s /q package
mkdir package
copy /y dist\apvd.exe package\ >nul
copy /y README.md package\ >nul
copy /y panel.tsv package\example_panel_cat.tsv >nul
(
  echo APVD - Animal Pigmentation Vector Designer
  echo.
  echo Run apvd.exe with no arguments to open the designer window. No install, no
  echo Python needed. The console window behind it is deliberate: the same executable is
  echo the command-line tool, and a windowed build would silently discard the output of
  echo --list, --panel and one-shot runs.
  echo.
  echo Windows SmartScreen may warn that the publisher is unknown because the file is not
  echo code-signed: choose More info, then Run anyway.
  echo.
  echo Command line ^(same executable, from PowerShell or cmd^):
  echo   apvd.exe --list
  echo   apvd.exe --panel example_panel_cat.tsv --want darker
  echo   apvd.exe --strategy resc --gene MLPH --species cat --rank --explain all
  echo.
  echo Changing an animal's colour for appearance alone gives the animal no medical
  echo benefit. See the Welfare, ethics and safety item in the Help menu, and README.md.
) > package\RUN_ME_FIRST.txt

powershell -NoProfile -Command "Compress-Archive -Path package\* -DestinationPath apvd-windows-x86_64.zip -Force"
if errorlevel 1 goto :failed

echo.
echo === Done ===
echo   Executable: dist\apvd.exe
echo   Zip:        apvd-windows-x86_64.zip
echo.
exit /b 0

:failed
echo.
echo ERROR: the build failed. The last command's output above says why.
exit /b 1

REM Build also available in CI: Actions -> "Windows executable" -> Run workflow.
