# 微光深海桌布 (Lumina Wallpaper Tank) — v0.1 核心架構規格書

> **版本鎖定**：v4.7（`schema_version = 16`｜Lv.1–150+ 無限深海超越｜3,500 種魚｜17 大分館｜42 隻特殊寵物｜72 件 5 層裝飾｜18 項成就｜5 大主題水箱）  
> **總設計書**：`《微光深海桌布 (Lumina Wallpaper Tank)》長線養成總設計書與 Antigravity 分階段開發藍圖.md`

## 1. 目錄結構
```text
├── main.py                      # 入口、執行緒協調與乾淨資源釋放
├── SPEC.md                      # v0.1 技術與資料規格書
├── requirements.txt             # Python 依賴
├── win32/
│   ├── wallpaper_window.py      # HWND_BOTTOM, WS_EX_TOOLWINDOW, Click-Through 切換
│   ├── occlusion_detector.py    # 前景最大化/全螢幕遮擋偵測（60 FPS ⇄ 5 FPS）
│   └── tray_manager.py          # pystray 系統匣（切換模式/重掃素材/重置存檔/離開）
├── core/
│   ├── input_engine.py          # pynput 隱私監聽、輸入權重、Combo/Fever 狀態機
│   ├── progression_manager.py   # Lv.1–10 慢養經驗曲線、解鎖門檻與槽位上限
│   ├── economy_manager.py       # 三層貨幣帳本、每日 3 筆基礎商人訂單
│   ├── save_manager.py          # save.tmp → 驗證 → save.bak → save.json 與 schema 遷移
│   ├── simulation_engine.py     # 雙軌冷卻計時、4 隻寵物技能、水質淨化、離線結算
│   └── bridge_api.py            # pywebview JS <-> Python 雙向通訊 API
├── data/
│   ├── fish_catalog.json        # 魚包索引
│   ├── fish_packs/v01_base_t1.json # 15 種 T1 入門魚
│   ├── levels_catalog.json      # Lv.1–10 經驗曲線與里程碑獎勵
│   ├── pets_catalog.json        # 4 隻 v0.1 核心特殊寵物
│   ├── decor_catalog.json       # 10 件初期分層裝飾
│   └── tanks_catalog.json       # 水箱 1：晨光淺海礁
├── frontend/
│   ├── vendor/pixi.min.js       # 離線 PixiJS v7.4.2 (2D WebGL)
│   ├── index.html               # 滿版容器與極簡隱藏 UI
│   ├── style.css                # 暖玻璃質感樣式與右下角膠囊提示
│   ├── pixi_mesh_animator.js    # 14 段 SimpleRope 魚身波浪變形與焦散 Shader
│   ├── particles.js             # 丁達爾光束、Enter 水波、淨化氣泡、Fever 黃金雨
│   ├── aquascape.js             # 水箱 1 五層景深與裝飾插槽
│   ├── renderer.js              # 熱載入控制器與迪士尼水彩風 Fallback 紋理生成器
│   └── ui_overlay.js            # 互動模式頂部商店/寵物/訂單/裝飾列與橋接
├── assets/
│   ├── assets_manifest.json     # 30 張手繪素材清單
│   ├── tanks/ fish/ pets/ decor/
├── tools/
│   └── check_assets.py          # 素材缺漏、白邊與 Alpha 裁切檢查工具
└── tests/
    └── test_v01_core.py         # 核心邏輯與存檔復原 pytest 單元測試
```

## 2. 美術與渲染鐵律
- **風格**：迪士尼 2D 動畫 ×《珊瑚島》手繪水粉厚塗；全面禁用純黑硬線（`#000000`）、塑膠 Flash 向量、Emoji 與高耗能 `shadowBlur`。
- **網格變形**：`PIXI.SimpleRope`（14 個水平頂點）驅動 S 型游動波浪、尾鰭擺動與轉向彈性壓扁；無論是外部 PNG 或 Fallback 水彩貼圖皆共用同一骨架管線。
- **焦散光網**：自訂輕量 WebGL Fragment Shader (`CausticsFilter`) 投射於沙地與中層景觀。
- **熱載入 Fallback**：系統匣「重新掃描 assets 素材」可即時重新掃描並熱替換 PNG，無須重啟或重置魚隻位置。

## 3. 鍵鼠權重與雙軌產出
- **隱私鐵律**：僅記錄事件類型、時間戳與頻率，絕不記錄按鍵明文或輸入法字元。
- **權重表**：
  - 一般敲擊：`1.0`（上限 `12/s`），全缸 `-1.5s`、飼料條 `+1`，Combo 窗口 `2.5s`。
  - Combo 倍率：`10 -> 1.2x`、`30 -> 1.5x`（自動灑飼料）、`60 -> 2.0x`、`100 -> 3.0x`（觸發 `15s` Fever 黃金飼料雨，冷卻 `90s`）。
  - Enter 終結技（`Combo >= 5`）：推進最接近產出魚隻 `30–180s`；`Combo >= 25` 有 `15%` 機率暴擊直接產出。
  - Backspace/Delete：`0.6`（上限 `6/s`），累積淨化能量、擦除青苔並提升水質。
  - 快捷鍵（`Ctrl+C/V/S/Z`, `Alt+Tab`）：`2.5`（同鍵冷卻 `3s`）。
  - 滑鼠點擊：`0.8`（上限 `8/s`），全缸 `-1.0s`、飼料條 `+0.8`。
  - 滾輪：每 `5` 格觸發 `5s` 深海洋流（游速與成長 `+20%`，蝸牛 `2.5x`）。
  - 長距離移動：每 `3,000px`（冷卻 `5s`）獲得 `2.0 IE`。

## 4. 存檔規範（Schema v1）
- `save.tmp` → JSON 解析驗證 → 舊檔備份為 `save.bak` → 原子取代 `save.json`。
- 啟動時若 `save.json` 損毀或缺失，自動從 `save.bak` 復原並執行 `migrate_save(data)`，確保未來 v0.2～v1.0 無痛升級。
