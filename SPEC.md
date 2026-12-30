# 微光深海桌布 (Lumina Wallpaper Tank) — v5.0.1 完整技術與系統規格書

> **當前版本**：`v5.0.1`（`schema_version = 16`｜Lv.1–150+ 無限深海超越｜3,500 種魚｜17 大分館｜42 隻特殊寵物｜72 件 5 層裝飾｜15 道精選融合食譜｜6 大天賦樹｜18 項成就｜5 大主題水箱｜4 種隨機事件）  
> **GitHub 倉庫**：https://github.com/a4099141169-sudo/Lumina-Wallpaper  
> **測試基準**：`145 passed`（`pytest`）＋ `tools/diagnose_project.py` `OVERALL: PASS`

---

## 1. 專案目錄結構

```text
├── main.py                      # 入口、frozen BASE_DIR、DLL 解鎖與 .NET 設定、協調啟動
├── version.txt                  # 目前發行版本號（5.0.1）
├── requirements.txt             # Python 依賴（pywebview / Pillow / pynput / pystray）
├── Start_LuminaTank.bat         # 原始碼可攜式啟動腳本
├── README.md                    # 玩家下載、操作速查與開發指令總覽
├── SPEC.md                      # 完整技術架構與系統規格書（本文件）
├── FAQ.md                       # 玩家常見問題 Q&A（10 題，與遊戲內設定頁同步）
├── CHANGELOG.md                 # 版本更新歷程
├── RELEASE_NOTES_TEMPLATE.md    # GitHub Releases 發行說明範本
├── .gitignore                   # 嚴格排除 save.json、config.json、.env、dist/、_internal/
├── win32/
│   ├── wallpaper_window.py      # Progman/SHELLDLL_DefView 掛載、跨螢幕座標、穿透切換
│   ├── occlusion_detector.py    # 前景最大化/全螢幕遮擋偵測（自動降為 5 FPS）
│   ├── startup_helper.py        # HKCU Run 開機自啟（優先指向 LuminaWallpaperTank.exe）
│   └── tray_manager.py          # pystray 系統匣（模式/切缸/一鍵收成/時鐘/存檔退出）
├── core/
│   ├── asset_server.py          # 127.0.0.1 本機 HTTP 最佳化圖片伺服器（磁碟快取）
│   ├── input_engine.py          # pynput 隱私鍵鼠監聽、Esc 攔截、Combo/Fever 狀態機
│   ├── progression_manager.py   # Lv.1–150+ 經驗曲線、無限超越階級、解鎖門檻
│   ├── economy_manager.py       # 三層貨幣帳本、每日訂單、每週史詩委託
│   ├── fusion_engine.py         # 3 槽孵化、動態三件矩陣融合、15 道精選 T5 食譜
│   ├── talent_manager.py        # 深淵精華 6 大全域天賦樹（跨水箱永久生效）
│   ├── achievement_manager.py   # 18 項成就徽章與進度追蹤
│   ├── event_engine.py          # 4 種隨機奇遇事件（章魚/海盜蟹/寶箱/幸運漂流瓶）
│   ├── save_manager.py          # 原子存檔、schema v0–v16 無損遷移與 AppData 滾動備份
│   ├── simulation_engine.py     # 核心模擬、雙軌冷卻、42 隻寵物技能、洗色自動出售、批次販售
│   ├── updater.py               # GitHub Releases 檢查、串流進度下載、SHA-256 校驗、安全解壓
│   └── bridge_api.py            # pywebview JS <-> Python 雙向 API 與啟動更新協調
├── data/
│   ├── fish_catalog.json        # 3,500 種魚索引
│   ├── fish_packs/*.json        # 17 大分館魚種擴充包
│   ├── levels_catalog.json      # Lv.1–150 經驗曲線與里程碑
│   ├── pets_catalog.json        # 42 隻特殊寵物與六大流派
│   ├── decor_catalog.json       # 72 件 5 層裝飾與套裝
│   ├── tanks_catalog.json       # 5 大主題水箱定義
│   ├── fusion_recipes.json      # 15 道精選融合食譜
│   ├── talents_catalog.json     # 6 大全域天賦樹
│   └── achievements_catalog.json# 18 項深海成就
├── frontend/
│   ├── vendor/pixi.min.js       # 離線 PixiJS v7.4.2 (2D WebGL)
│   ├── index.html               # 滿版畫布、15 顆全彩工具列、抽屜與彈窗骨架
│   ├── style.css                # 陽光珊瑚島 × 迪士尼奶油海藍果凍繪本風樣式表
│   ├── audio_synth.js           # 可選程序化 Web Audio 音效（預設靜音）
│   ├── fish_dna_renderer.js     # 3,500 種魚程序化水彩 DNA 合成渲染器
│   ├── pixi_mesh_animator.js    # 14 段 SimpleRope S 型游動波浪與貼圖熱替換防護
│   ├── particles.js             # 丁達爾光束、Enter 水波、淨化氣泡、Fever 黃金雨、能量飛光
│   ├── aquascape.js             # 跨雙螢幕獨立滿版背景覆蓋、五層景深與自由造景插槽
│   ├── renderer.js              # 熱載入、事件 PNG 掛載、水彩物品/寵物/裝飾備援生成器
│   ├── ui_overlay.js            # 全部子介面、拖拽檔案卡、懸浮提示、更新彈窗與橋接
│   └── bubble_digits/*.png      # 0–9 泡泡立體連擊數字圖檔
├── assets/
│   ├── app_icon.ico             # 執行檔專屬多尺寸圖示（16–256px）
│   ├── assets_manifest.json     # 手繪素材清單
│   ├── tanks/                   # 主題水箱背景 PNG
│   ├── fish/                    # 魚隻手繪去背 PNG
│   ├── pets/                    # 特殊寵物去背 PNG
│   ├── decor/                   # 裝飾品去背 PNG
│   ├── events/                  # 4 種隨機事件去背 PNG（章魚/海盜蟹/寶箱/漂流瓶）
│   └── items/                   # 7 張手繪素材去背 PNG（自動掃描擴充，其餘走水彩備援）
├── tools/
│   ├── build_release.py         # 一鍵測試＋診斷＋PyInstaller .exe 打包＋安全審計
│   ├── updater_trampoline.bat   # 等待退場、預先備份 save.json、排除清單覆蓋與重啟腳本
│   ├── diagnose_project.py      # 健康診斷、效能基準與零純黑掃描
│   ├── validate_catalog.py      # 檢核所有 JSON 擴充包完整性
│   ├── check_assets.py          # 檢查 assets/ 素材缺漏與去背留白
│   ├── create_mod_pack.py       # 擴充包建立輔助腳本
│   └── stress_test_72h.py       # 72 小時多水箱長時穩定壓測
└── tests/                       # 145 項單元與整合測試（嚴格隔離於 tmp_path）
```

---

## 2. 美術風格、渲染與 Win11 24H2 桌面層架構

- **統一視覺語言**：全介面採用 **陽光珊瑚島 × 迪士尼奶油海藍果凍繪本風**（亮彩遊樂園 15 顆全彩 SVG 頂部工具列、奶油象牙白 × 淺海藍磨砂卡片、亮海藍標題緞帶、蜂蜜金／潟湖青／薄荷綠／草莓珊瑚立體果凍按鈕）。
- **品質鐵律**：全面禁用純黑描邊、禁止高耗能 `shadowBlur`、禁止 Emoji 充當 UI 圖示；所有互動面板與提示卡在 `Alt+H` 穿透模式下 100% 隱藏（僅保留可選桌面微光時鐘與浮動連擊數字）。
- **跨解析度多螢幕適應**：`aquascape.js` 為每台螢幕獨立執行 `cover` 滿版背景覆蓋，避免異解析度雙螢幕其中一邊被裁切；頂部工具列、狀態 HUD 與浮動檔案卡皆錨定主螢幕並避開工作列安全邊距。
- **高效能資產管線**：`core/asset_server.py` 透過 `127.0.0.1` 隨機連接埠供應 `/frontend/*` 與 `/opt-asset/<cat>/<file>`（支援 `fish`、`pets`、`decor`、`tanks`、`events`、`items`），自動裁切透明留白並以磁碟快取加速；`items` 縮圖上限 `256px`、其餘精靈 `512px`、背景寬度 `2560px`。
- **Win11 24H2 跨進程互動橋接**：針對掛載於 `Progman` 下方未聚焦 WebView2 的游標與按鍵限制，所有懸浮提示（寵物升級預覽、工具列動態圖示、融合素材缺件來源魚）、魚隻檔案卡拖曳、`Esc` 關閉與按鈕點擊皆同時支援原生 DOM 事件與 `LuminaBridge.onNativeMouse` / `onNativeEscape`。
- **貼圖安全熱替換與遮擋降載**：採「先換新貼圖、再回收無人引用舊貼圖」防止魚隻閃白；前景全螢幕或最大化遮擋時自動降為 `5 FPS`。

---

## 3. 核心遊戲系統（v5.0.1）

| 系統 | 主要規格與玩家體驗 |
| --- | --- |
| **觀賞魚商店** | 3,500 種魚 / 17 大分館、搜尋、價格／時薪排序、僅已解鎖篩選、購買前完整情報預覽；內建「**原色自動出售**」與「**異色自動出售**」兩個獨立開關（純洗水晶模式，自動出售仍先登錄圖鑑，水晶永遠保留，並具最後 1 條魚保護） |
| **變異與成長階段** | 異色（`shiny`，1.5×，基礎 4%）與水晶（`crystal`，2.0×，基礎 2%，一般魚 Lv.45 開放）於購買／孵化當下決定並立即登錄圖鑑；成魚達標進階皇冠（`crown`，2.5×），皇冠可留缸昇華星輝（`astral`，3.5×，需 15 珍珠）、分支進化或放歸換深淵精華 |
| **魚隻個人檔案卡** | 預設顯示於主螢幕中央、可自由拖曳、按 `Esc` 關閉；支援自訂暱稱、領養日期／陪伴天數、即時倒數、手動投餵、時光發條加速、留缸昇華、分支進化、跨缸移動、販售與放歸 |
| **飼料工坊 & 物理** | `Lv.1–10` 提升縮時與減少冷卻；飼料掉落至缸底後**永久保留不消失**，等待魚兒自行覓食 |
| **42 隻特殊寵物** | 六大流派被動與主動技能，`Lv.1–20` 升級與真實數值成長；滑鼠懸浮升級按鈕即時顯示「目前 → 升級後」能力對照與里程碑外觀預覽卡；支援 3 組羈絆光環 |
| **5 大主題水箱 & 魚群名冊** | 單缸獨立擴容（魚位 `+5` / 寵槽 `+2`）；水箱分頁上方顯示水箱卡片、下方為自動換排圖像化「魚群名冊」，支援點選多隻魚後**一鍵批次販售淘汰**（保留最後 1 條魚保護與兩段式確認） |
| **72 件裝飾 & 自由造景** | 5 層景深、套裝共鳴與 3 組造景預設槽；獨立「自由造景模式」支援同款重複購買、拖曳、縮放（`55%–165%`）與水平翻轉 |
| **寶物融合實驗室** | 3 槽平行孵化、動態三件融合矩陣與 15 道精選 T5 食譜；背包與食譜全圖像化（`assets/items/*.png` 優先＋多造型水彩備援），滑鼠懸浮缺件／素材顯示 **取得來源魚預覽圖、階層、解鎖等級、掉落週期與本缸持有狀態** |
| **訂單、天賦、成就與圖鑑** | 每日商人訂單（含圖像）、每週史詩委託（產出深淵精華）、6 大深海全域天賦樹、18 項成就徽章、圖鑑收藏里程碑、近 7 日敲擊 SVG 趨勢圖 |
| **4 種隨機奇遇事件** | 淘氣小章魚、海盜蟹、漂流深海寶箱、幸運瓶中信（全面接通 `assets/events/*.png` 手繪實圖） |

---

## 4. 鍵鼠連動與隱私規範

- **隱私鐵律**：全域監聽僅記錄事件類型、時間戳與頻率，絕不記錄任何按鍵明文或輸入法字元。
- **權重表**：
  - 一般敲擊：`1.0`（上限 `12/s`），全缸 `-1.5s`、飼料條 `+1`，Combo 窗口 `2.5s`。
  - Combo 倍率：`10 -> 1.2x`、`30 -> 1.5x`（自動灑飼料）、`60 -> 2.0x`、`100 -> 3.0x`（觸發 `15s` Fever 黃金飼料雨，冷卻 `90s`）。
  - `Enter` 終結技（`Combo >= 5`）：鎖定最接近產出魚隻推進 `30–180s`；`Combo >= 25` 具 `15%` 暴擊直接產出機率。
  - `Backspace / Delete`：`0.6`（上限 `6/s`），累積淨化能量、擦除青苔並提升水質。
  - 快捷鍵（`Ctrl+C/V/S/Z`、`Alt+Tab`）：`2.5`（同鍵冷卻 `3s`），連動跨缸加速／融合加速／代收寵物。
  - 滑鼠點擊：`0.8`（上限 `8/s`），全缸 `-1.0s`、飼料條 `+0.8`。
  - 滑鼠滾輪：每 `5` 格觸發 `5s` 深海洋流。
  - 長距離移動：每 `3,000px`（冷卻 `5s`）獲得 `2.0 IE` 並充能磁力海星。

---

## 5. 存檔安全規範（`schema_version = 16`）

- 寫入流程：`save.tmp` → JSON 完整性驗證 → 舊檔複製為 `save.bak` → `os.replace` 原子取代 `save.json`。
- 啟動時若 `save.json` 損毀或缺失，自動從 `save.bak` 復原並執行 `migrate_save(data)`（支援 `schema v0 → v16` 無損升級）。
- 手動存檔、設定頁備份與系統匣「存檔並關閉遊戲」額外寫入 `%APPDATA%\LuminaWallpaperTank\backups\`（滾動保留最新 5 份）。

---

## 6. 免安裝 `.exe` 打包與自動更新閉環

- **免解除封鎖即開即玩**：
  - `tools/build_release.py --exe` 使用 PyInstaller 產出 `LuminaWallpaperTank.exe`＋`_internal/`，將 `frontend/`、`data/`、`assets/`、`tools/updater_trampoline.bat` 與 `version.txt` 置於同層目錄，並自動附帶 `LuminaWallpaperTank.exe.config`（啟用 `.NET Framework loadFromRemoteSources="true"`）。
  - `main.py` 在載入 `webview` 前自動執行 `_unblock_runtime_dlls()` 清除下載檔的 Windows `:Zone.Identifier` 標記，並綁定 `PYTHONNET_NETFX_CONFIG_FILE`，確保瀏覽器下載或 OneDrive 解壓縮後可直接雙擊啟動。
- **啟動自動更新彈窗與存檔 100% 防護**：
  - 啟動背景靜默檢查 `a4099141169-sudo/Lumina-Wallpaper` 最新 Release 的 `version.json`（3 秒逾時即略過、離線不卡啟動）。
  - 發現新版自動切換至互動模式並彈出陽光繪本風更新視窗，提供 **「立即下載並更新」**（256 KB 分塊即時進度條、`180s` 逾時）與 **「跳過更新」**（本次切回穿透，下次啟動仍會再詢問）。
  - 更新前嚴格驗證 **SHA-256**，校驗失敗即拒絕套用；`tools/updater_trampoline.bat` 等待主程式退出後先備份 `save.json` 至 AppData，再透過 `robocopy /XF save.json config.json *.bak *.tmp .env .env.*` 覆蓋更新並自動重啟。
