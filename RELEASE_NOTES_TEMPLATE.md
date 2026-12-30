# 微光深海桌布 (Lumina Wallpaper Tank) v5.0.0 發行說明

> 可攜式 Windows 64 位元版（Portable Win64 ZIP）— 解壓縮即可啟動，更新過程 100% 保留玩家存檔。

## 下載與首次啟動步驟

1. 下載本頁附件 `LuminaWallpaperTank-v5.0.0-win64.zip` 與（供自動更新驗證用的）`version.json`。
2. **完整解壓縮**至任意純英文或無系統寫入限制的資料夾（例如 `D:\Games\LuminaWallpaperTank\`；請勿在壓縮檔內直接執行，也不要放在 `C:\Program Files`）。
3. 確認系統已安裝：
   - **Microsoft Edge WebView2 Runtime**（Windows 11 通常已內建；Windows 10 若缺失請至微軟官網免費下載 Evergreen Runtime）。
   - **Python 3.12+**（可攜式版首次啟動前，請於遊戲資料夾開啟終端機執行 `pip install -r requirements.txt`）。
4. 雙擊 **`Start_LuminaTank.bat`** 啟動桌布水族箱。

## Windows SmartScreen 提示

由於本專案為獨立免費發行、尚未購買商業數位簽章，首次執行時若跳出「Windows 已保護您的電腦」，請放心點選：
- **「其他資訊」→「仍要執行」**

## 操作速查

- **`Alt+H`**：切換「滑鼠穿透模式」（日常工作不誤觸）與「互動模式」（點選魚隻、造景、商店與設定）。
- **互動模式點擊空白水面**：投放飼料；點擊魚隻開啟個人檔案卡；雙擊魚隻互動慶祝。
- **系統匣退出**：點擊桌面右下角系統匣的微光水箱圖示 → 右鍵選 **「存檔並關閉遊戲」**（會自動原子備份 `save.json` 至 `%APPDATA%\LuminaWallpaperTank\backups\`）。

## 自動更新與存檔安全保證

- 遊戲啟動時會在背景靜默檢查公開 Release 的 `version.json`（3 秒逾時即略過，離線也能順暢遊玩）。
- 套用更新前會自動先備份 `save.json` 到 `%APPDATA%\LuminaWallpaperTank\backups\`，並以 **SHA-256** 嚴格校驗下載檔案；校驗失敗立刻拒絕更新。
- 覆蓋時強制跳過 `save.json`、`config.json`、`*.bak`、`*.tmp`、`.env`，確保你的魚隻、貨幣與造景 100% 完好無損。

## 完整性校驗（SHA-256）

- 請以本頁附件 `version.json` 內的 `sha256` 欄位為準，或執行：

```powershell
Get-FileHash .\LuminaWallpaperTank-v5.0.0-win64.zip -Algorithm SHA256
```
