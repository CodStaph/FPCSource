@echo off
rem install-hooks.cmd - install SDD-Plus git hooks (L2) into .git/hooks
rem usage: run from repo root or from tools dir
setlocal
set "REPO=%~dp0.."
set "HOOKSDIR=%REPO%\.git\hooks"
if not exist "%HOOKSDIR%" mkdir "%HOOKSDIR%"
copy /Y "%REPO%\tools\hooks\commit-msg" "%HOOKSDIR%\commit-msg" >nul
if errorlevel 1 (
  echo FAILED to install commit-msg hook
  exit /b 1
)
echo OK: commit-msg hook installed to .git\hooks\commit-msg
endlocal
exit /b 0
