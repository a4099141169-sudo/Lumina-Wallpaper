# Lumina Wallpaper Tank — CHANGELOG

## v0.1（已完成｜68 張 ChatGPT 實圖就緒）
- Windows 11 24H2 單畫布跨雙螢幕延伸動態桌布（`Progman` + `SHELLDLL_DefView` 後方掛載，桌面圖示完全保留可點擊）。
- `Alt+H` 穿透／互動模式切換、系統匣 `立即存檔` 與 `存檔並關閉遊戲`（關閉前先原子寫入 `save.tmp → save.bak → save.json`）。
- 獨立 20–30 秒進食冷卻（飽足愛心氣泡、不搶食）、幼魚 `growth_exp` 成長、成魚／皇冠魚吃飼料直接縮減 3–5m／10–15m（黃金）倒數並浮出 `-Xm`。
- 互動模式點擊魚身開啟個人檔案卡（自訂暱稱、領養日期／陪伴天數、成長進度、即時 `HH:MM:SS` 倒數、累計進食／產出／海貝幣／星輝珍珠）。
- 商店購買前透明情報預覽（售價、解鎖等級、持有／上限、掉落物與價值、產出週期、幼魚成長需求）。
- 修正 `OcclusionDetector` 誤判 DWM 隱藏視窗與 `NVIDIA GeForce Overlay` 鎖 5 FPS 問題，並改用零 FBO 加法 `PIXI.Mesh` 焦散光網解鎖螢幕原生 60FPS+。
- 新增 `core/asset_server.py` 本機 HTTP 最佳化圖片伺服器，啟動前先等待優先實圖（背景＋魚＋寵物＋裝飾）載入完成再渲染首幀，杜絕舊版藍底／假魚畫面。
- 移除假訪客魚：`2 隻持有魚 = 畫面只有 2 隻魚`；`display_fish_limit`（15–150）僅在持有魚超過上限時啟動左右邊緣自由進出輪替。
- 重置專案 `save.json` 為乾淨的雙幼魚初始存檔（`t1_guppy_sun`, `t1_guppy_sakura`）。

## v0.2（珊瑚礁深淵雙館｜Lv.11–25｜`schema_version = 2`）
- 完整對齊磁碟 **68/68** 張 ChatGPT 手繪 PNG（2 張背景 + 35 種魚 + 12 隻寵物 + 19 件裝飾）。
- 新增 `tank02_abyss`（幽光水母深淵）、套裝共鳴（3 件 `+12%`）、隨機事件（淘氣小章魚／海盜蟹）、離線收益總覽卡、系統匣快捷切換水箱。

## v0.3（寶物融合實驗室｜Lv.26–45｜`schema_version = 3`）
- 新增 `core/fusion_engine.py` 與 `data/fusion_recipes.json`（3 槽平行孵化、15 道 T5 水果／甜點／寶石魚配方、打字加速與 `pet_anemone_catalyst` 催化）。
- 新增 `v03_fusion_t5.json`（+20 種魚）、`tank03_atlantis`（沉沒亞特蘭提斯遺跡）、亞特蘭提斯裝飾組、寵物共鳴光環（`超導電網` / `深海長眠` / `真理工坊`）。

## v0.4（櫻花庭園與異色收藏｜Lv.46–75｜`schema_version = 4`）
- 新增 `v04_rare_t3_t4.json`（+25 種稀有錦鯉與櫻庭魚）、`tank04_sakura`（櫻花錦鯉庭園池）、流光異色（`shiny`）機率、圖鑑追蹤（`normal/shiny/crown/astral`）、皇冠魚放歸大海換取深淵精華與永久 `+5%` 魚種星等。

## v0.5（終局傳說與神獸｜Lv.76–150+｜`schema_version = 5`）
- 等級曲線延伸至 `Lv.150`（支援無限深海超越階級 `transcendence_level`）。
- 新增 `core/talent_manager.py` 與 `data/talents_catalog.json`（深淵精華全球科技樹）。
- 新增 `v05_legend_t6.json`（湊齊 **100 種基礎魚**）、**42 隻特殊寵物**（含 8 隻終局神獸）、`tank05_nebula`（星雲虛空水族館）與星雲虛空裝飾組。

## v1.0（正式常駐版｜`schema_version = 6`）
- 實作 `data/fish_packs/*.json` 自動探索載入、新增 [validate_catalog.py](validate_catalog.py) 與 [startup_helper.py](startup_helper.py)（開機自啟預設關閉）。
- 通過 365 天自動化經濟與等級穩定度模擬測試。

## v2.0（主題分館與模組化 DNA｜600 種魚）
- 新增 `frontend/fish_dna_renderer.js` 模組化水彩魚 DNA 繪製器（未有實圖時暫代，有 ChatGPT PNG 一律優先並銷毀舊貼圖）。
- 新增 12 星座、12 生肖、24 節氣、22 塔羅與 430 種熱帶遠洋擴充魚種。

## v3.0（水晶變異、融合矩陣與 MOD 生態｜1,020 種魚｜`schema_version = 7`）
- 新增 `crystal` 水晶透明變異種、`FusionEngine.start_dynamic_matrix()` 動態三件融合矩陣、`v30_crystal_fusion.json`（總魚種 **1,020 種**）。
- 新增四季環境設定（`auto / spring / summer / autumn / winter`）與 [create_mod_pack.py](create_mod_pack.py) MOD 包產生器。

## v3.1（全系統接線打磨、完整互動 UI 與視覺升級｜`schema_version = 8`）
- **存檔與備份**：升級 `schema_version = 8`（無損保留舊存檔，新增 `pet_levels`、`weekly_orders`、`daily_milestones`、`startup_enabled`），新增 `SaveManager.backup_to_appdata()` 滾動備份（保留最新 5 份）。
- **核心數值與經濟**：修復 [fusion_recipes.json](fusion_recipes.json) 重複配方與不存在素材（`pearl_sky_drop` → `scale_azure_mist`），確保 15 道配方全部唯一且有效；全面接通 6 大全域天賦、圖鑑種族星等、`shiny`/`crystal` 變異倍率、`synergy_tank` 與櫻庭錦鯉／星雲珍珠加成、每週史詩委託、每日陪伴里程碑、Lv.150+ 無限深海超越與自動輪播水箱。
- **42 隻特殊寵物完整實裝**：全數接入被動與鍵鼠連動效果（含章魚郵差自動交單、海獺商販加碼訂單、狸貓貝師商店 9 折、蓮葉小蛙／潮汐光球靈鎖定水質、時空龍蝦王 48h 離線上限、噴嚏先知魚 50 鍵加速、鍊金龜雙生孵化、極光幼海龍跨缸光環、不死星鳳魚終局加成等）與 Lv.1–20 階梯升級（`1.35^(Lv-1)`）。
- **自動更新地基**：新增 [version.txt](version.txt)（`3.1.0`）、[updater.py](updater.py)（3 秒非阻塞 GitHub Releases 檢查、SHA-256 校驗、內容 manifest 差異比對）與 [updater_trampoline.bat](updater_trampoline.bat)。
- **完整互動前端**：新增融合實驗室（3 槽倒數＋動態三件融合矩陣＋15 食譜）、全圖鑑分館（原/異/晶/冠/星標記與搜尋）、深海全域天賦樹、工作陪伴統計儀表板、商店／寵物／裝飾篩選列、強化版魚隻檔案卡（異色/星等/快捷投餵/雙確認放歸大海），以及晝夜／四季／輪播／開機自啟／備份／重掃素材／檢查更新設定。
- **PixiJS 視覺打磨**：擴充 [fish_dna_renderer.js](fish_dna_renderer.js) 至 `12 體型 × 8 鰭型 × 10 花紋 × 8 頭飾 × 20 暖調配色盤`；新增異色與水晶光暈、速度比例擺尾、真實晝夜光影循環、四季與主題水箱粒子、Fever 黃金星雨、42 隻寵物水彩 Fallback、魚群軟分離與 Y 軸景深排序，以及智慧寵物尋標 AI。

## v3.2（開放海域巡遊、5 層造景、1,800 種魚擴充與 72 小時穩定壓測｜`schema_version = 9`）
- **存檔升級**：`schema_version = 9`（新增 `codex_milestones_claimed`、`open_ocean_roaming`、`sound_enabled`）。
- **階段 B 擴充（1,020 → 1,800 種魚）**：新增 6 套主題魚包（花語植物、蒸汽龐克、法式甜點、世界名畫、古神話、極地深海發光，各 130 種，總計 **1,800 種魚** / **13 大分館**），全數接入動態三件融合矩陣與圖鑑里程碑獎勵。
- **5 層完整造景**：[decor_catalog.json](decor_catalog.json) 擴充至 **72 件**（新增 `backdrop` 遠景剪影與 `filter` 光效濾鏡層），並接通套裝共鳴 Fever 慶祝特效與亞特蘭提斯古代硬幣獎勵（`+120` 貝）。
- **鍵鼠快捷鍵與開放海域**：補齊 `Ctrl+S` / `Alt+Tab`（時光海龜跨缸加速 + 章魚郵差跨缸代收）、`Ctrl+C/V`（鍊金海馬加速融合）、長距離移動充能磁力海星；實作開放海域 3 倍寬巡遊與快產出魚隻優先進場調度。
- **可選程序化音效**：新增 [audio_synth.js](audio_synth.js)（預設靜音，零背景耗能）。
- **72 小時穩定度壓測**：新增 [stress_test_72h.py](stress_test_72h.py) 驗證長時記憶體增長 `< 20 MB`。

## v3.3（3,500 種魚階段 C、留缸星輝昇華、分支進化、跨缸移動與互動彩蛋｜`schema_version = 10`）
- **存檔升級**：`schema_version = 10`（新增 `pet_skill_state` 追蹤寵物主動技能冷卻）。
- **階段 C 終局擴充（1,800 → 3,500 種魚）**：新增四季限定（400 種，當季產值 `+20%`）、多階進化分支（400 種）、海底王國（450 種）、星界銀河（450 種）四大精簡高速 JSON 包，總計 **3,500 種魚** / **17 大分館**，啟動載入僅 `~36 ms`。
- **魚隻深度養成**：新增皇冠魚「留缸星輝昇華（Stage 3，3.5× 產值＋紫金星輝光暈）」、跨水箱無損移動、分支進化（完整保留暱稱與陪伴履歷）與頂部列「一鍵收成」按鈕。
- **互動彩蛋與視覺連線**：新增魚隻雙擊旋轉慶祝、點擊進駐寵物觸發互動／主動技能（時光龍蝦每日推進 2 小時時間潮汐、預言噴嚏魚主動噴嚏波），並於水箱內繪製寵物羈絆能量弧線（`超導電網` / `深海長眠` / `真理工坊`）。
- **診斷工具**：新增 [diagnose_project.py](diagnose_project.py) 一鍵健康檢測與載入效能基準工具。

## v3.4（成就徽章、吉卜力景深視差、桌布拍照截圖與微光桌面時鐘｜`schema_version = 11`）
- **存檔升級**：`schema_version = 11`（新增 `achievements_claimed`、`desktop_clock`、`parallax_enabled`）。
- **成就系統（18 項）**：新增 [achievements_catalog.json](achievements_catalog.json) 與 [achievement_manager.py](achievement_manager.py)，涵蓋打字、Fever、成魚/皇冠/星輝/異色/水晶、融合/進化、圖鑑與造景美感成就，並納入 [validate_catalog.py](validate_catalog.py) 與統計分頁介面。
- **景深微視差**：於 [renderer.js](renderer.js) 實作滑鼠連動＋微幅洋流漂移之遠景／中景／前景三層視差位移。
- **桌布拍照截圖**：新增頂部列「拍照」按鈕與 `save_snapshot_png()` 安全 PNG 驗證原子寫入（儲存至 `Pictures/LuminaWallpaperTank/`，自動擷取無 UI 純淨水族箱畫面）。
- **桌面微光時鐘**：新增可選微件（預設關閉，開啟後穿透與互動模式皆柔和常駐於主螢幕右上角）。

## v3.5（7 日趨勢 SVG 圖表、3 槽造景配置與水下呼吸細節｜`schema_version = 12`）
- **存檔升級**：`schema_version = 12`（新增 `stats.daily_history` 14 日滾動紀錄與 `decor_presets` 3 槽造景配置）。
- **近 7 日活動趨勢圖**：統計頁內建零依賴 SVG 漸層柱狀圖，顯示每日敲擊趨勢。
- **3 槽主題造景配置**：裝飾分頁支援一鍵儲存與套用 3 組已擁有造景配置（自動過濾無效物件並保留底砂層）。
- **水下呼吸細節**：五大水箱各自擁有專屬焦散光網色溫；寶箱、硨磲、海螺燈等裝飾定期冒出上升微光氣泡；魚兒進食嘴邊冒出小氣泡。

## v3.6（飼料品質工坊、同種群游生態、懸停回饋與完整使用手冊｜`schema_version = 13`）
- **存檔升級**：`schema_version = 13`（新增 `food_level` `1–10`）。
- **飼料品質工坊**：商店內建 `Lv.1–10` 飼料升級（`1.35^(Lv-1)` 曲線），每級提升進食縮時 `+8%`、縮短飽足冷卻 `0.5s`，`Lv.5+` 幼魚額外成長 `+1`。
- **同種柔和群游 & 觸覺懸停**：新增 Boids 柔和同種群游凝聚與轉向對齊；互動模式游標懸停魚身呈現 `1.045x` 溫潤微放大手感。
- **快捷資料夾與完整手冊**：設定頁新增「截圖資料夾」「備份資料夾」一鍵開啟按鈕；補齊繁體中文 [README.md](README.md) 操作與開發手冊。

## v3.7（跨層契約 QA 硬化、版面防重疊與操作速查表｜`schema_version = 13`）
- **抽屜版面順序修正**：將 `#drawer-custom` 移至 `#drawer-grid` 之前，使商店「飼料品質工坊」、裝飾「3 槽造景配置」與圖鑑「收藏里程碑」正確顯示於列表頂部。
- **窄螢幕工具列防重疊與捲軸淨化**：於 `<= 1680px` 視窗自動下移頂部工具列避開左上角 HUD 膠囊，並隱藏 `#top-nav` 橫向捲軸條。
- **開放海域巡遊 & 懸停狀態修正**：修正遠距巡遊魚隻在投餵或選取時瞬移回邊界之問題，並於切換水箱時重置 `hoveredFishUid`。
- **移除殘留幽靈寵物 ID**：移除 [simulation_engine.py](simulation_engine.py) 自動收成條件中已不存在之 `"pet_jelly_niko"`。
- **設定頁操作速查表 & 診斷升級**：新增鍵鼠連動與操作速查表；[diagnose_project.py](diagnose_project.py) 納入成就統計與 [README.md](README.md) 純黑掃描；新增 [test_v37_qa_hardening.py](test_v37_qa_hardening.py) 5 項跨層契約與隔離端到端測試。

## v3.8（時光微縮發條、漂流幸運事件、寵物進化光環與水箱魚群名冊｜`schema_version = 14`）
- **存檔升級**：`schema_version = 14`（新增 `time_springs` 時光微縮發條資源）。
- **時光微縮發條系統**：可由時空龍蝦每日時間潮汐與「幸運瓶中信」取得；於魚隻檔案卡可消耗 1 枚讓幼魚成長 `+3` 或單一成魚／皇冠／星輝魚立即推進 2 小時冷卻並觸發爆發粒子。
- **漂流幸運事件**：[event_engine.py](event_engine.py) 擴充 4 種加權隨機事件，新增「漂流深海寶箱」與「幸運瓶中信」（單擊開啟＋手繪水彩精靈圖）；裝備海鸚斥候（`pet_puffin_scout`）加速隨機事件頻率 `1.35x`。
- **寵物 Lv.5/10/15/20 進化光環**：同批次 `synergyGfx` 零額外 Draw Call 繪製星銀／金環／星輝雙軌／神話雙環公轉星軌，並於寵物卡片顯示對應徽章。
- **水箱魚群名冊**：水箱分頁置頂顯示當前水箱全魚群（含外海巡遊）名冊與即時倒數，點擊魚名即可平滑召喚入鏡並開啟檔案卡。
- **測試覆蓋**：新增 [test_v38_springs_events_roster.py](test_v38_springs_events_roster.py)（4 項核心與隔離橋接測試）。

## v3.9（系統匣快捷操作、水面折射波帶、商店排序篩選與全庫純黑零殘留｜`schema_version = 14`）
- **系統匣快捷操作**：[tray_manager.py](tray_manager.py) 與 [bridge_api.py](bridge_api.py) 新增「一鍵收成全缸寶物」「顯示桌面微光時鐘」勾選切換（100% 向後相容既有建構介面）。
- **水面折射微光波帶 & 互動水波紋**：[particles.js](particles.js) 新增各螢幕頂緣動態正弦水面微光波帶（隨深海洋流／晝夜／Fever 變換）及點擊空白水面雙層水波紋擴散。
- **3,500 魚商店排序與購買辨識**：商店新增預設／價格升冪／價格降冪／時薪效率排序選單，並為目前資源足夠且已解鎖之魚種標示「可購買」海沫綠標籤。
- **全庫純黑零殘留防線**：移除 [tray_manager.py](tray_manager.py) 註解內最後一處純黑字面，並將 [diagnose_project.py](diagnose_project.py) 純黑掃描擴大至 `core/*.py` 與 `win32/*.py`。
- **測試覆蓋**：新增 [test_v39_tray_and_ux_polish.py](test_v39_tray_and_ux_polish.py)（3 項系統匣／隔離協調器／全庫純黑掃描測試）。

## v4.0（單缸獨立擴容、互動快捷鍵與一鍵診斷匯出｜`schema_version = 15`）
- **存檔升級**：`schema_version = 15`（新增 `tank_expansions` 單缸獨立擴容紀錄）。
- **單缸獨立擴容系統**：每個已解鎖水箱皆可獨立擴充魚位（`+5` 上限，`1200 * 1.35^n`）與寵物槽（`+2` 上限，`3500 * 1.35^n`＋星輝珍珠），跨缸轉移與購買上限即時連動。
- **互動模式鍵盤快捷鍵**：支援 `Esc`（先關檔案卡再關抽屜）、`1–9 / 0`（快切 10 大分頁）、`C`（一鍵收成）、`P`（純淨截圖），並同步更新設定頁速查表。
- **一鍵診斷報告匯出**：設定頁新增「匯出診斷報告」按鈕，將唯讀系統健檢結果原子寫入 `%APPDATA%\LuminaWallpaperTank\backups\`。
- **測試與文件同步**：新增 [test_v40_tank_expansion_and_diag.py](test_v40_tank_expansion_and_diag.py)（4 項核心與隔離測試），並同步更新 [README.md](README.md) 與 [SPEC.md](SPEC.md) 至 v4.0。

## v4.1（異解析度雙螢幕滿版修正、Alt+H 常駐工具列、珍珠拾取修復與商業級 UI 升級｜`schema_version = 15`）
- **左右異解析度雙螢幕滿版修正**：[aquascape.js](aquascape.js) 改為逐螢幕獨立 `cover`＋矩形遮罩裁切（`bgLayer` / `backdropLayer` / `filterLayer` / `substrateLayer`）與逐螢幕 `causticsMeshes`，使 2560×1440 與 1920×1080 兩邊各自完整滿版顯示不裁切；[particles.js](particles.js) 修正光束／水面波帶／邊角青苔對齊與 `surfaceGfx` 保留；[renderer.js](renderer.js) 於 `resize()` 重新對齊 `env` 並修正 `summonFishToView` 座標屬性。
- **Alt+H 互動模式工具列常駐**：移除脆弱的 `@media (max-width: 1680px)`，改以主螢幕 CSS 寬度動態計算 `--topbar-top`；進入互動模式即直接顯示頂部工具列（穿透模式依舊 100% 隱藏），徹底解決滑鼠移上去未彈出的問題。
- **珍珠拾取確實落盤**：重啟後自動從現存 `pending_drops` 續編 `next_drop_id` 避免撞號；[bridge_api.py](bridge_api.py) `collect_drop()` 拾取成功即刻存檔；前端新增 `item.collecting` 去重鎖、`tryCollectDropAt` 優先點擊攔截、加大拾取半徑，並從魚隻實時座標夾在螢幕可見區內掉落且浮出 `+XX 貝` / `+1 星輝珍珠` 提示。
- **商業級 UI 升級**：抽屜右上新增明確關閉鈕 `#drawer-close-btn`、消除雙層巢狀捲軸、強化 HUD 獨立貨幣槽底與分頁暖金底線指示，商店卡片加入低飽和階級頂部色條（T1–T6）與雙欄規格網格。
- **回歸測試**：新增 [test_v41_multimonitor_and_pickup_fixes.py](test_v41_multimonitor_and_pickup_fixes.py)（3 項測試）。

## v4.2（Win11 24H2 互動模式 WebView2 滑鼠事件轉發修復與離線彈窗優化｜`schema_version = 15`）
- **根因修復（商店與按鈕全部點不下去）**：Win11 24H2 Raised Desktop 下 `SHELLDLL_DefView`（`WS_EX_LAYERED`）會攔截嵌入 `Progman` 的互動滑鼠事件。於 [wallpaper_window.py](wallpaper_window.py) 實作安全滑鼠轉發器（定位 `Chrome_RenderWidgetHostHWND`、僅在 `WindowFromPoint` 命中桌面殼層時轉發、游標位於其他軟體或自家原生視窗時絕不誤觸／重複點擊），並串接 [input_engine.py](input_engine.py)、[bridge_api.py](bridge_api.py) 與 [main.py](main.py)；完全不拆 `SetParent`，零黑屏風險。
- **離線總覽彈窗優化**：離線未滿 30 分鐘且 0 件寶物時不跳空彈窗干擾；互動模式支援點擊卡片外背景或按 `Esc` 關閉彈窗。
- **回歸測試**：新增 [test_v42_win11_interactive_input.py](test_v42_win11_interactive_input.py)（3 項路由防護／節流轉發／離線彈窗測試）。

## v4.3（跨進程直接 DOM/Canvas 滑鼠橋接徹底修復｜`schema_version = 15`）
- **直接 DOM/Canvas 驅動（繞開 Win11 24H2 Chromium 未獲焦忽略 `PostMessage` 限制）**：於 [input_engine.py](input_engine.py) 建立非阻塞 `_interactive_mouse_q`（移動合併覆蓋、左鍵放開觸發點擊、滾輪透傳）；[wallpaper_window.py](wallpaper_window.py) 新增 `map_interactive_point()` 嚴格保護不干擾其他軟體並以 `GetWindowRect` 精準正規化為 `[0,1]` 比例（相容所有 DPI 與異解析度雙螢幕）。
- **40Hz 絲滑互動迴圈**：[bridge_api.py](bridge_api.py) 互動模式切換為 `25ms` 輪詢並以真實 `dt` 推進模擬，透過 `LuminaBridge.onNativeMouse()` 直接驅動按鈕、滑桿、下拉選單、滾動容器、離線彈窗與 PixiJS 畫布。
- **防雙擊鎖**：[ui_overlay.js](ui_overlay.js) 以 capture 階段 `ev.isTrusted` 時間戳防止原生點擊已生效時重複觸發。
- **回歸測試**：新增 [test_v43_direct_dom_mouse_bridge.py](test_v43_direct_dom_mouse_bridge.py)（3 項測試）。

## v4.4（自由造景模式、多件自由拖曳裝飾與魚隻販售｜`schema_version = 16`）
- **存檔升級**：`schema_version = 16`（新增 `decor_inventory` 裝飾庫存、`next_decor_uid` 與 `placed_decor` 獨立實例清單；無損自動遷移既有中景／前景裝飾）。
- **獨立自由造景模式（`造景`）**：僅於造景模式開啟時才可編輯與拖曳中景／前景裝飾（支援水平翻轉、縮放 `0.55x–1.65x`、再放一件與收回），`Alt+H` 切回穿透模式或按 `Esc` 自動安全退出；並支援重複購買相同中景／前景裝飾品自由擺放多件（單缸上限 `40` 件）。
- **造景配置與美感連動**：3 槽主題造景配置同步保存 `equipped_decor` 與 `placed_decor` 座標／縮放／翻轉狀態（相容舊版清單格式）；重複擺放同樣提供遞減美感加成。
- **魚隻販售系統**：於魚隻個人檔案卡新增「販售魚隻」與雙擊 4 秒確認機制；防套利定價（幼魚 `0.60x` 永不高於 `-10%` 折扣購入價、成魚 `1.15x`、皇冠 `1.85x+1珠`、星輝 `2.60x+3珠`，搭配異色 `1.35x`／水晶 `1.60x` 倍率）並保護最後一條魚不可出售。
- **Win11 24H2 拖曳橋接支援**：[input_engine.py](input_engine.py) 同步佇列左鍵按下 `"down"` 事件，使造景拖曳在未獲焦環境下同樣流暢運作。
- **回歸測試**：更新 [test_v43_direct_dom_mouse_bridge.py](test_v43_direct_dom_mouse_bridge.py)，新增 [test_v44_decor_mode_and_multi_place.py](test_v44_decor_mode_and_multi_place.py)（5 項測試）。

## v4.5（寵物升級懸浮預覽、全 42 寵真實等級成長與底部飼料常駐｜`schema_version = 16`）
- **寵物升級懸浮預覽卡**：滑鼠移至寵物分頁「升 Lv.X」按鈕（相容 Win11 24H2 `onNativeMouse` 跨進程懸停）即時顯示溫潤深海磨砂懸浮視窗，對照目前等級與下一級數值變化、綜合效能係數、下一個光環進化里程碑（`Lv.5/10/15/20`）及升級費用；切回穿透模式自動隱藏。
- **全 42 隻寵物真實升級成長**：[simulation_engine.py](simulation_engine.py) 補齊所有寵物升級倍率接線（含小蝸牛代收貝幣紅利＋爬行加速、機械寄居蟹聲納／雙倍機率、清潔蝦高水質產值、固定規則型寵物每級 `+1%` 羈絆產值光環），嚴格維持 `Lv.1` 原始數值不變。
- **底部飼料永久保留（零計時開銷）**：[renderer.js](renderer.js) 移除沉底 `settleTimer` 淡出與刪除邏輯，沉底飼料靜置於沙地等待魚群下潛進食；僅設 `120` 顆輕量 FIFO 安全上限，切換水箱自動清空。
- **水箱分頁重排與視覺化魚群名冊**：水箱背景卡片移至上方 `.tank-top-grid` 集中切換／擴容，下方 `#drawer-grid` 改為無橫向捲軸之自動換行魚群卡片網格（含魚隻實圖預覽、階段／異色／水晶標籤、倒數與成長或累計貢獻），點擊即可召喚並開啟檔案卡。
- **回歸測試**：新增 [test_v45_pet_upgrade_tooltip_and_food_persist.py](test_v45_pet_upgrade_tooltip_and_food_persist.py)（5 項測試），並於 [test_v37_qa_hardening.py](test_v37_qa_hardening.py) 註冊 `pet_upgrade_previews`。

## v4.6（UI 防溢位、背景 5 FPS 子步進、魚群平滑分層游動與產出導向經驗｜`schema_version = 16`）
- **UI 按鈕全面防文字溢位（根治寵物升級鈕字崩壞）**：[style.css](style.css) 將 `.card-btn` 及所有覆寫樣式（`.inspector-actions`、`.setting-btn-row`、`.insp-transfer-row`、`.insp-evolve-item`、`.preset-slot-group`、`.tank-expand-btn`、`#decor-mode-banner`、`#decor-action-bar`）從固定高度改為 `min-height` + `height: auto`，並為 `.card-title` 補齊 `min-width: 0; flex: 1;`；[ui_overlay.js](ui_overlay.js) 寵物升級鈕與裝飾購買鈕改為 `.btn-main-txt` + `.btn-sub-txt` 雙行結構，且清除所有 inline 固定高度。
- **`Alt+H` 背景穿透模式效率修正**：[renderer.js](renderer.js) `_tick()` 改以 `totalDt <= 0.25s` 分段 substep 推進飼料沉降與魚隻吃食判定，解決遮擋降為 `5 FPS` 時魚只剩 `25%` 實時速度吃自動飼料之問題，並補乘 `auto_feed` 批次數量 `ev.count`；[ui_overlay.js](ui_overlay.js) 於切回互動模式時立即呼叫 `get_snapshot()` 同步後端最新狀態。
- **魚群游動平滑化與 3,500 魚分層生態**：
  - [pixi_mesh_animator.js](pixi_mesh_animator.js) 將魚身波浪相位從 `time * wagFreq` 改為增量積分 `swimPhase`（根治開久高頻狂抖），並加入 `flipCooldown`（`0.55s`）與平滑插值 `visualFacing`（含皇冠與俯仰角同步過渡）。
  - 新增 `SWIM_ARCHETYPES` 與 `resolveSwimProfile(spec)`，依體型（`body_template`）、語意、縮放尺寸與階段（幼魚活潑／皇冠沈穩）自動分派五類游動個性（疾游／活潑／俏皮／滑翔／懸浮）、偏好泳層（`depthMin–depthMax`）、停頓懸停與偶發小衝刺；支援 JSON `swim_profile` 覆寫。
- **經驗收入改制（魚兒掉落一次資源 = 立刻獲得一次經驗）**：
  - [simulation_engine.py](simulation_engine.py) 移除鍵鼠連擊 30／Fever／投餵點擊／幼魚成長直接給的 EXP（每日里程碑改發海貝：`+120 / +240 / +360 海貝`）。
  - `_create_drop()` 於魚兒產出寶物當下立即依階段與星輝珍珠倍率發放經驗（成魚 `1.0x`、皇冠 `1.5x`、星輝 `2.0x`、星輝珍珠再 `×1.25`），並標記 `exp_awarded = True`；`collect_drop()` 防重複計分（相容舊存檔無標記之掉落物）。
  - [renderer.js](renderer.js) 產出寶物時浮出 `+XX EXP`；[ui_overlay.js](ui_overlay.js) 同步更新統計頁文案與 `drop_spawned` 即時刷新 HUD 經驗條。
- **啟動零跳轉（消除首次開啟前景閃屏與深藍畫面跳變）**：[main.py](main.py) 改以 `hidden=True, focus=False, shadow=False` 建立視窗，於 `on_loaded()` 呼叫 `prepare_hidden_wallpaper()` 隱藏掛載至 `Progman`/`SHELLDLL_DefView` 後方；[wallpaper_window.py](wallpaper_window.py) `apply_mode(interactive, show=...)` 支援 `SWP_HIDEWINDOW`；[bridge_api.py](bridge_api.py) 新增 `reveal_wallpaper()`（含 3 秒安全保底）與 `BridgeApi.notify_first_frame_ready()`；[renderer.js](renderer.js) 新增 `renderNow()`，待 [ui_overlay.js](ui_overlay.js) 首幀優先實圖繪製完成後才一次顯示，徹底移除跳轉前的前景與深藍過場。
- **關閉程式即時恢復原桌面桌布**：[wallpaper_window.py](wallpaper_window.py) 新增 `refresh_desktop_wallpaper()` 並強化 `detach()`（先 `ShowWindow(SW_HIDE)` 與 `SWP_HIDEWINDOW`，再 `SetParent(None)`，接著對 `Progman` / `SHELLDLL_DefView` / `WorkerW` 執行 `InvalidateRect` + `RedrawWindow(RDW_ERASE | RDW_ALLCHILDREN | RDW_UPDATENOW)`，並以 `SPI_GETDESKWALLPAPER` + `SPI_SETDESKWALLPAPER(..., SPIF_SENDCHANGE)` 不改動設定強制 Explorer/DWM 立即重繪原桌布）；[bridge_api.py](bridge_api.py) 於 `window.destroy()` 後再補呼叫一次 `refresh_desktop_wallpaper()`，杜絕關閉後停留在深藍空白背景。
- **貨幣名稱統一（海貝 / 珍珠）**：全面將 [ui_overlay.js](ui_overlay.js)、[renderer.js](renderer.js)、[index.html](index.html) 與 [simulation_engine.py](simulation_engine.py) 中的單字貨幣單位 `貝`/`珠` 統一改為 `海貝` / `珍珠`（保留物品名如「銀白小珍珠」「星輝珍珠」）。
- **回歸測試**：新增 [test_v46_ui_overflow_and_bg_efficiency.py](test_v46_ui_overflow_and_bg_efficiency.py)（9 項測試），並同步更新 [test_v32_open_ocean_and_expansion.py](test_v32_open_ocean_and_expansion.py) Fever 套裝共鳴測試以涵蓋改發海貝幣之每日里程碑。
- **跨機接手待辦備忘（尚未動工，待確認方案）**：
  1. 動態三件融合矩陣（`core/simulation_engine.py` `start_dynamic_fusion()`）目前無等級門檻且未過濾獎池，Lv.3 可抽出 Lv.87 後期魚（如 `ocean_kingdom_409`）造成前期海貝幣崩盤——待決定方案 A（`Lv.20` 解鎖並過濾等級）或方案 B（保留前期融合但限制當前等級附近魚池）。
  2. `v20_tropical_extended.json` 等早期擴充包（如標記 `Lv.10` 卻售價 `44,600`）與 `v32`/`v33`（回本率 `8%–9%`）之數值曲線待統一對齊。
  3. `tests/test_v36_feed_workshop.py::test_schema_v13_migration_real_save_copy` 寫死檢查真實 `save.json` 之 `food_level == 1`，因實機遊玩已升至 `Lv.6` 而失敗（與程式功能無關）。
  4. 美術進度請見 `ART_PROGRESS.md`（本輪未更動 PNG）。

## v4.8（低配電腦與大魚群效能優化、打字微光匯流與輕互動表演｜`schema_version = 16`）
- **新增持久化設定（向後相容舊存檔，維持 `schema_version = 16`）**：
  - [save_manager.py](save_manager.py)、[simulation_engine.py](simulation_engine.py)：新增 `normalize_target_fps()`（僅允許 `60 / 30 / 24`），並補齊 `target_fps`（預設 `60`）、`low_power_mode`（預設 `false`）、`typing_fx_enabled`（預設 `true`）、`combo_hud_enabled`（預設 `true`）預設值與舊存檔遷移。
  - [bridge_api.py](bridge_api.py)：遮擋偵測新增 `get_configured_target_fps()` / `compute_effective_fps()` / `sync_occlusion_fps()`，被全遮擋時維持降為 `5 FPS`，解除遮擋時恢復為使用者設定之 `target_fps`（非寫死 60）。切換 `target_fps` 時未遮擋會立即推送至前端。
- **大魚群與省電模式自動降載**：
  - [pixi_mesh_animator.js](pixi_mesh_animator.js)、[renderer.js](renderer.js)：畫面魚數 `> 45` 或開啟 `low_power_mode` 時，`SimpleRope` 魚身頂點變形自動改為隔幀交錯更新（`_meshPhaseOffset`），移動、翻面與 `swimPhase` 仍每幀平滑執行；且魚隻建立預設分段在省電模式或魚數上限 `> 45` 時降為 10 段。
  - [aquascape.js](aquascape.js)：`low_power_mode` 開啟時隱藏 `causticsLayer` 並跳過焦散 shader uniform 更新。
  - [particles.js](particles.js)：`low_power_mode` 開啟時隱藏 2/3 環境微粒並放慢氣泡生成速度；新增 `_getCaps()` 硬上限保護（`particles`、`shockwaves`、`floatingTexts`、`bubbles`、`seasonItems` 皆採 FIFO 安全上限回收）；`renderer.js` 同步於省電模式關閉景深視差位移。
- **前端快照 300ms 合併節流**：
  - [ui_overlay.js](ui_overlay.js)：新增 `scheduleThrottledSnapshot()`（300ms trailing throttle + in-flight 合併），`onEngineEvents()` 不再於連擊掉寶瞬間重複觸發 `get_snapshot()` 與重繪 DOM（切換互動模式仍維持即時同步）。
- **打字／Combo／Enter／電光水母／Fever 輕互動可視化**：
  - **打字微光匯流（Keystroke Energy Motes）**：`payload.delta.accepted` 時自底部發出 1 顆柔和能量粒子（上限 24 顆，省電模式減半至 12 顆）弧線飛向產出中在場魚隻（無成魚時飛向幼魚），抵達時觸發 `triggerMoteArrival()` 暖光閃爍與輕快擺尾脈衝。
  - **穿透模式可見之極簡微光 Combo 浮標（`#desktop-combo`）**：[index.html](index.html)、[style.css](style.css)、[ui_overlay.js](ui_overlay.js) 錨定於主螢幕右下角安全區上方（`pointer-events: none`）；`Combo >= 5` 且 `combo_hud_enabled` 為 true 時浮現，依 5–29 海沫青／30–59 暖陽金／60–99 珊瑚金／Fever 暖金流光變色與推進細進度條，停打超過 2.5 秒自動平滑淡出。
  - **Enter 終結技目標鎖定（移除文字→海底水彩煙花＋海底分層震動）**：讀取 `ev.target_uid`，自水面劃出強化光弧擊中目標魚並移除「暴擊產出!／-1m30s」文字，改施放 `spawnUnderwaterFirework()`（一般雙環＋18 片水彩花瓣綻放，暴擊改為兩段式珊瑚玫瑰＋金黃＋珍珠白雙重煙花綻放與浮起氣泡），並呼叫 `triggerSeabedShake()` **僅震動最底部 `substrateLayer`、`midLayer`、`fgLayer` 裝飾與底層生物**（`bgLayer`、`causticsLayer`、`fishLayer` 與漂浮寵物維持平穩），同時於沙床震出氣泡。
  - **打字微光匯流放大升級**：使用預烘 `texEnergyOrbAqua` / `texEnergyOrbGold` 飽滿能量球（放大至 `24–34px`）並於既有 `synergyGfx` 繪製漸細流光彗尾（零額外 Draw Call），抵達魚身爆出小波紋環、星芒與上升微光氣泡。
  - **10 色鮮豔泡泡體數字 Combo 動畫（無底框裸浮＋等比字距）**：新增 `frontend/bubble_digits/0.png`–`9.png`（珊瑚紅／夕陽橙／暖陽黃／萊姆綠／電光薄荷／松石青／天空藍／靛紫藍／蘭花紫／泡泡粉，厚彩色外框、無純黑、透明去背含內孔、裁切為等比寬度消除字距空隙）；`#desktop-combo` **移除底框、邊框與「海沫青／暖陽金／珊瑚金」字樣**（僅於 Fever 期間顯示發光 `FEVER`），移至主螢幕右側中上（約工作列圖示高度 `25%`）、數字放大至 `84px → 94px → 104px`，並以 `--safe-right` 自動避開右側垂直工作列不遮擋，於 Combo 與 Fever 倒數期間以 `bubbleDigitPop` 彈跳切換播放。
  - **電光水母 50 Combo 閃電連線**：讀取 `ev.targets`，於既有 `synergyGfx`（零額外 Draw Call）繪製持續 0.38s 之柔和青藍微電弧連線至目標魚，並浮出縮時字樣（如 `-10m`）與微光爆點。
  - **Fever 黃金潮汐 & 300 倍海洋豐收雨表演**：強化水面折射波帶為暖金色、搭配雙段水下煙花、輕微海底震動與輕快巡航加速（`1.18x`）；新增獨立 `feverRainLayer`（**純表演視覺層，實際可食用飼料數量完全維持原樣**），於 Fever 期間傾瀉黃金飼料、手繪貝殼、海草葉、小海星、珍珠與金星砂（開場 48 件瀑布＋每秒約 22 件三層景深搖曳飄落、15 秒逾 330 件、觸沙柔和淡出，省電模式自動減量至約 1/3）。
- **設定頁新增控制項**：新增「畫質幀率（60 FPS / 30 FPS / 節能 24 FPS）」切換鈕，以及「省電效能模式」「打字微光特效」「桌面連擊浮標」三個獨立開關。
- **測試覆蓋**：新增 [test_v48_perf_and_typing_fx.py](test_v48_perf_and_typing_fx.py)（4 項測試：設定校驗與隔離存檔持久化、遮擋恢復設定 FPS、隔幀網格降載與粒子上限、快照節流與 `#desktop-combo`／Enter／電光水母特效與零純黑／零 `shadowBlur` 掃描）。
- **規範檢查**：維持全庫零純黑 `#000000`、零 `shadowBlur`、無單字貨幣簡寫、`.card-btn` 無固定像素高度；本輪未更動 `save.json` 與 PNG 美術素材。

## v4.9（修復啟動卡深藍濾鏡畫面與遊玩中途魚群消失問題｜`schema_version = 16`）
- **修復 Bug #1：啟動卡深藍半透明濾鏡（須按兩次 `Alt+H` 才恢復）**：
  - 根因：`hidden=True` 建立的 WinForms/WebView2 視窗在首次 `apply_mode(False, show=True)` 時僅執行 `SetWindowPos(SWP_SHOWWINDOW)`，未呼叫 `ShowWindow(SW_SHOWNOACTIVATE)` 發送 `WM_SHOWWINDOW(TRUE)`，導致 `CoreWebView2Controller.IsVisible` 未即時翻轉且 Chromium DirectComposition 未喚醒。
  - [wallpaper_window.py](wallpaper_window.py)：`apply_mode()` 於隱藏轉顯示時呼叫 `ShowWindow(SW_SHOWNOACTIVATE)` 並重繪 host / 喚醒 `Chrome_RenderWidgetHostHWND`（不搶前景焦點）；新增 `nudge_compositor()`。
  - [bridge_api.py](bridge_api.py)、[ui_overlay.js](ui_overlay.js)：新增 `LuminaBridge.kickRender()`，於 `reveal_wallpaper()` 當下、200ms 與背景迴圈 `0.30s` 後自動補一次 compositor 喚醒與 WebGL `resize + renderNow`。
- **修復 Bug #2：遊玩中途所有魚群突然消失只剩水箱（按 `Alt+H` 亦無法恢復）**：
  - 根因：`renderer.js` 的 `ensureAssetLoaded()` 在買入新魚種（如首次載入 `t1_guppy_azure` / `t1_neon_tetra` 實圖）時，先呼叫 `oldFb.destroy(true)` 再執行 `ent.setTexture(tex)`；`SimpleRope` 的 `MeshMaterial.set texture` 會讀取舊貼圖的 `baseTexture.alphaMode`，對已銷毀的 `null` 拋出 `TypeError`，導致 `fishLayer` 每幀渲染中斷而整缸魚消失。`reloadAssets()` 亦有相同提前銷毀問題。
  - [renderer.js](renderer.js)：全面改為 **「先換新貼圖、再安全回收無人引用的舊貼圖」**（新增 `_isTextureUsable()` / `_isTextureReferenced()`），移除 `reloadAssets()` 提前銷毀；`_reconcileCrowd()` 加入容器掛載、毀損貼圖與 `NaN` 座標自我修復；`_tick()` 加上異常防護，並監聽 `webglcontextlost` / `webglcontextrestored` 自動重建恢復。
  - [pixi_mesh_animator.js](pixi_mesh_animator.js)：`FishMeshEntity.setTexture()` 防護已銷毀 `uSampler.baseTexture` 並立即更新 `RopeGeometry._width`；`updateVisual()` 同步設定 `this.rope.autoUpdate = !skipSpineUpdate` 使隔幀降載更徹底。
- **測試覆蓋**：新增 [test_v49_startup_reveal_and_fish_stability.py](test_v49_startup_reveal_and_fish_stability.py)（3 項測試：隱藏轉顯示呼叫 `SW_SHOWNOACTIVATE` 與 `nudge_compositor()`、`reveal_wallpaper()` 呼叫 `kickRender()`、貼圖先換後毀與 `SimpleRope` / WebGL 恢復防護）。

## v5.0（全彩遊樂園泡泡卡通頂部工具列＋15 顆專屬懸停動態圖示｜`schema_version = 16`）
- **亮彩遊樂園泡泡卡通工具列（`#top-nav` & 15 顆 `.nav-btn`）**：
  - [style.css](style.css)：外條改為明亮珠光海沫漸層膠囊；15 顆按鈕各擁獨立高彩度繽紛遊樂園糖果色盤（`nav-shop` 珊瑚粉、`nav-pets` 夕陽橙、`nav-orders` 暖陽金、`nav-decor` 萊姆綠、`nav-tanks` 松石青、`nav-fusion` 蘭花紫、`nav-codex` 天空藍、`nav-talents` 星芒黃、`nav-stats` 電光薄荷、`nav-settings` 靛紫藍、`nav-decor-mode` 莓果粉、`nav-collect` 蜜桃橘、`nav-snapshot` 薄荷青、`nav-clean` 晴空藍、`nav-lock` 奶油金），搭配頂部果凍高光 `::before`、立體彩色底唇、奶油白外框與厚彩色文字描邊（零純黑 `#000000`）。
- **15 顆獨立手繪風全彩卡通 SVG 圖示（平時靜態、滑鼠懸停動態）**：
  - [index.html](index.html)：全面替換單色線條圖示，個別設計小丑魚搖尾、蝸牛搖殼觸角、訂單板點頭閃星、海草左右擺動、水族箱波浪冒泡、魔藥燒瓶搖晃冒泡、圖鑑翻動旋星、金星旋轉閃爍、三色柱狀圖波浪跳動、齒輪旋轉、調色盤畫筆揮舞、貝殼珍珠彈跳、相機快門閃光、三色泡泡上浮、鎖頭跳動搖擺等 15 組懸停專屬動畫。
- **相容 Win11 24H2 跨進程懸停**：
  - [ui_overlay.js](ui_overlay.js)：新增 `updateNavHoverAt()` / `clearNavHover()` 並同步 `.is-hovered` 狀態，確保透過 `onNativeMouse` 轉發游標時同樣享有抬升與動態圖示演出；切回穿透模式自動清除懸停狀態。
- **測試覆蓋**：新增 [test_v50_carnival_toolbar_ui.py](test_v50_carnival_toolbar_ui.py)（2 項測試：驗證 15 組唯一全彩 SVG 圖示與色盤、動畫僅在 `:hover` / `.is-hovered` 觸發、零純黑與 Win11 橋接懸停接線）。

## v4.7（移除獨立專注計時器與新增常見問題 Q&A｜`schema_version = 16`）
- **徹底移除獨立專注計時器功能**：
  - 清理後端與系統匣：`main.py`、`win32/tray_manager.py`、`core/bridge_api.py`、`core/simulation_engine.py`（移除計時器狀態、API、系統匣勾選項目與加速分支，並將 `use_time_spring()` 提示改為「目前沒有時光微縮發條（可由時空龍蝦或漂流瓶獲得）」）。
  - 清理前端介面與特效：`frontend/index.html`、`frontend/style.css`（保留 `.chart-card` 與 `.preset-strip`）、`frontend/renderer.js`、`frontend/ui_overlay.js`；統計頁 KPI 更名為「海豚寶箱」、每日里程碑文案更名為「觸發海豚領航員寶箱（獎勵 +360 海貝）」。
  - **無損相容保留**：完整保留「海豚領航員 (`pet_dolphin_echo`)」被動寶箱寵物與既有存檔欄位（`stats.pomodoro_count`、`daily_milestones.pomodoro`、`daily_history[*].pomodoros`）。
  - 同步清理全部 `.md` 文件與舊測試案例（`test_v35_charts_focus_presets.py`、`test_v37_qa_hardening.py`、`test_v38_springs_events_roster.py`、`test_v39_tray_and_ux_polish.py`）。
- **新增「常見問題 Q&A」（遊戲內設定頁 ＋ 根目錄 `FAQ.md`）**：
  - [ui_overlay.js](ui_overlay.js) 於「設定」分頁新增 8 題可展開折疊 Q&A（採 `<button type="button" class="qa-q">` 完全相容 Win11 24H2 `onNativeMouse` 跨進程點擊，第 1 題預設展開）；[style.css](style.css) 補齊暖玻璃質感樣式（零純黑、零固定高度）。
  - 新增根目錄 [FAQ.md](FAQ.md) 並於 [README.md](README.md) 補上連結；貨幣單位全面統一為「海貝」「珍珠」「深淵精華」。
- **版本與測試**：`version.txt` 更新至 `4.7.0`；新增 [test_v47_qa_and_remove_pomodoro.py](test_v47_qa_and_remove_pomodoro.py) 驗證全庫與 `.md` 零殘留、海豚領航員保留、設定頁 Q&A 結構與 `FAQ.md` 完整性。

## v5.0.1（免解除封鎖即開即玩 `.exe` ＋ 啟動自動更新彈窗｜`schema_version = 16`）
- **下載免手動解除封鎖**：
  - [main.py](main.py)：啟動載入 `webview` 前自動清除根目錄與 `_internal/` 內 `.dll`、`.pyd`、`.exe` 的 Windows `Zone.Identifier` 封鎖標記，並自動載入啟用 `loadFromRemoteSources="true"` 的 `.NET` 設定。
  - [build_release.py](tools/build_release.py)：打包時自動將 `LuminaWallpaperTank.exe.config` 放在執行檔同層，解決從瀏覽器下載或 OneDrive 目錄解壓後 `Python.Runtime.dll` 無法載入的問題。
- **啟動自動檢查更新彈窗**：
  - 每次開啟程式於背景檢查 GitHub Releases 新版本；發現新版自動彈出陽光微光海島繪本風視窗，提供「立即下載並更新」（含即時下載進度條與 SHA-256 校驗）與「跳過更新」（下次啟動仍會再檢查提示）。
- **視覺統一與商店體驗**：
  - 全部子介面統一為陽光海島奶油海藍果凍繪本風；新增商店「原色自動出售／異色自動出售」開關與 7 張 Warm Storybook 手繪素材圖示及缺件來源魚圖示懸浮卡。

## v5.1.0（微光海島繪本風全面翻新・28 節點海潮星盤・五階盲養・升階工坊・備用水池｜`schema_version = 17`）
- **零壞檔 `v16 → v17` 安全遷移**：
  - 自動將舊存檔永久快照至 `%APPDATA%\LuminaWallpaperTank\backups\save_pre_v17_snapshot_<timestamp>.json`（獨立於 5 份滾動備份）。
  - 既有成魚品質從寬升格、幼魚鎖入 `hidden_quality`、舊圖鑑無損轉換至 `codex_v2`（並保留 `_legacy_codex_v16`）、舊 6 大天賦投入資源 100% 全額退費並贈送改版歡迎禮盒（`5,000 海貝 + 5 珍珠`）。
- **53 張全新溫潤手繪風 UI 與星盤圖示 & 視覺尺寸修正**：
  - 套用 `U1–U3` / `T1–T4` 全數 53 張透明去背手繪圖示（含 17 顆導覽鈕、3 種貨幣、5 色皇冠與 28 個星盤節點專屬圖示）。
  - 修復跨 DPI 縮放比例（`768p / 1080p / 2K / 4K` 一致比例），小蝸牛與寄居蟹調整為 1.5x 等比體型；實作五階品質體型階梯（`常鱗 1.00 → 虹霓 1.64`）、雙字泡泡體徽章與皇冠魚頭頂五色皇冠。
- **28 節點《微光海潮星盤》**：
  - 中心 `core_lumina` + 北／東／南／西四大分支共 28 節點與 4 顆 Keystone 大天賦，採溫潤羊皮紙節點底盤提升對比，支援拖曳平移、滾輪縮放、臨時全螢幕模式（`Esc` 縮小）與海貝洗點重置。
- **五階盲養品質、Mstar 式拚升階工坊、備用水池與商店精簡**：
  - 實作 `常鱗 / 碧輝 / 琉璃 / 星輝 / 虹霓` 幼魚盲養鑑定與同種虹霓溫柔保底（`+0.3%`）。
  - 新增 **Mstar 式拚升階工坊**（絕不碎魚、失敗累積祝福值滿 100% 必過）。
  - 新增 **備用水池（30 → 500 格）**，修復重複監聽導致的「找不到該條魚」問題，支援單條與批次移入、防連點鎖定、珍珠泡泡球拋物線飛入與水花過渡動畫。
  - 商店精簡僅保留 T1–T6 主線魚種，15 大主題分館轉入融合實驗室（支援按等級門檻與配方過濾）。

## v5.1.1（自動更新靜默無黑窗、DLL 鎖檔與無限視窗徹底修復｜`schema_version = 17`）
- **徹底消除黑窗與無限彈窗迴圈**：[updater.py](core/updater.py) 改以 `CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP` + `STARTF_USESHOWWINDOW(SW_HIDE)` 啟動更新跳板（取代會於 Windows 11 彈出終端機視窗的 `DETACHED_PROCESS`），並自動優先複製暫存 `payload/tools/updater_trampoline.bat` 至暫存目錄執行，完全不鎖定遊戲資料夾。
- **解決 `_internal\libffi-8.dll` / `libssl-3.dll` 錯誤 32 鎖檔**：
  - [bridge_api.py](core/bridge_api.py) `apply_update()` 在完成原子存檔與 `shutdown()` 後強制執行 `os._exit(0)`，保證舊 `.exe` 行程確實結束並釋放所有 DLL。
  - [updater_trampoline.bat](tools/updater_trampoline.bat) 改採精確 CSV PID 檢查（`findstr /C:",\"%WAIT_PID%\","`），逾時自動 `taskkill /PID ... /T /F` 並清理殘留 `LuminaWallpaperTank.exe`，`robocopy` 重試降為 `/R:2 /W:1` 避免卡死數分鐘。
- **更新日誌與正確工作目錄重啟**：全程寫入 `%APPDATA%\LuminaWallpaperTank\updater.log`，重啟改採 `start "" /D "%TARGET_DIR%"` 並於完成後清理暫存 payload。

## v5.1.2（裝飾擴充至 173 件＋65 張新實圖＋取消 45 隻自動降頻｜`schema_version = 17`）
- **裝飾目錄擴充（72 → 173 件）**：Lv.1–20 每級至少 2 件、Lv.21–150 每級至少 1 件，全面填補等級空窗，並附上 `prompts/GPT_DECOR_EXPANSION_PROMPTS.md` 12 批交接繪圖包。
- **新增 65 張 ChatGPT 手繪透明實圖（0 問題通過檢查）**：
  - Lv.1–20 全部 **20 件新裝飾實圖**（`assets/decor/` 合計 **66 張**，包含 2 款新底砂與 18 款可自由擺放的中／前景裝飾）。
  - **45 種新魚實圖**（`assets/fish/` 合計 **275 張**，涵蓋花語、甜點、海底王國、四季限定與熱帶遠洋擴充魚種）。
- **取消超過 45 隻魚自動降頻**：`frontend/renderer.js` 改為僅在玩家主動開啟「省電效能模式」時才啟用隔幀網格降載（`_throttleFishMesh = this.lowPowerMode`）。

## v5.1.3（防存檔降版護盾・圖鑑單調合併・備用水池安全快照｜`schema_version = 17`）
- **高版本存檔防降版護盾**：[save_manager.py](core/save_manager.py) 偵測到 `save.json` 之 `schema_version` 高於程式支援版本時，自動建立永久快照（`save_newer_schema_snapshot_*.json`）、保留原檔欄位並**拒絕覆寫降版**，徹底杜絕舊版 `.exe` 洗掉新版水池／圖鑑／五階品質。
- **圖鑑 `codex_v2` 單調聯集 & 水池容量保護**：每次存檔自動聯集磁碟上既有 `codex_v2`（`seen_qualities`、`crowned_qualities`、`pity_prism_bonus`）並維持 `max(reserve_pool_cap)`，確保圖鑑皇冠紀錄與擴充格子只進不退。
- **備用水池歸零異常快照**：當磁碟上原本有 `>= 2` 條水池魚而準備寫入為 `0` 條時，自動建立永久備份 `save_reserve_guard_*.json`（不受 5 份滾動備份清除）。
- 同步更新專案根目錄之 `LuminaWallpaperTank.exe` 與 `_internal/` 至 `v5.1.3`。

## v5.1.4（逐螢幕獨立裝飾擺放・精簡系統匣選單・原創視覺命名淨化｜`schema_version = 17`）
- **逐螢幕獨立裝飾座標（`monitor_index`）**：自由擺放的中／前景裝飾改為綁定所屬螢幕（`0` = 主螢幕、`1` = 第二螢幕）並以螢幕內相對比例定位；單螢幕與雙螢幕切換時不再互相拉寬，副螢幕未連接時其裝飾暫時隱藏並完整保留於存檔與造景配置。
- **精簡系統匣右鍵選單**：移除「一鍵收成全缸寶物」與「重新掃描 assets 素材」，保留模式切換、切換水箱、桌面微光時鐘、立即存檔、重置存檔與存檔並關閉遊戲。
- **原創視覺命名統一**：清理全倉庫檔案與歷史 Release 說明文字，統一採用原創溫潤海島繪本風用語並加入自動化測試防線。

## v5.2.0（多元海洋珍靈生態系・三層立體箱庭・全造型實圖免安裝 .exe｜schema_version = 18）
- **零壞檔 `v17 → v18` 安全遷移與雙獨立防塞爆槽位**：
  - [save_manager.py](core/save_manager.py) 遷移前自動將舊存檔永久快照至 `%APPDATA%\LuminaWallpaperTank\backups\save_pre_v18_snapshot_<timestamp>.json`（獨立於 5 份滾動備份），為每座水箱補齊獨立的「底棲生態位（`benthic_slots` 3→6，僅耗海貝幣）」與「海域巡遊主秀位（`pelagic_show_slots` 1→2，消耗海貝＋珍珠）」，既有魚隻與備用水池 100% 無損繼承。
  - 購買、融合領取、跨缸轉移與備用水池取回皆依 `ecology_layer` 精準檢查對應槽位容量。
- **34 種全新非寵物「海洋珍靈」（總物種 3,534 種・31 道融合配方）**：
  - 新增 [v52_marine_fauna.json](data/fish_packs/v52_marine_fauna.json)（18 種 T1–T6 商店常駐種＋16 種融合實驗室限定稀有種），與 42 隻特殊寵物完全區隔；全數參與五階盲養品質（`常鱗→碧輝→琉璃→星輝→虹霓`）、五色立體皇冠、專屬掉落物、備用水池與 Mstar 升階工坊。
- **三層生態渲染與六大專屬動態**：
  - [renderer.js](frontend/renderer.js)、[pixi_mesh_animator.js](frontend/pixi_mesh_animator.js)、[particles.js](frontend/particles.js)：實作底棲層（蝦蟹小碎步橫走彈跳揮螯、花園鰻遇滑鼠靠近害羞縮砂／離開 1.5 秒緩慢探頭）、中層慢活層（海龜／魔鬼魚低頻慢拍滑翔、小飛象章魚／冰海精靈輕盈浮游）、上層／遠景巡遊層（白鯨每 25–40 秒吐出擴散氣泡圈、座頭鯨與藍鯨於背景後柔和海霧中景層緩慢滑過灑落微光浮游粒子）。
  - 完整鎖定 `1080p` 跨 DPI 等比縮放尺寸，並於商店、融合實驗室與水箱名冊顯示「底棲／慢活／巡遊主秀」標籤與三組獨立槽位餘額。
- **84 張全新手繪與精修多色實圖（零警告通過檢查）**：
  - 歸檔 60 張全新手繪透明 PNG（含 5/5 齊全之星雲水箱背景 `tank05_nebula_bg.png`、12 隻寵物、30 種魚、7 件裝飾與 10 張海洋珍靈母圖／專屬圖，包含 `mf_base_dolphin.png`）。
  - 以保留暖琥珀眼神、高光與溫潤海島繪本筆觸之局部色階轉繪技術，完成全部 **24 種衍生海洋珍靈** 1024×1024 RGBA 實圖（含紅白水晶蝦條紋、蘇拉威西白襪蝦白足、藍金剛漸層、星背小海龜金星、極光魔鬼魚漸層、小虎鯨白眼斑、北極／星雲獨角鯨螺旋角等）；全套 34 種海洋珍靈中 **33 種具備完整實圖**，冰海精靈採專屬水彩 Fallback 呈現。

## v5.2.1（緊急修復花園鰻渲染卡頓・主螢幕更新視窗・背景靜默下載｜schema_version = 18）
- **修復花園鰻凍結畫面（`isCrystal` 宣告順序異常）**：修正 [pixi_mesh_animator.js](frontend/pixi_mesh_animator.js) `updateVisual()` 中花園鰻分支提前讀取 `isCrystal` 的 TDZ `ReferenceError`，徹底解決購入花園鰻後寵物、點擊特效、`+EXP` 與 `-Xm` 浮字停住的問題；同時於 [renderer.js](frontend/renderer.js) 強化 `_tick()` 逐魚與分模組異常隔離、支援花園鰻進食與精準點擊，並新增 34 種海洋珍靈 Node.js 實跑測試防線。
- **雙螢幕彈窗全面錨定主螢幕**：修正更新提示、離線收益與歡迎彈窗偏移至兩螢幕中間的問題，居中顯示於主螢幕。
- **背景靜默下載與完成重啟通知**：點選「背景下載更新」後立即收合不中斷遊玩，左上角顯示海玻璃進度膠囊；下載與 SHA-256 校驗完成後再彈出暖金珊瑚「更新完成・請重啟遊戲」視窗，並與設定分頁「檢查更新」即時連動。

## v5.2.2（龜蟹蝦專屬步態・花園鰻加大轉頭・Tab 換水箱・WebP 打包瘦身・50 張新魚實圖｜schema_version = 18）
- **花園鰻放大與浮游寵物轉向**：花園鰻邏輯高度放大至 `88–118px`（存在感提升約 1.8×），支援隨機左右初始朝向、自然轉頭與朝飼料張望；海馬等非對稱浮游寵物往左游面左、往右游面右。
- **龜／鰩／蟹／蝦專屬物理步態**：海龜與魔鬼魚採「划水加速→長距滑翔」大弧線（抑制龜甲軟彎）；小飛象章魚／冰海精靈採傘狀脈動浮游；螃蟹／龍蝦採「停停走走踮腳橫走＋側步＋剛性硬殼＋揮螯」；蝦類採「低頭啄砂＋拋物線彈跳」。
- **互動模式 `Tab` 快速換水箱**：新增 `Tab`／`Shift+Tab` 輪切已解鎖水箱（不干擾 `Alt+Tab`、`Ctrl+Tab` 與穿透打字）。
- **移除「重掃素材」與精簡分層自動備份**：移除設定頁開發按鈕；改為主存檔每 `60 秒`、AppData 每 `5 分鐘` 緊湊備份（當天保留每 5 分鐘 1 份，跨日自動整理為每日最多 6 份間隔 4 小時、上限 30 天）。
- **動態融合防暴衝・數值校準・50 張新魚實圖**：動態三件矩陣依等級鎖定候選池、校準熱帶包 18 隻早期異常等級魚種；新增 50 張手繪魚實圖（389 張魚圖全數 0 警告）。
- **WebP 自動裁邊預縮打包瘦身**：發行版打包自動轉存高品質透明 WebP（Q=90，母檔 PNG 原樣保留），搭配原生 `image/webp` 零耗能伺服，大幅縮減下載體積。
