@echo off
rem build.cmd -- M1: FPC bootstrap cycle (stage1/2/3 + RTL) and fixed point check
rem Anchor: plan FPC-SDD development schedule M1 (E1-1/E1-2), 2026-12-05
rem Environment (verified 2026-12-05):
rem   BOOT    = FPC 3.2.2 ppcx64 (bundled with Lazarus 4.8)
rem   MAKE    = GNU make (bundled with FPC 3.2.2)
rem   GNUBIN  = Git for Windows usr\bin (cp/rm/mv/cmp/diff; the makefiles
rem             hard-require the "GNU utils package", see compiler\Makefile)
rem   GNULOCAL= tools\gnu: native pwd.exe is built here on demand. The msys
rem             pwd prints POSIX /d/... paths which native ppcx64 cannot
rem             consume (BASEDIR comes from pwd output, Makefile line 77).
rem All paths are space-free; forward slashes keep make/sh/cmd happy.
rem Run via cmd:  build.cmd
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

rem native pwd.exe build (must happen before PATH is modified)
if not exist "%GNULOCAL%\pwd.exe" (
  if not exist "%GNULOCAL%" mkdir "%GNULOCAL%"
  echo === M1 BUILD native pwd helper ===
  "%BOOT%" -FE%GNULOCAL% %SRCDIR%tools\gnu\pwd.pas
  if errorlevel 1 (
    echo ERROR: failed to build native pwd.exe
    exit /b 1
  )
)

set "PATH=%GNULOCAL%;%GNUBIN%;%FPCBINDIR%;%PATH%"
cd /d "%SRCDIR%compiler"

echo === M1 CYCLE: make cycle FPC=%BOOT% ===
"%MAKE%" cycle "FPC=%BOOT%"
if errorlevel 1 (
  echo ERROR: make cycle failed
  exit /b 1
)

echo === M1 FIXEDPOINT ^(official^): cmp -i218 ppc3.exe ppcx64.exe ===
if not exist ppc3.exe (
  echo ERROR: ppc3.exe not found after cycle
  exit /b 1
)
if not exist ppcx64.exe (
  echo ERROR: ppcx64.exe not found after cycle
  exit /b 1
)
"%GNUBIN%\cmp.exe" -i218 ppc3.exe ppcx64.exe
if errorlevel 1 (
  echo ERROR: fixed point check failed ^(cmp -i218^)
  exit /b 1
)
echo FIXEDPOINT OK: ppc3.exe and ppcx64.exe identical after first 218 bytes

echo === M1 SHA256 ===
certutil -hashfile ppc3.exe SHA256
certutil -hashfile ppcx64.exe SHA256
echo === M1 BUILD OK ===
endlocal
exit /b 0
