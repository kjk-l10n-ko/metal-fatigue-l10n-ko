@echo off
setlocal
rem Double-click launcher for the Metal Fatigue WOW64 debug logger.
rem Optional first argument: another game folder (default ..\build\testgame).
set "SCRIPT=%~dp0dbgrun.py"
set "GAME=%~1"
if "%GAME%"=="" set "GAME=%~dp0..\build\testgame"
set "LOGDIR=%~dp0..\build\dbg"
if not exist "%LOGDIR%" mkdir "%LOGDIR%"
for /f %%I in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd_HHmmss"') do set "TS=%%I"
set "LOG=%LOGDIR%\mfatigue_%TS%.log"
echo Game folder: %GAME%
echo Log file:    %LOG%
echo.
py -3 "%SCRIPT%" "%GAME%" "%LOG%"
echo.
echo dbgrun exited with code %ERRORLEVEL%
pause
