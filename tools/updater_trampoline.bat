@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

set "PAYLOAD_DIR=%~1"
if "%PAYLOAD_DIR%"=="" set "PAYLOAD_DIR=%TEMP%\lumina_update\payload"

set "TARGET_DIR=%~2"
if "%TARGET_DIR%"=="" set "TARGET_DIR=%~dp0.."

set "WAIT_PID=%~3"
set "RELAUNCH_MODE=%~4"

if not "%WAIT_PID%"=="" (
    echo [Lumina Updater] Waiting for process PID %WAIT_PID% to exit...
    set /a WAIT_TRIES=0
    :wait_loop
    tasklist /FI "PID eq %WAIT_PID%" /NH 2>nul | find "%WAIT_PID%" >nul
    if not errorlevel 1 (
        set /a WAIT_TRIES+=1
        if !WAIT_TRIES! GEQ 20 (
            echo [Lumina Updater] Timed out waiting for PID %WAIT_PID% to exit.
            exit /b 2
        )
        ping -n 2 127.0.0.1 >nul
        goto :wait_loop
    )
) else (
    echo [Lumina Updater] Waiting for main process to exit...
    ping -n 2 127.0.0.1 >nul
)

if not exist "%PAYLOAD_DIR%" (
    echo [Lumina Updater] No staged payload found at "%PAYLOAD_DIR%"
    exit /b 1
)

if not exist "%TARGET_DIR%" (
    echo [Lumina Updater] Target directory not found: "%TARGET_DIR%"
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
        echo [Lumina Updater] WARNING: Pre-update save backup failed, continuing with /XF protection.
    ) else (
        echo [Lumina Updater] Backed up save.json to "!BACKUP_DIR!\!BAK_NAME!"
    )
)

echo [Lumina Updater] Applying update payload without touching save, config, or secrets...
robocopy "%PAYLOAD_DIR%" "%TARGET_DIR%" /E /IS /IT /XF save.json config.json *.bak *.tmp .env .env.* /XD .git __pycache__ .pytest_cache /R:3 /W:1 >nul
set "RC=%ERRORLEVEL%"
if %RC% GEQ 8 (
    echo [Lumina Updater] Copy failed with robocopy exit code %RC%
    exit /b %RC%
)

if /I "%RELAUNCH_MODE%"=="no_relaunch" (
    echo [Lumina Updater] Update complete - no_relaunch mode.
    exit /b 0
)

echo [Lumina Updater] Relaunching Lumina Wallpaper Tank...
if exist "%TARGET_DIR%\LuminaWallpaperTank.exe" (
    start "" "%TARGET_DIR%\LuminaWallpaperTank.exe"
) else if exist "%TARGET_DIR%\Start_LuminaTank.bat" (
    start "" "%TARGET_DIR%\Start_LuminaTank.bat"
)
exit /b 0
