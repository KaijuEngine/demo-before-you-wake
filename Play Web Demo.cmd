@echo off
setlocal
rem Separate profile so a running browser cannot swallow the GPU selection flag.
set "EDGE=%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"
if not exist "%EDGE%" set "EDGE=%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"
if not exist "%EDGE%" set "EDGE=%LOCALAPPDATA%\Microsoft\Edge\Application\msedge.exe"
if not exist "%EDGE%" (
  echo This demo launcher needs Microsoft Edge.
  pause
  exit /b 1
)
set "GAME=https://kaijuengine.github.io/kaiju-web-games/Before%%20You%%20Wake/"
set "PROFILE=%LOCALAPPDATA%\Kaiju\BeforeYouWake-WebDemo"
if /i "%~1"=="--check" (
  echo "%EDGE%" --force-high-performance-gpu --user-data-dir="%PROFILE%" --app="%GAME%"
  exit /b 0
)
start "" "%EDGE%" --force-high-performance-gpu --no-first-run --no-default-browser-check --user-data-dir="%PROFILE%" --app="%GAME%"
