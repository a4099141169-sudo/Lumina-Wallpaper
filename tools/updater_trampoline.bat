@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

set "PAYLOAD_DIR=%~1"
if "%PAYLOAD_DIR%"=="" set "PAYLOAD_DIR=%TEMP%\lumina_update\payload"

set "TARGET_DIR=%~2"
if "%TARGET_DIR%"=="" set "TARGET_DIR=%~dp0.."

set "WAIT_PID=%~3"
set "RELAUNCH_MODE=%~4"

if not "%LUMINA_UPDATE_LOG%"=="" (
    set "LOG_FILE=%LUMINA_UPDATE_LOG%"
) else (
    set "LOG_DIR=%APPDATA%\LuminaWallpaperTank"
    if not exist "!LOG_DIR!" mkdir "!LOG_DIR!" >nul 2>&1
    set "LOG_FILE=!LOG_DIR!\updater.log"
)

for %%I in ("%LOG_FILE%") do if not exist "%%~dpI" mkdir "%%~dpI" >nul 2>&1
call :log "Updater started. target=%TARGET_DIR% payload=%PAYLOAD_DIR% pid=%WAIT_PID% mode=%RELAUNCH_MODE%"

if not "%WAIT_PID%"=="" (
    call :log "Waiting for PID %WAIT_PID% to exit..."
    set /a WAIT_TRIES=0
    :wait_loop
    tasklist /FI "PID eq %WAIT_PID%" /FO CSV /NH 2>nul | findstr /C:",\"%WAIT_PID%\"," >nul
    if not errorlevel 1 (
        set /a WAIT_TRIES+=1
        if !WAIT_TRIES! GEQ 8 (
            call :log "PID %WAIT_PID% still alive after 8 checks; forcing termination..."
            taskkill /PID %WAIT_PID% /T /F >nul 2>&1
            ping -n 3 127.0.0.1 >nul
            goto :after_wait
        )
        ping -n 2 127.0.0.1 >nul
        goto :wait_loop
    )
    :after_wait
    call :log "PID %WAIT_PID% wait complete (tries=!WAIT_TRIES!)."
) else (
    call :log "No WAIT_PID given; brief settle pause..."
    ping -n 2 127.0.0.1 >nul
)

if /I not "%RELAUNCH_MODE%"=="no_relaunch" (
    tasklist /FI "IMAGENAME eq LuminaWallpaperTank.exe" /FO CSV /NH 2>nul | findstr /I /C:"LuminaWallpaperTank.exe" >nul
    if not errorlevel 1 (
        call :log "Residual LuminaWallpaperTank.exe detected; terminating to release DLL locks..."
        taskkill /IM LuminaWallpaperTank.exe /T /F >nul 2>&1
        ping -n 3 127.0.0.1 >nul
    )
)

if not exist "%PAYLOAD_DIR%" (
    call :log "ERROR: No staged payload found at %PAYLOAD_DIR%"
    exit /b 1
)

if not exist "%TARGET_DIR%" (
    call :log "ERROR: Target directory not found: %TARGET_DIR%"
    exit /b 1
)

if exist "%TARGET_DIR%\save.json" (
    if not "%LUMINA_BACKUP_DIR%"=="" (
        set "BACKUP_DIR=%LUMINA_BACKUP_DIR%"
    ) else (
        set "BACKUP_DIR=%APPDATA%\LuminaWallpaperTank\backups"
    )
    if not exist "!BACKUP_DIR!" mkdir "!BACKUP_DIR!" >nul 2>&1
    set "BAK_NAME=save_pre_update_%RANDOM%_%RANDOM%.json"
    copy /Y "%TARGET_DIR%\save.json" "!BACKUP_DIR!\!BAK_NAME!" >nul
    if errorlevel 1 (
        call :log "WARNING: Pre-update save backup failed, continuing with /XF protection."
    ) else (
        call :log "Backed up save.json to !BACKUP_DIR!\!BAK_NAME!"
    )
)

call :log "Running robocopy with /XF save/config/secrets protection..."
robocopy "%PAYLOAD_DIR%" "%TARGET_DIR%" /E /IS /IT /XF save.json config.json *.bak *.tmp .env .env.* /XD .git __pycache__ .pytest_cache /R:2 /W:1 >>"%LOG_FILE%" 2>&1
set "RC=%ERRORLEVEL%"
if %RC% GEQ 8 (
    call :log "ERROR: robocopy failed with exit code %RC%"
    exit /b %RC%
)
call :log "robocopy completed with exit code %RC%"

if /I "%RELAUNCH_MODE%"=="no_relaunch" (
    call :log "Update complete - no_relaunch mode."
    exit /b 0
)

call :log "Relaunching Lumina Wallpaper Tank..."
if exist "%TARGET_DIR%\LuminaWallpaperTank.exe" (
    start "" /D "%TARGET_DIR%" "%TARGET_DIR%\LuminaWallpaperTank.exe"
) else if exist "%TARGET_DIR%\Start_LuminaTank.bat" (
    start "" /D "%TARGET_DIR%" "%TARGET_DIR%\Start_LuminaTank.bat"
)

if exist "%PAYLOAD_DIR%" rmdir /S /Q "%PAYLOAD_DIR%" >nul 2>&1
call :log "Update finished cleanly."
exit /b 0

:log
echo [%DATE% %TIME%] %~1>>"%LOG_FILE%"
exit /b 0
