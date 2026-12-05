@echo off
rem fpcresbuild.cmd -- build the fpcres resource converter directly from
rem source (M5/S6). The fpmake route needs the un-built fpmkunit chain;
rem instead the four package source directories are passed as -Fu so FPC
rem compiles the needed units on the fly (verified 2026-12-06).
rem After building: put utils\fpcres\build on PATH (or copy fpcres.exe
rem next to the compiler) so {$R} finds it by name.
setlocal
set "SRCDIR=%~dp0"
set "FPC=%SRCDIR%compiler\ppcx64.exe"
if not exist "%FPC%" (
  echo ERROR: compiler\ppcx64.exe not found
  exit /b 2
)
set "OUT=%SRCDIR%utils\fpcres\build"
if not exist "%OUT%" mkdir "%OUT%"
cd /d "%SRCDIR%utils\fpcres"
"%FPC%" -n -B -Fu%SRCDIR%rtl\units\x86_64-win64 -Fu%SRCDIR%packages\fcl-res\src -Fu%SRCDIR%packages\fcl-base\src -Fu%SRCDIR%packages\tplylib\src -Fu%SRCDIR%packages\rtl-objpas\src\inc -Fu. -FEbuild -FUbuild fpcres.pas
if errorlevel 1 (
  echo ERROR: fpcres build failed
  exit /b 1
)
echo FPCRES OK: utils\fpcres\build\fpcres.exe
endlocal
exit /b 0
