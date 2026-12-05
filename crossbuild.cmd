@echo off
rem crossbuild.cmd -- build i386-win32 cross compiler + cross RTL (M2, E2-2)
rem Runs the FPC cross-CPU cycle (compiler\Makefile cross cycle):
rem   stage 1  bootstrap 3.2.2 builds native RTL + native compiler (pp.exe)
rem   stage 2  pp.exe rebuilds native RTL, then builds the cross compiler
rem            PPC_TARGET=i386 -^> compiler\ppcross386.exe
rem NoNativeBinaries=1 keeps the fixed-point native ppcx64.exe untouched
rem AND (side effect, see Makefile line 388) sets CROSSINSTALL=1 which
rem makes the cycle skip its stage 3 -- therefore the i386-win32 RTL is
rem built EXPLICITLY right after the cycle via the rtl target, which is
rem exactly what the cycle's skipped stage 3 would have done.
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

echo === M2 CROSS CYCLE: CPU_TARGET=i386 OS_TARGET=win32 ===
rem LOCALOPT=-dFPC_SOFT_FPUX80: a win64 x86_64 host cannot cross-compile to
rem i386 with native 80-bit extended (fpcdefs.inc line 438 raises a user
rem error; the build system excludes i386 from FULL_TARGETS unless this
rem soft emulation define is present, see compiler Makefile EXCLUDE_80BIT).
rem The compiler then uses the sfpux80 software x80 unit instead.
"%MAKE%" cycle "CPU_TARGET=i386" "OS_TARGET=win32" "NoNativeBinaries=1" "LOCALOPT=-dFPC_SOFT_FPUX80" "FPC=%BOOT%"
if errorlevel 1 (
  echo ERROR: cross cycle failed
  exit /b 1
)

echo === M2 CROSS RTL: i386-win32 units via ppcross386 ===
rem Equivalent of the cycle's skipped stage 3 (rtlclean not needed: fresh dir)
"%MAKE%" "FPC=D:/systool/FPCSource/compiler/ppcross386.exe" "CPU_TARGET=i386" "OS_TARGET=win32" "CYCLELEVEL=3" rtl
if errorlevel 1 (
  echo ERROR: i386-win32 RTL build failed
  exit /b 1
)

echo === M2 CROSS VERIFY ===
if not exist ppcross386.exe (
  echo ERROR: ppcross386.exe not found after cycle
  exit /b 1
)
if not exist ..\rtl\units\i386-win32\system.ppu (
  echo ERROR: i386-win32 RTL system.ppu not found after build
  exit /b 1
)
echo CROSS OK: compiler\ppcross386.exe + rtl\units\i386-win32\system.ppu
echo === M2 CROSS BUILD DONE ===
endlocal
exit /b 0
