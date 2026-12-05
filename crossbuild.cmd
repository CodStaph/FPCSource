@echo off
rem crossbuild.cmd -- build i386-win32 cross compiler + cross RTL (M2, E2-2)
rem Runs the FPC cross-CPU cycle (compiler\Makefile cross cycle):
rem   stage 1  bootstrap 3.2.2 builds native RTL + native compiler (pp.exe)
rem   stage 2  pp.exe rebuilds native RTL, then builds the cross compiler
rem            PPC_TARGET=i386 -> compiler\ppcross386.exe
rem   stage 3  ppcross386 builds the i386-win32 RTL (rtl\units\i386-win32)
rem NoNativeBinaries=1 skips the trailing native compiler rebuild so the
rem fixed-point ppcx64.exe is left untouched (native RTL is churned by
rem stage 1/2; re-run build.cmd afterwards to restore it).
rem Note: the native make cycle's tempclean removes ppcrossx64.exe only,
rem so ppcross386.exe survives later native builds.
rem Run via cmd from repo root:  crossbuild.cmd
setlocal
set "SRCDIR=%~dp0"
set "BOOT=D:/systool/Lazarus4.8/fpc/3.2.2/bin/x86_64-win64/ppcx64.exe"
set "FPCBINDIR=D:/systool/Lazarus4.8/fpc/3.2.2/bin/x86_64-win64"
set "GNUBIN=D:/systool/Git/usr/bin"
set "GNULOCAL=%SRCDIR%tools\gnu"
set "MAKE=%FPCBINDIR%/make.exe"

if not exist "%BOOT%" (
  echo ERROR: bootstrap compiler not found: %BOOT%
  exit /b 2
)
if not exist "%MAKE%" (
  echo ERROR: make not found: %MAKE%
  exit /b 2
)
if not exist "%GNUBIN%\pwd.exe" (
  echo ERROR: GNU utils not found in %GNUBIN%
  exit /b 2
)

rem native pwd.exe (BASEDIR correctness, see build.cmd)
if not exist "%GNULOCAL%\pwd.exe" (
  if not exist "%GNULOCAL%" mkdir "%GNULOCAL%"
  echo === CROSS: build native pwd helper ===
  "%BOOT%" -FE%GNULOCAL% %SRCDIR%tools\gnu\pwd.pas
  if errorlevel 1 ( echo ERROR: pwd build failed & exit /b 1 )
)

set "PATH=%GNULOCAL%;%GNUBIN%;%FPCBINDIR%;%PATH%"
cd /d "%SRCDIR%compiler"

echo === M2 CROSS CYCLE: CPU_TARGET=i386 OS_TARGET=win32 NoNativeBinaries=1 ===
"%MAKE%" cycle "CPU_TARGET=i386" "OS_TARGET=win32" "NoNativeBinaries=1" "FPC=%BOOT%"
if errorlevel 1 (
  echo ERROR: cross cycle failed
  exit /b 1
)

echo === M2 CROSS VERIFY ===
if not exist ppcross386.exe (
  echo ERROR: ppcross386.exe not found after cycle
  exit /b 1
)
if not exist ..\rtl\units\i386-win32\system.ppu (
  echo ERROR: i386-win32 RTL (system.ppu) not found after cycle
  exit /b 1
)
echo CROSS OK: compiler\ppcross386.exe + rtl\units\i386-win32\system.ppu
echo === M2 CROSS BUILD DONE ===
endlocal
exit /b 0
