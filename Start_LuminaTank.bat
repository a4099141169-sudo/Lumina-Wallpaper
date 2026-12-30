@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

set "PYW="

for /f "delims=" %%I in ('where pythonw 2^>nul') do call :pick_pyw "%%I"
if defined PYW goto :launch

if exist "%LOCALAPPDATA%\Programs\Python\Python312\pythonw.exe" set "PYW=%LOCALAPPDATA%\Programs\Python\Python312\pythonw.exe"
if defined PYW goto :launch

for /f "delims=" %%I in ('where pyw 2^>nul') do if not defined PYW set "PYW=%%I"
if defined PYW goto :launch

echo [錯誤] 找不到 Python 3.12（pythonw.exe）。
echo 請前往 https://www.python.org/downloads/ 安裝 Python 3.12（勾選 Add Python to PATH），
echo 並在遊戲資料夾執行：pip install -r requirements.txt
echo 若尚未安裝 Microsoft Edge WebView2 Runtime，也請一併安裝後再啟動。
pause
exit /b 1

:pick_pyw
if defined PYW goto :eof
echo %~1 | find /I "WindowsApps" >nul
if errorlevel 1 set "PYW=%~1"
goto :eof

:launch
if not exist "%~dp0main.py" goto :missing_main
start "" "%PYW%" "%~dp0main.py"
exit /b 0

:missing_main
echo [錯誤] 找不到主程式 main.py，請確認已完整解壓縮發行檔。
pause
exit /b 1
