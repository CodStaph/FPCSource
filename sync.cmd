@echo off
rem sync.cmd -- SDD-Plus weekly sync window (plan section 6.1, M2/E2-1)
rem Window 1) pipeline: fetch -> classify -> merge -> rebuild -> fixedpoint
rem            -> corpus -> window report (tools/sync-report.py)
rem Run via cmd from repo root:  sync.cmd
rem Preconditions: clean working tree on sdd/engagement; hooks installed.
setlocal
set "SRCDIR=%~dp0"
set "PY=D:/systool/ComfyUI/.venv/Scripts/python.exe"
cd /d "%SRCDIR%"

rem 0. precondition: clean working tree (branch switch safety)
if not exist .temp mkdir .temp
git status --porcelain > .temp\sync-status.txt
findstr /R "." .temp\sync-status.txt > nul
if not errorlevel 1 (
  echo ERROR: working tree not clean -- commit or stash before sync window:
  type .temp\sync-status.txt
  exit /b 1
)

rem 1. record old state, fast-forward local main ref via fetch refspec.
rem    NO branch switching: git switch would remove engagement-only files
rem    (including this very script) from the working tree. Fetching into
rem    the non-checked-out main branch keeps it fast-forward-only: a
rem    non-ff update is refused by git, preserving the protection rule.
for /f %%i in ('git rev-parse main') do set "OLD_MAIN=%%i"
git fetch origin main:main
if errorlevel 1 ( echo ERROR: fetch fast-forward main failed & exit /b 1 )
for /f %%i in ('git rev-parse main') do set "NEW_MAIN=%%i"

rem 2. merge upstream into engagement, keep task boundary (--no-ff)
git merge main --no-ff
if errorlevel 1 ( echo ERROR: engagement merge failed & exit /b 1 )

rem 4. rebuild + fixed point (always: re-verifies determinism)
if not exist .temp mkdir .temp
echo === SYNC: rebuild + fixedpoint (build.cmd) ===
call build.cmd > .temp\window-build.log 2>&1
set "BUILD_RC=%ERRORLEVEL%"
cd /d "%SRCDIR%"
findstr /C:"M1 CYCLE" /C:"FIXEDPOINT" /C:"SHA256" /C:"M1 BUILD OK" /C:"ERROR" .temp\window-build.log

rem 5. corpus run on rebuilt compiler
echo === SYNC: corpus run ===
"%PY%" tools\corpus-run.py --ppc compiler\ppcx64.exe --rtl rtl\units\x86_64-win64 > .temp\window-corpus.log 2>&1
set "CORPUS_RC=%ERRORLEVEL%"
type .temp\window-corpus.log

rem 6. window report
"%PY%" tools\sync-report.py --window --old %OLD_MAIN% --new %NEW_MAIN% --build-log .temp\window-build.log --corpus-log .temp\window-corpus.log --build-rc %BUILD_RC% --corpus-rc %CORPUS_RC%
if errorlevel 2 ( echo ERROR: report failed & exit /b 1 )

echo === SYNC WINDOW DONE (build_rc=%BUILD_RC% corpus_rc=%CORPUS_RC%) ===
endlocal
exit /b 0
