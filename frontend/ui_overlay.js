/* Lumina Wallpaper Tank v3.1 - Full Interactive UI Overlay
 * Tabs: Shop, Pets (Lv.1-20), Daily+Weekly Orders, Decor, Tanks,
 *       Fusion Lab (+ Dynamic 3-Item Matrix), Codex, Talents, Stats, Settings.
 * Zero pure black, zero emojis, XSS-safe escapeHtml on all dynamic text.
 */
(function (root) {
  "use strict";

  const LOCK_SVG =
    '<svg viewBox="0 0 24 24" aria-hidden="true">' +
    '<rect x="6" y="10.5" width="12" height="9" rx="2" fill="none" stroke="currentColor" stroke-width="2"/>' +
    '<path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>' +
    "</svg>";

  const PAVILION_LABELS = {
    all: "全部",
    base: "基礎",
    zodiac: "星座",
    shengxiao: "生肖",
    solar_terms: "節氣",
    tarot: "塔羅",
    tropical_ext: "熱帶",
    crystal_matrix: "水晶",
    botanical: "花語",
    steampunk: "蒸汽",
    patisserie: "甜點",
    art_gallery: "名畫",
    mythology: "神話",
    biolum: "極光",
    seasonal: "季節",
    evolution_branch: "進化",
    ocean_kingdom: "海國",
    celestial: "星界",
    marine_fauna: "海洋珍靈"
  };

  const ECOLOGY_LAYER_META = {
    benthic: { label: "底棲", cls: "eco-benthic" },
    mid_glider: { label: "慢活", cls: "eco-mid-glider" },
    pelagic_show: { label: "巡遊主秀", cls: "eco-pelagic" }
  };

  function renderEcologyTagHtml(spec) {
    if (!spec || !spec.ecology_layer) return "";
    const meta = ECOLOGY_LAYER_META[spec.ecology_layer];
    if (!meta) return "";
    return `<span class="eco-tag ${meta.cls}">${escapeHtml(meta.label)}</span>`;
  }

  const PET_ARCHETYPE_LABELS = {
    all: "全部",
    logistics: "後勤",
    keyboard: "鍵盤",
    mouse: "滑鼠",
    alchemy: "煉金",
    guardian: "守護",
    sakura: "櫻庭",
    economy: "經濟",
    synergy: "共鳴",
    mythic: "神獸"
  };

  const DECOR_LAYER_LABELS = {
    all: "全部",
    backdrop: "遠景",
    substrate: "底砂",
    midground: "中景",
    foreground: "前景",
    filter: "濾鏡"
  };

  const SET_LABELS = {
    reef_harmony: "珊瑚和諧",
    abyss_glow: "深淵微光",
    atlantis_ruins: "亞特蘭提斯",
    sakura_garden: "櫻花庭園",
    nebula_void: "星雲虛空"
  };

  const FAQ_CHEVRON_SVG =
    '<svg class="qa-chevron" viewBox="0 0 24 24" aria-hidden="true">' +
    '<path d="M6 9.5l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>' +
    "</svg>";

  const FAQ_ITEMS = [
    {
      q: "Q1：珍珠怎麼取得？",
      a:
        "珍珠共有以下 8 種取得來源：" +
        "<ul>" +
        "<li><strong>每日訂單</strong>：每日第 3 筆基礎訂單與加碼訂單（裝備海獺商販額外 +1 筆）交付各 +1 珍珠。</li>" +
        "<li><strong>每週史詩委託</strong>：每週 2 張史詩委託，交付分別獲得 +3 珍珠與 +5 珍珠。</li>" +
        "<li><strong>升級與超越</strong>：飼養員 Lv.3 起每次升級皆贈送珍珠（隨等級遞增），Lv.150+ 無限深海超越每階固定 +10 珍珠（另附贈 +15 深淵精華）。</li>" +
        "<li><strong>高階魚產出</strong>：皇冠魚（Stage 2）與星輝昇華魚（Stage 3）每次產出皆有機率直接掉落珍珠；在「星雲虛空水族館」珍珠機率額外 ×1.3。</li>" +
        "<li><strong>隨機事件</strong>：淘氣小章魚、海盜蟹、幸運瓶中信各 +1 珍珠，漂流深海寶箱 +2 珍珠（搭配重拳企鵝／劍魚守衛可加倍）。</li>" +
        "<li><strong>成就與圖鑑里程碑</strong>：18 項深海成就徽章與圖鑑收藏里程碑（收錄 10～3,500 種獎勵 +2～+300 珍珠）。</li>" +
        "<li><strong>販售高階魚</strong>：於魚隻個人檔案卡販售皇冠魚 +1 珍珠、販售星輝昇華魚 +3 珍珠。</li>" +
        "<li><strong>特殊寵物</strong>：珍珠蚌媽媽（每 4 小時孕育巨珠附贈 +1 珍珠）、海豚領航員（累積活躍打字 25 分鐘空投寶箱 +2 珍珠）、海鸚斥候（每日／每週訂單每單額外 +1 珍珠）。</li>" +
        "</ul>"
    },
    {
      q: "Q2：平常打字、Combo、Fever 與滑鼠對魚缸有什麼影響？",
      a:
        "<ul>" +
        "<li><strong>一般打字（上限 12/s）</strong>：全缸成魚冷卻 -1.5s × Combo 倍率 × Fever 倍率 × 洋流倍率，飼料條 +1，滿 30 自動灑 2 顆飼料（Fever 期間改灑 5 顆黃金飼料）。</li>" +
        "<li><strong>Combo 與 Fever（窗口 2.5 秒）</strong>：10 / 30 / 60 / 100 Combo 對應 1.2x / 1.5x / 2.0x / 3.0x 倍率。30 連擊額外多灑飼料並達成每日里程碑 +120 海貝；50 連擊若進駐電光水母會觸發連鎖閃電，隨機 2 條魚冷卻 -10 分鐘；100 連擊觸發 15 秒 Fever 黃金飼料雨（3.0x 加速，冷卻 90 秒）並達成每日里程碑 +240 海貝。</li>" +
        "<li><strong>Enter 終結技</strong>：Combo >= 5 鎖定最接近產出的魚推進 30～180 秒；Combo >= 25 有 15% 機率暴擊直接產出。</li>" +
        "<li><strong>Backspace / Delete（上限 6/s）</strong>：累積淨化能量、擦除缸壁青苔並提升水質潔淨度。</li>" +
        "<li><strong>滑鼠操作</strong>：左鍵點擊（上限 8/s）全缸冷卻 -1.0s 並充能飼料條 +0.8；滾輪每 5 格觸發 5 秒深海洋流（游速與進食成長加成、小蝸牛渦輪 2.5x）；滑鼠移動每滿 3,000px（冷卻 5 秒）加速冷卻並充能磁力海星。</li>" +
        "<li><strong>快捷鍵</strong>：Ctrl+C / V / S / Z 與 Alt+Tab（同鍵冷卻 3 秒）提供高權重加速，並觸發對應寵物（時光海龜跨缸加速 5 分鐘、鍊金海馬加速融合、章魚郵差跨缸代收）。</li>" +
        "<li><strong>隱私保證</strong>：全域監聽僅記錄事件類型、時間戳與頻率，絕不記錄任何按鍵明文或輸入法字元。</li>" +
        "</ul>"
    },
    {
      q: "Q3：海貝、珍珠、深淵精華三種貨幣分別用在哪裡？",
      a:
        "<ul>" +
        "<li><strong>海貝</strong>：購買觀賞魚、購買裝飾與多件自由造景、升級飼料品質工坊、購買與升級寵物、解鎖水箱、擴充單缸魚位／寵物槽、皇冠魚分支進化。</li>" +
        "<li><strong>珍珠</strong>：解鎖進階水箱、領養高階寵物與 Lv.5+ 寵物升級、飼料工坊 Lv.6+ 升級、高階單缸擴容、皇冠魚「留缸星輝昇華」（15 珍珠，3.5x 產值）與分支進化（2,500 海貝 + 3 珍珠）。</li>" +
        "<li><strong>深淵精華</strong>：由皇冠魚「放歸大海」、每週史詩委託、成就徽章、圖鑑里程碑與 Lv.150+ 超越獲得，專用於升級「天賦」分頁的 6 大深海全域天賦樹（跨所有水箱永久生效）。</li>" +
        "</ul>"
    },
    {
      q: "Q4：飼養員經驗（EXP）怎麼來？打字會直接加經驗嗎？",
      a:
        "<ul>" +
        "<li><strong>不會靠打字次數直接加經驗</strong>：敲擊、Combo、Fever、手動投餵與幼魚成長皆不會直接增加 EXP，每日陪伴里程碑則改發海貝。</li>" +
        "<li><strong>核心來源（產出即時入帳）</strong>：魚兒每次掉落資源的當下立即獲得一次經驗（不需等待撿取，也不會重複計算）：成魚 1.0x、皇冠魚 1.5x、星輝昇華魚 2.0x，若掉落為珍珠再 ×1.25。</li>" +
        "<li><strong>鍵鼠與餵食的作用</strong>：用於加速幼魚成長與縮短成魚產出冷卻，間接加快經驗累積；另外每日／每週訂單、隨機事件、圖鑑里程碑、成就、飼料升級與昇華／進化也會提供輔助 EXP。</li>" +
        "</ul>"
    },
    {
      q: "Q5：Alt+H 穿透模式與互動模式差在哪？為什麼某些視窗打字沒感應？",
      a:
        "<ul>" +
        "<li><strong>穿透模式（預設）</strong>：桌布常駐於桌面圖示後方，所有點擊與拖曳穿透回桌面與其他視窗、UI 100% 隱藏，背景持續感應鍵鼠加速產出。</li>" +
        "<li><strong>互動模式（Alt+H 或系統匣切換）</strong>：顯示頂部工具列與狀態 HUD，可投餵、拾取寶物、開啟魚隻檔案卡、施放寵物技能、自由造景，並使用 Esc / 1–0 / C / P 快捷鍵。</li>" +
        "<li><strong>為何某些視窗打字沒感應</strong>：基於 Windows UIPI（使用者介面權限隔離）安全機制，若前景視窗為「以系統管理員身分執行」（如管理員終端機、工作管理員、部分防作弊遊戲等），系統會阻擋一般權限程式接收該視窗的鍵鼠事件；切回一般應用程式視窗即可恢復感應。</li>" +
        "</ul>"
    },
    {
      q: "Q6：魚會餓死嗎？關閉程式還有進度嗎？",
      a:
        "<ul>" +
        "<li><strong>零死亡懲罰</strong>：魚兒永遠不會餓死。閒置未進食達 30 分鐘只會進入飢餓並暫停產出，打字或投餵即立刻恢復（進駐時光海龜可減緩飢餓速率 50%）。</li>" +
        "<li><strong>離線結算</strong>：關閉程式後再次開啟會依離線時間自動結算產出，基礎上限 <strong>24 小時</strong>（基礎效率 70%，可透過深海靜眠天賦與迷你星鯨／時光海龜提升至最高 100%）；進駐「時空龍蝦王」可將離線上限延至 <strong>48 小時</strong>。</li>" +
        "</ul>"
    },
    {
      q: "Q7：時光微縮發條怎麼拿到？有什麼用？",
      a:
        "<ul>" +
        "<li><strong>取得方式（2 種）</strong>：隨機事件「幸運瓶中信」單擊開啟 +1 枚（海鸚斥候可提升隨機事件頻率 1.35x）；互動模式點擊「時空龍蝦王」發動每日「時間潮汐」主動技能 +1 枚。</li>" +
        "<li><strong>使用方式</strong>：開啟魚隻個人檔案卡消耗 1 枚，幼魚可立即成長 +3（達標直接轉為成魚），成魚／皇冠魚／星輝魚則單體產出倒數直接推進 <strong>2 小時</strong> 並即時結算掉落。</li>" +
        "</ul>"
    },
    {
      q: "Q8：怎麼備份存檔或換到另一台電腦繼續玩？",
      a:
        "<ul>" +
        "<li><strong>精簡分層自動備份</strong>：系統每 60 秒原子更新主存檔（save.tmp → 驗證 → save.bak → save.json）；並每 5 分鐘於 %APPDATA%\\LuminaWallpaperTank\\backups\\ 建立精簡壓縮備份：<strong>今天</strong>保留每 5 分鐘 1 份，跨日後自動整理為<strong>每天最多 6 份（間隔 4 小時）</strong>，最多保留 30 天，不佔磁碟空間。</li>" +
        "<li><strong>跨電腦與 Google Drive 接手</strong>：先於原電腦由系統匣點「存檔並關閉遊戲」確保進度完整寫入 save.json → 等待 Google Drive 同步完成（或手動將 save.json 複製到新電腦專案根目錄）→ 再啟動新電腦遊戲。請避免兩台電腦同時開啟造成覆寫衝突，舊版存檔會自動無損升級。</li>" +
        "</ul>"
    }
  ];

  function hasPyWebView() {
    return typeof root.pywebview !== "undefined" && root.pywebview && root.pywebview.api;
  }

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function formatCycleLabel(sec) {
    const s = Math.max(1, Number(sec) || 3600);
    if (s >= 3600) {
      const hrs = s / 3600;
      const label = Number.isInteger(hrs) ? String(hrs) : hrs.toFixed(1).replace(/\.0$/, "");
      return `每 ${label} 小時掉落 1 次`;
    }
    const mins = Math.max(1, Math.round(s / 60));
    return `每 ${mins} 分鐘掉落 1 次`;
  }

  function formatCycleShort(sec) {
    const s = Math.max(1, Number(sec) || 3600);
    if (s >= 3600) {
      const hrs = s / 3600;
      const label = Number.isInteger(hrs) ? String(hrs) : hrs.toFixed(1).replace(/\.0$/, "");
      return `每 ${label}h`;
    }
    const mins = Math.max(1, Math.round(s / 60));
    return `每 ${mins}m`;
  }

  function formatHMS(sec) {
    const s = Math.max(0, Math.floor(Number(sec) || 0));
    const hh = String(Math.floor(s / 3600)).padStart(2, "0");
    const mm = String(Math.floor((s % 3600) / 60)).padStart(2, "0");
    const ss = String(s % 60).padStart(2, "0");
    return `${hh}:${mm}:${ss}`;
  }

  function formatMS(sec) {
    const s = Math.max(0, Math.floor(Number(sec) || 0));
    const mm = String(Math.floor(s / 60)).padStart(2, "0");
    const ss = String(s % 60).padStart(2, "0");
    return `${mm}:${ss}`;
  }

  function formatAdoptedDate(tsSec) {
    const d = new Date((Number(tsSec) || Date.now() / 1000) * 1000);
    const y = d.getFullYear();
    const m = String(d.getMonth() + 1).padStart(2, "0");
    const day = String(d.getDate()).padStart(2, "0");
    const days = Math.max(1, Math.floor((Date.now() / 1000 - (Number(tsSec) || Date.now() / 1000)) / 86400) + 1);
    return `${y}/${m}/${day} 領養 · 已陪伴 ${days} 天`;
  }

  function bootstrap() {
    const canvas = document.getElementById("pixi-canvas");
    const topBarWrap = document.getElementById("top-bar-wrap");
    const drawerPanel = document.getElementById("drawer-panel");
    const drawerTitle = document.getElementById("drawer-title");
    const drawerMeta = document.getElementById("drawer-meta");
    const drawerCloseBtn = document.getElementById("drawer-close-btn");
    const drawerToolbar = document.getElementById("drawer-toolbar");
    const drawerGrid = document.getElementById("drawer-grid");
    const drawerCustom = document.getElementById("drawer-custom");
    const settingsPanel = document.getElementById("settings-panel");
    const navBtns = Array.from(document.querySelectorAll(".nav-btn[data-tab]"));
    const btnCollectAll = document.getElementById("btn-collect-all");
    const collectAllBadge = document.getElementById("collect-all-badge");
    const btnDecorMode = document.getElementById("btn-decor-mode");
    const decorModeBanner = document.getElementById("decor-mode-banner");
    const btnDecorExit = document.getElementById("btn-decor-exit");
    const decorActionBar = document.getElementById("decor-action-bar");
    const decorSelName = document.getElementById("decor-sel-name");
    const decorSelScale = document.getElementById("decor-sel-scale");
    const decorActFlip = document.getElementById("decor-act-flip");
    const decorActSmaller = document.getElementById("decor-act-smaller");
    const decorActLarger = document.getElementById("decor-act-larger");
    const decorActDup = document.getElementById("decor-act-dup");
    const decorActRemove = document.getElementById("decor-act-remove");
    const btnSnapshot = document.getElementById("btn-snapshot");
    const btnClean = document.getElementById("btn-clean-algae");
    const desktopClock = document.getElementById("desktop-clock");
    const clockTime = document.getElementById("clock-time");
    const clockDate = document.getElementById("clock-date");
    const desktopCombo = document.getElementById("desktop-combo");
    const dcomboValue = document.getElementById("dcombo-value");
    const dcomboSuffix = document.getElementById("dcombo-suffix");
    const dcomboTier = document.getElementById("dcombo-tier");
    const dcomboFill = document.getElementById("dcombo-fill");
    let lastBubbleDigitStr = "";
    const BUBBLE_DIGIT_URLS = Array.from({ length: 10 }, (_, d) => `bubble_digits/${d}.png`);
    for (const u of BUBBLE_DIGIT_URLS) {
      const pre = new Image();
      pre.src = u;
    }
    const btnLock = document.getElementById("btn-lock-mode");
    const toastMsg = document.getElementById("toast-msg");
    const petUpgradeTooltip = document.getElementById("pet-upgrade-tooltip");
    const itemSourceTooltip = document.getElementById("item-source-tooltip");
    const modeToast = document.getElementById("mode-toast");
    const modeToastText = document.getElementById("mode-toast-text");
    const modeIconLock = document.getElementById("mode-icon-lock");
    const modeIconHand = document.getElementById("mode-icon-hand");

    const hudLevel = document.getElementById("hud-level");
    const hudTitle = document.getElementById("hud-title");
    const hudExpText = document.getElementById("hud-exp-text");
    const hudExpFill = document.getElementById("hud-exp-fill");
    const hudShells = document.getElementById("hud-shells");
    const hudPearls = document.getElementById("hud-pearls");
    const hudQuality = document.getElementById("hud-quality");
    const hudEssence = document.getElementById("hud-essence");
    const hudCombo = document.getElementById("hud-combo");

    // Fish Inspector Card elements
    const inspector = document.getElementById("fish-inspector");
    const inspClose = document.getElementById("inspector-close");
    const inspImg = document.getElementById("inspector-img");
    const inspName = document.getElementById("inspector-name");
    const inspEditBtn = document.getElementById("inspector-edit-btn");
    const inspNickForm = document.getElementById("inspector-nick-form");
    const inspNickInput = document.getElementById("inspector-nick-input");
    const inspNickSave = document.getElementById("inspector-nick-save");
    const inspSpecies = document.getElementById("inspector-species");
    const inspTier = document.getElementById("inspector-tier");
    const inspStage = document.getElementById("inspector-stage");
    const inspVariant = document.getElementById("inspector-variant");
    const inspStars = document.getElementById("inspector-stars");
    const inspAdopted = document.getElementById("inspector-adopted");
    const inspDropInfo = document.getElementById("inspector-drop-info");
    const inspGrowthLabel = document.getElementById("inspector-growth-label");
    const inspGrowthVal = document.getElementById("inspector-growth-val");
    const inspGrowthFill = document.getElementById("inspector-growth-fill");
    const inspFeedStatus = document.getElementById("inspector-feed-status");
    const inspDropTimer = document.getElementById("inspector-drop-timer");
    const inspTotalFeeds = document.getElementById("inspector-total-feeds");
    const inspTotalDrops = document.getElementById("inspector-total-drops");
    const inspTotalShells = document.getElementById("inspector-total-shells");
    const inspTotalPearls = document.getElementById("inspector-total-pearls");
    const inspFeedBtn = document.getElementById("inspector-feed-btn");
    const inspSpringBtn = document.getElementById("inspector-spring-btn");
    const inspAscendBtn = document.getElementById("inspector-ascend-btn");
    const inspEvolveBtn = document.getElementById("inspector-evolve-btn");
    const inspSellBtn = document.getElementById("inspector-sell-btn");
    const inspReserveBtn = document.getElementById("inspector-reserve-btn");
    const inspReleaseBtn = document.getElementById("inspector-release-btn");
    const inspTransferRow = document.getElementById("inspector-transfer-row");
    const inspTransferSelect = document.getElementById("inspector-transfer-select");
    const inspTransferBtn = document.getElementById("inspector-transfer-btn");
    const inspEvolveList = document.getElementById("inspector-evolve-list");

    // Offline Summary Modal
    const offlineModal = document.getElementById("offline-modal");
    const offlineBody = document.getElementById("offline-body");
    const offlineDismiss = document.getElementById("offline-dismiss");

    // Top bar container (also used for temporary Star Chart fullscreen mode)
    let starChartFullscreen = false;

    function setStarChartFullscreen(on) {
      starChartFullscreen = Boolean(on);
      if (topBarWrap) {
        topBarWrap.classList.toggle("starchart-fullscreen", starChartFullscreen);
      }
    }

    // v5.1 Migration Welcome Gift Modal
    const v51WelcomeModal = document.getElementById("v51-welcome-modal");
    const v51WelcomeBody = document.getElementById("v51-welcome-body");
    const v51WelcomeClaim = document.getElementById("v51-welcome-claim");

    // v5.1 UI Hot-Load Cache & Interactive View State
    let uiAssetsMap = {};
    let fusionPavilionFilter = "zodiac";
    let fusionPavilionCache = {};
    let workshopSelectedUid = null;
    let workshopMode = "star";
    let workshopLastFx = null;
    let starChartZoom = 1.0;
    let starChartPanX = 0;
    let starChartPanY = 0;
    let starChartSelectedId = "core_lumina";
    let starChartDragging = false;
    let starChartDragStartX = 0;
    let starChartDragStartY = 0;
    let starChartPanOriginX = 0;
    let starChartPanOriginY = 0;

    const QUALITY_META = {
      normal: { label: "常鱗", color: "#F8FAFC", stroke: "#94A3B8" },
      jade:   { label: "碧輝", color: "#34D399", stroke: "#059669" },
      azure:  { label: "琉璃", color: "#38BDF8", stroke: "#0284C7" },
      astral: { label: "星輝", color: "#A78BFA", stroke: "#6D28D9" },
      prism:  { label: "虹霓", color: "#FB923C", stroke: "#EA580C" }
    };
    const QUALITY_ORDER = ["normal", "jade", "azure", "astral", "prism"];
    const FUSION_PAVILION_LIST = [
      ["zodiac", "星座"], ["shengxiao", "生肖"], ["solar_terms", "節氣"],
      ["tarot", "塔羅"], ["crystal_matrix", "水晶"], ["botanical", "花語"],
      ["steampunk", "蒸汽"], ["patisserie", "甜點"], ["art_gallery", "名畫"],
      ["mythology", "神話"], ["biolum", "極光"], ["seasonal", "季節"],
      ["evolution_branch", "進化"], ["ocean_kingdom", "海國"], ["celestial", "星界"]
    ];

    function miniCrownSvg(colorHex) {
      return `<svg class="q-crown-dot" viewBox="0 0 16 12" aria-hidden="true"><path d="M2 10L1.5 3.5l3.5 3L8 1.5l3 5 3.5-3L14 10z" fill="${colorHex || "#F6C46D"}" stroke="#8C5A18" stroke-width="1" stroke-linejoin="round"/></svg>`;
    }

    function renderQualityBadgeHtml(quality, revealed, opts) {
      const o = opts || {};
      if (!revealed || !quality || !QUALITY_META[quality]) {
        return `<span class="q-bubble unrevealed">未鑑定 ?</span>`;
      }
      const meta = QUALITY_META[quality];
      const cls = o.crowned ? `crowned q-${quality}` : (o.lit ? `lit q-${quality}` : (o.seen ? `seen` : ``));
      const crownUrl = uiAssetsMap[`crown_${quality}`];
      const crownHtml = o.crowned
        ? (crownUrl ? `<img class="q-crown-dot" src="${crownUrl}" alt="" />` : miniCrownSvg(meta.color))
        : "";
      return `<span class="q-bubble ${cls}">${crownHtml}${escapeHtml(meta.label)}</span>`;
    }

    function applyUiAssetOverrides(assetsMap) {
      if (!assetsMap || typeof assetsMap !== "object") return;
      uiAssetsMap = Object.assign({}, assetsMap);
      document.querySelectorAll("[data-ui-asset]").forEach((el) => {
        const key = el.getAttribute("data-ui-asset");
        const url = key ? assetsMap[key] : "";
        const existingImg = el.querySelector(".ui-hot-img");
        const fallbackSvg = el.querySelector("svg");
        if (!url) {
          if (existingImg) existingImg.remove();
          if (fallbackSvg) fallbackSvg.style.display = "";
          return;
        }
        const isHud = key.startsWith("currency_");
        if (existingImg && existingImg.getAttribute("src") === url) return;
        const img = existingImg || document.createElement("img");
        img.className = isHud ? "hud-ic-img ui-hot-img" : "nav-ic-img ui-hot-img";
        img.alt = "";
        img.onload = () => {
          if (fallbackSvg) fallbackSvg.style.display = "none";
        };
        img.onerror = () => {
          img.remove();
          if (fallbackSvg) fallbackSvg.style.display = "";
        };
        img.src = url;
        if (!existingImg) {
          el.insertBefore(img, el.firstChild);
        }
      });
    }

    // Startup Auto-Update Prompt & Background Update Pill
    const updateModal = document.getElementById("update-modal");
    const updateHeaderTitle = document.getElementById("update-header-title");
    const updateSafeBadge = document.getElementById("update-safe-badge");
    const updateReadyBanner = document.getElementById("update-ready-banner");
    const updateLocalVer = document.getElementById("update-local-ver");
    const updateRemoteVer = document.getElementById("update-remote-ver");
    const updateChangelog = document.getElementById("update-changelog");
    const updateProgressWrap = document.getElementById("update-progress-wrap");
    const updateBarFill = document.getElementById("update-bar-fill");
    const updateProgressText = document.getElementById("update-progress-text");
    const btnUpdateNow = document.getElementById("btn-update-now");
    const btnUpdateSkip = document.getElementById("btn-update-skip");
    const updateBgPill = document.getElementById("update-bg-pill");
    const ubpTitle = document.getElementById("ubp-title");
    const ubpSub = document.getElementById("ubp-sub");
    const ubpFill = document.getElementById("ubp-fill");
    let updateInProgress = false;
    let updatePromptDismissed = false;
    let pendingReadyModal = false;
    let bgUpdateState = {
      status: "idle", // "idle" | "available" | "downloading" | "ready" | "error"
      progress: 0,
      message: "",
      remote_version: "",
      local_version: "",
      changelog: "",
      download_url: "",
      sha256: ""
    };

    let interactive = false;
    let activeTab = null;
    let snapshot = null;
    let cachedCatalogs = {
      fish: [],
      pets: [],
      decor: [],
      tanks: [],
      recipes: [],
      talents: [],
      tank: null
    };
    let itemNameMap = new Map();
    let itemSourceMap = new Map();
    let hoveredItemSourceKey = null;
    let shopVisibleCount = 36;
    let codexVisibleCount = 48;
    let shopFilter = "all";
    let shopSort = "default";
    let shopSearch = "";
    let shopUnlockedOnly = false;
    let petFilter = "all";
    let decorFilter = "all";
    let codexFilter = "all";
    let codexSearch = "";
    let codexOwnedOnly = false;
    let matrixSelection = [];
    let decorMode = false;
    let selectedDecorUid = null;
    let hoveredUpgradePetId = null;
    let hoveredNavBtn = null;
    let sellConfirmUid = null;
    let sellConfirmTimer = null;
    let releaseConfirmUid = null;
    let releaseConfirmTimer = null;
    let searchDebounceTimer = null;
    let appInfoCache = { version: "5.0.0", startup_enabled: false };
    let lastEnv = null;
    let lastNativeDomClickTs = 0;
    let lastNativeDomDownTs = 0;
    let lastNativeDomMoveTs = 0;
    let lastNativeDomWheelTs = 0;
    let lastNativeDomEscTs = 0;
    let lastNativeDomTabTs = 0;
    let tabSwitchBusy = false;
    let inspectorDragging = false;
    let inspectorDragOffX = 0;
    let inspectorDragOffY = 0;
    let selectedRosterUids = new Set();
    let batchSellConfirm = false;
    let batchSellConfirmTimer = null;
    let lastRosterTankId = null;
    let reserveTransferBusy = false;
    const recentReserveUids = new Map();
    let updateStatusText = "";

    let snapshotClientTs = Date.now() / 1000;
    let serverOffsetSec = 0;
    let toolbarHovered = false;
    let toastTimer = null;
    let modeToastTimer = null;
    let settingsSaveTimer = null;
    let comboHudEnabled = true;
    let liveFeverRemain = 0;
    let desktopComboFadeTimer = null;
    let desktopComboHideTimer = null;
    const SNAPSHOT_THROTTLE_MS = 300;
    let snapshotThrottleTimer = null;
    let snapshotInFlight = false;
    let snapshotPendingAfterFlight = false;
    let selectedFishUid = null;
    let inspectorTicker = null;
    let fusionTicker = null;

    const pixiApp = new root.LuminaPixiApp(canvas, {
      async onFeedFish(fishUid, golden) {
        if (!hasPyWebView()) return;
        if (root.LuminaAudio) root.LuminaAudio.playFeedDrop();
        const res = await root.pywebview.api.feed_fish(fishUid, Boolean(golden));
        if (res && res.result) {
          if (res.result.cdr_label) {
            pixiApp.spawnFeedAccelPopup(fishUid, res.result.cdr_label, Boolean(golden));
          }
          if (res.result.quality_revealed && !res.result.quality_revealed.already) {
            const qr = res.result.quality_revealed;
            if (pixiApp.triggerQualityRevealFx) pixiApp.triggerQualityRevealFx(fishUid, qr.quality);
            showToast(`品質揭曉！恭喜長大鑑定出【${qr.quality_name || qr.quality}】！`);
          } else if (res.result.evolved) {
            if (root.LuminaAudio) root.LuminaAudio.playLevelUp();
            showToast(res.result.stage >= 2 ? "恭喜進階皇冠魚，五色皇冠護體！" : "幼魚長大了，開始產出專屬寶物！");
          }
          if (res.result.spawned_drops && res.result.spawned_drops.length > 0) {
            pixiApp.handleEngineEvents({
              events: res.result.spawned_drops.map((d) => ({ type: "drop_spawned", drop: d }))
            });
          }
        }
        if (res && res.snapshot) applySnapshot(res.snapshot);
      },
      async onCollectDrop(dropId, x, y) {
        if (!hasPyWebView()) return;
        const res = await root.pywebview.api.collect_drop(dropId);
        if (res && res.ok && res.payload) {
          const p = res.payload;
          const isStar = Boolean(p.is_star_pearl);
          if (root.LuminaAudio) root.LuminaAudio.playPearlCollect(isStar);
          const popupLabel = isStar ? "+1 珍珠" : `+${Number(p.shell_value || 0)} 海貝`;
          pixiApp.spawnDropCollectFeedback(x, y, popupLabel, isStar);
          showToast(isStar ? "已撿取珍珠 +1" : `已撿取 ${p.item_name || "寶物"} (+${Number(p.shell_value || 0)} 海貝)`);
        }
        if (res && res.snapshot) applySnapshot(res.snapshot);
      },
      async onClickEvent(eventUid) {
        if (!hasPyWebView()) return;
        const res = await root.pywebview.api.click_event(eventUid);
        if (res && res.msg) showToast(res.msg);
        if (res && res.snapshot) applySnapshot(res.snapshot);
      },
      async onClickPet(petId) {
        if (!hasPyWebView()) return;
        const res = await root.pywebview.api.trigger_pet_skill(petId);
        if (res && res.msg) showToast(res.msg);
        if (res && res.events && res.events.length > 0) {
          pixiApp.handleEngineEvents({ events: res.events });
        }
        if (res && res.snapshot) applySnapshot(res.snapshot);
      },
      onSelectFish(uid) {
        selectedFishUid = uid || null;
        if (selectedFishUid && interactive && !decorMode) {
          openInspector(selectedFishUid);
        } else {
          closeInspector();
        }
      },
      onSelectDecor(uid) {
        selectedDecorUid = uid || null;
        updateDecorActionBar();
      },
      async onMoveDecor(uid, xNorm, yNorm, monitorIndex) {
        if (!hasPyWebView() || !uid) return;
        const monArg = monitorIndex !== undefined && monitorIndex !== null ? Number(monitorIndex) : null;
        const res = await root.pywebview.api.move_decor(uid, Number(xNorm), Number(yNorm), monArg);
        if (res && res.snapshot) applySnapshot(res.snapshot);
      },
      onAssetsReloaded() {
        if (activeTab && !drawerPanel.classList.contains("hidden") && activeTab !== "settings") {
          renderDrawer();
        }
        if (selectedFishUid && !inspector.classList.contains("hidden")) {
          renderInspector();
        }
      }
    });

    function getServerNow() {
      return Date.now() / 1000 + serverOffsetSec;
    }

    function showToast(msg) {
      if (!interactive || !toastMsg || !msg) return;
      toastMsg.textContent = msg;
      toastMsg.classList.add("show");
      if (toastTimer) clearTimeout(toastTimer);
      toastTimer = setTimeout(() => toastMsg.classList.remove("show"), 2200);
    }

    function scheduleThrottledSnapshot() {
      if (!hasPyWebView()) return;
      if (snapshotThrottleTimer) return;
      snapshotThrottleTimer = setTimeout(() => {
        snapshotThrottleTimer = null;
        if (snapshotInFlight) {
          snapshotPendingAfterFlight = true;
          return;
        }
        snapshotInFlight = true;
        root.pywebview.api.get_snapshot()
          .then((snap) => {
            if (snap) applySnapshot(snap);
          })
          .catch(() => {})
          .finally(() => {
            snapshotInFlight = false;
            if (snapshotPendingAfterFlight) {
              snapshotPendingAfterFlight = false;
              scheduleThrottledSnapshot();
            }
          });
      }, SNAPSHOT_THROTTLE_MS);
    }

    function clearDesktopComboTimers() {
      if (desktopComboFadeTimer) {
        clearTimeout(desktopComboFadeTimer);
        desktopComboFadeTimer = null;
      }
      if (desktopComboHideTimer) {
        clearTimeout(desktopComboHideTimer);
        desktopComboHideTimer = null;
      }
    }

    function hideDesktopComboImmediate() {
      clearDesktopComboTimers();
      lastBubbleDigitStr = "";
      if (!desktopCombo) return;
      desktopCombo.classList.remove("show");
      desktopCombo.classList.add("hidden");
    }

    function renderBubbleDigits(containerEl, numStr, prevStr) {
      if (!containerEl) return;
      const clean = String(numStr || "").replace(/[^0-9]/g, "");
      const prev = String(prevStr || "");
      const padDelta = clean.length - prev.length;
      const sameValue = clean === prev;
      containerEl.innerHTML = "";
      for (let i = 0; i < clean.length; i++) {
        const ch = clean[i];
        const img = document.createElement("img");
        img.src = `bubble_digits/${ch}.png`;
        img.alt = ch;
        img.decoding = "async";
        img.className = "bubble-digit";
        const prevIdx = i - padDelta;
        const digitChanged = prevIdx < 0 || prev[prevIdx] !== ch;
        const bounceLast = !sameValue && i === clean.length - 1;
        if (digitChanged || bounceLast) {
          img.classList.add("pop");
          img.style.animationDelay = `${Math.min(i * 22, 66)}ms`;
        }
        containerEl.appendChild(img);
      }
    }

    function updateDesktopCombo(comboRaw, feverRaw, isActivity) {
      if (!desktopCombo || !dcomboValue || !dcomboTier || !dcomboFill) return;
      const combo = Math.max(0, Math.floor(Number(comboRaw) || 0));
      const fever = Math.max(0, Number(feverRaw) || 0);
      liveFeverRemain = fever;

      if (!comboHudEnabled || (fever <= 0 && combo < 5)) {
        if (fever <= 0 && combo < 5 && !isActivity) {
          hideDesktopComboImmediate();
        }
        return;
      }

      clearDesktopComboTimers();
      desktopCombo.classList.remove("hidden", "stage-aqua", "stage-gold", "stage-coral", "stage-fever");

      let nextStr = "";
      if (fever > 0) {
        desktopCombo.classList.add("stage-fever");
        nextStr = String(Math.ceil(fever));
        renderBubbleDigits(dcomboValue, nextStr, lastBubbleDigitStr);
        if (dcomboSuffix) dcomboSuffix.textContent = "s";
        dcomboTier.textContent = "FEVER";
        dcomboTier.classList.remove("hidden");
        dcomboFill.style.width = "100%";
      } else {
        let pct = 0;
        if (combo >= 60) {
          desktopCombo.classList.add("stage-coral");
          pct = Math.min(100, ((combo - 60) / 40) * 100);
        } else if (combo >= 30) {
          desktopCombo.classList.add("stage-gold");
          pct = Math.min(100, ((combo - 30) / 30) * 100);
        } else {
          desktopCombo.classList.add("stage-aqua");
          pct = Math.min(100, (combo / 30) * 100);
        }
        nextStr = String(combo);
        renderBubbleDigits(dcomboValue, nextStr, lastBubbleDigitStr);
        if (dcomboSuffix) dcomboSuffix.textContent = "×";
        dcomboTier.textContent = "";
        dcomboTier.classList.add("hidden");
        dcomboFill.style.width = `${Math.max(6, pct).toFixed(1)}%`;
      }
      lastBubbleDigitStr = nextStr;

      desktopCombo.classList.add("show");
      if (fever <= 0) {
        desktopComboFadeTimer = setTimeout(() => {
          desktopCombo.classList.remove("show");
          desktopComboHideTimer = setTimeout(() => {
            if (!desktopCombo.classList.contains("show")) {
              desktopCombo.classList.add("hidden");
              lastBubbleDigitStr = "";
            }
          }, 380);
        }, 2500);
      }
    }

    function showModeToast(isInteractive) {
      if (!modeToast) return;
      modeToast.classList.toggle("interactive", isInteractive);
      modeIconLock.classList.toggle("hidden", isInteractive);
      modeIconHand.classList.toggle("hidden", !isInteractive);
      modeToastText.textContent = isInteractive
        ? "互動模式開啟 (Alt+H 鎖定穿透)"
        : "桌布穿透模式 (Alt+H 切換互動)";
      modeToast.classList.add("show");
      if (modeToastTimer) clearTimeout(modeToastTimer);
      modeToastTimer = setTimeout(() => modeToast.classList.remove("show"), 2000);
    }

    function setRevealed(show) {
      topBarWrap.classList.toggle("revealed", Boolean(show) && interactive);
    }

    function stopFusionTicker() {
      if (fusionTicker) {
        clearInterval(fusionTicker);
        fusionTicker = null;
      }
    }

    function startFusionTicker() {
      if (fusionTicker) return;
      fusionTicker = setInterval(() => {
        if (!interactive || activeTab !== "fusion" || !snapshot) {
          stopFusionTicker();
          return;
        }
        const elapsed = Math.max(0, Date.now() / 1000 - snapshotClientTs);
        const nodes = drawerCustom.querySelectorAll("[data-pod-remain]");
        nodes.forEach((el) => {
          const base = Number(el.getAttribute("data-pod-remain") || 0);
          const rem = Math.max(0, base - elapsed);
          el.textContent = rem <= 0 ? "可收成" : formatMS(rem);
        });
      }, 1000);
    }

    function findPlacedDecor(uid) {
      if (!snapshot || !snapshot.state || !uid) return null;
      return (snapshot.state.placed_decor || []).find((p) => p.uid === uid) || null;
    }

    function getSellButtonLabel(fishUid) {
      const st = (snapshot && snapshot.state) || {};
      const sellMap = st.fish_sell_values || {};
      const info = sellMap[fishUid];
      if (!info) return "販售魚隻";
      const extra = info.star_pearls > 0 ? `+${info.star_pearls}珍珠` : "";
      return `販售 (${info.shells}海貝${extra})`;
    }

    function triggerNavPoolPulse(targetSelector, deltaText) {
      const targetEl = document.querySelector(targetSelector);
      if (!targetEl) return;
      targetEl.classList.remove("nav-pool-pulse");
      void targetEl.offsetWidth;
      targetEl.classList.add("nav-pool-pulse");
      setTimeout(() => targetEl.classList.remove("nav-pool-pulse"), 600);
      if (deltaText) {
        const rect = targetEl.getBoundingClientRect();
        const badge = document.createElement("span");
        badge.className = "nav-pool-delta";
        badge.textContent = String(deltaText);
        badge.style.left = `${rect.left + rect.width * 0.5}px`;
        badge.style.top = `${Math.max(12, rect.top)}px`;
        document.body.appendChild(badge);
        setTimeout(() => badge.remove(), 800);
      }
    }

    function playFishArcToNav(previewUrl, startX, startY, targetSelector, deltaText, delayMs = 0) {
      const targetEl = document.querySelector(targetSelector);
      if (!targetEl) return;
      const run = () => {
        const rect = targetEl.getBoundingClientRect();
        const endX = rect.left + rect.width * 0.5;
        const endY = rect.top + rect.height * 0.5;
        const sx = typeof startX === "number" ? startX : window.innerWidth * 0.5;
        const sy = typeof startY === "number" ? startY : window.innerHeight * 0.5;
        const ctrlX = (sx + endX) * 0.5 + (sx < endX ? -40 : 40);
        const ctrlY = Math.min(sy, endY) - 90;
        const orb = document.createElement("div");
        orb.className = "fish-transfer-orb";
        if (previewUrl) {
          const im = document.createElement("img");
          im.src = previewUrl;
          im.alt = "";
          orb.appendChild(im);
        }
        orb.style.left = `${sx}px`;
        orb.style.top = `${sy}px`;
        document.body.appendChild(orb);

        const dur = 500;
        const t0 = performance.now();
        const step = (now) => {
          const t = Math.min(1, Math.max(0, (now - t0) / dur));
          const ease = 1 - Math.pow(1 - t, 3);
          const inv = 1 - ease;
          const x = inv * inv * sx + 2 * inv * ease * ctrlX + ease * ease * endX;
          const y = inv * inv * sy + 2 * inv * ease * ctrlY + ease * ease * endY;
          const sc = 1.0 - ease * 0.42;
          orb.style.left = `${x}px`;
          orb.style.top = `${y}px`;
          orb.style.transform = `scale(${sc.toFixed(3)})`;
          orb.style.opacity = t > 0.8 ? String(Math.max(0, (1 - t) / 0.2)) : "1";
          if (t < 1) {
            requestAnimationFrame(step);
          } else {
            orb.remove();
            if (deltaText) triggerNavPoolPulse(targetSelector, deltaText);
          }
        };
        requestAnimationFrame(step);
      };
      if (delayMs > 0) {
        setTimeout(run, delayMs);
      } else {
        run();
      }
    }

    function resetSellConfirm() {
      sellConfirmUid = null;
      if (sellConfirmTimer) {
        clearTimeout(sellConfirmTimer);
        sellConfirmTimer = null;
      }
      if (inspSellBtn) {
        inspSellBtn.textContent = selectedFishUid ? getSellButtonLabel(selectedFishUid) : "販售魚隻";
      }
    }

    function updateDecorActionBar() {
      if (!decorActionBar) return;
      if (!interactive || !decorMode || !selectedDecorUid) {
        decorActionBar.classList.add("hidden");
        return;
      }
      const inst = findPlacedDecor(selectedDecorUid);
      if (!inst) {
        selectedDecorUid = null;
        decorActionBar.classList.add("hidden");
        return;
      }
      const spec = (cachedCatalogs.decor || []).find((d) => d.id === inst.decor_id);
      if (decorSelName) decorSelName.textContent = spec ? spec.name : inst.decor_id;
      if (decorSelScale) decorSelScale.textContent = `${Math.round(Number(inst.scale || 1.0) * 100)}%`;
      decorActionBar.classList.remove("hidden");
    }

    function hidePetUpgradeTooltip() {
      hoveredUpgradePetId = null;
      if (petUpgradeTooltip) {
        petUpgradeTooltip.classList.add("hidden");
      }
    }

    function showPetUpgradeTooltip(petId, anchorEl) {
      if (!petUpgradeTooltip || !snapshot || !snapshot.state || !petId || !anchorEl) {
        hidePetUpgradeTooltip();
        return;
      }
      const previews = snapshot.state.pet_upgrade_previews || {};
      const info = previews[petId];
      if (!info) {
        hidePetUpgradeTooltip();
        return;
      }
      hoveredUpgradePetId = petId;
      const lvLine = info.is_max
        ? `Lv.${info.level} MAX`
        : `Lv.${info.level} → Lv.${info.next_level}`;
      const rowsHtml = (info.stats || [])
        .map((r) => {
          const valHtml = info.is_max
            ? `<span class="pet-tip-next">${escapeHtml(r.current)}</span>`
            : `<span class="pet-tip-cur">${escapeHtml(r.current)}</span>` +
              `<span class="pet-tip-arrow">→</span>` +
              `<span class="pet-tip-next">${escapeHtml(r.next)}</span>`;
          return `<div class="pet-tip-row"><span class="pet-tip-label">${escapeHtml(r.label)}</span><span class="pet-tip-vals">${valHtml}</span></div>`;
        })
        .join("");
      const powerRow = info.is_max
        ? `<div class="pet-tip-row"><span class="pet-tip-label">綜合效能係數</span><span class="pet-tip-vals"><span class="pet-tip-next">${info.power_pct}%</span></span></div>`
        : `<div class="pet-tip-row"><span class="pet-tip-label">綜合效能係數</span><span class="pet-tip-vals"><span class="pet-tip-cur">${info.power_pct}%</span><span class="pet-tip-arrow">→</span><span class="pet-tip-next">${info.next_power_pct}%</span></span></div>`;
      const msClass = info.milestone_unlocks_now ? "pet-tip-milestone unlock" : "pet-tip-milestone";
      const msPrefix = info.milestone_unlocks_now ? "本次升級解鎖：" : "外觀里程碑：";
      const costText = info.is_max
        ? "已達最高等級"
        : `${info.cost ? info.cost.shells : 0} 海貝${info.cost && info.cost.star_pearls ? ` + ${info.cost.star_pearls} 珍珠` : ""}`;
      petUpgradeTooltip.innerHTML =
        `<div class="pet-tip-head"><span class="pet-tip-title">${escapeHtml(info.name)}</span><span class="pet-tip-lv">${escapeHtml(lvLine)}</span></div>` +
        `<div class="pet-tip-rows">${rowsHtml}${powerRow}</div>` +
        `<div class="${msClass}">${escapeHtml(msPrefix + info.milestone)}</div>` +
        `<div class="pet-tip-foot"><span>${info.is_max ? "升級狀態" : "升級費用"}</span><span class="pet-tip-cost">${escapeHtml(costText)}</span></div>`;

      petUpgradeTooltip.classList.remove("hidden");
      const rect = anchorEl.getBoundingClientRect();
      const tipW = petUpgradeTooltip.offsetWidth || 268;
      const tipH = petUpgradeTooltip.offsetHeight || 152;
      let left = rect.left + rect.width * 0.5 - tipW * 0.5;
      left = Math.max(12, Math.min(window.innerWidth - tipW - 12, left));
      let top = rect.top - tipH - 10;
      if (top < 12) {
        top = Math.min(window.innerHeight - tipH - 12, rect.bottom + 10);
      }
      petUpgradeTooltip.style.left = `${Math.round(left)}px`;
      petUpgradeTooltip.style.top = `${Math.round(top)}px`;
    }

    function clearNavHover() {
      if (hoveredNavBtn) {
        hoveredNavBtn.classList.remove("is-hovered");
        hoveredNavBtn = null;
      }
    }

    function updateNavHoverAt(cx, cy) {
      if (!interactive) {
        clearNavHover();
        return;
      }
      const el = document.elementFromPoint(cx, cy);
      const btn = el && el.closest ? el.closest(".nav-btn") : null;
      if (btn === hoveredNavBtn) return;
      clearNavHover();
      if (btn) {
        hoveredNavBtn = btn;
        hoveredNavBtn.classList.add("is-hovered");
      }
    }

    function updatePetUpgradeTooltipAt(cx, cy) {
      if (!interactive || activeTab !== "pets" || drawerPanel.classList.contains("hidden")) {
        if (hoveredUpgradePetId) hidePetUpgradeTooltip();
        return;
      }
      const el = document.elementFromPoint(cx, cy);
      const btn = el && el.closest ? el.closest(".btn-up[data-pet-id]") : null;
      if (!btn) {
        if (hoveredUpgradePetId) hidePetUpgradeTooltip();
        return;
      }
      showPetUpgradeTooltip(btn.getAttribute("data-pet-id"), btn);
    }

    function hideItemSourceTooltip() {
      hoveredItemSourceKey = null;
      if (itemSourceTooltip) {
        itemSourceTooltip.classList.add("hidden");
      }
    }

    function getItemPreviewUrl(itemId) {
      const srcList = itemSourceMap.get(itemId) || [];
      const srcFish = srcList[0] || null;
      return pixiApp.getPreviewUrl(itemId, "item", srcFish);
    }

    function showItemSourceTooltip(itemId, anchorEl, haveQty, needQty) {
      if (!itemSourceTooltip || !snapshot || !snapshot.state || !itemId || !anchorEl) {
        hideItemSourceTooltip();
        return;
      }
      const have = Math.max(0, Number(haveQty || 0));
      const need = Math.max(0, Number(needQty || 0));
      const key = `${itemId}:${have}:${need}`;
      hoveredItemSourceKey = key;

      const st = snapshot.state;
      const itemName = getItemLabel(itemId);
      const itemImgUrl = getItemPreviewUrl(itemId);
      const isMissing = need > 0 && have < need;
      let statusTxt = `背包持有 ${have} 個`;
      if (need > 0) {
        statusTxt = isMissing ? `尚缺 ${need - have} 個（持有 ${have}/${need}）` : `素材已齊全（${have}/${need}）`;
      }

      const sources = itemSourceMap.get(itemId) || [];
      const tankCounts = {};
      for (const f of st.fish || []) {
        if (f && f.species_id) {
          tankCounts[f.species_id] = (tankCounts[f.species_id] || 0) + 1;
        }
      }

      let sourceBodyHtml = "";
      if (itemId === "star_pearl") {
        sourceBodyHtml =
          `<div class="src-tip-fish-row">` +
            `<div class="src-tip-fish-meta">` +
              `<div class="src-tip-fish-name">星輝珍珠取得來源</div>` +
              `<div class="src-tip-fish-sub">魚群機率掉落、每日訂單、隨機奇遇或放歸皇冠魚獲得。</div>` +
            `</div>` +
          `</div>`;
      } else if (sources.length === 0) {
        sourceBodyHtml =
          `<div class="src-tip-fish-row">` +
            `<div class="src-tip-fish-meta">` +
              `<div class="src-tip-fish-name">未知來源</div>` +
              `<div class="src-tip-fish-sub">可透過魚群掉落或活動事件收集。</div>` +
            `</div>` +
          `</div>`;
      } else {
        sourceBodyHtml = sources.slice(0, 3).map((spec) => {
          const fishImg = pixiApp.getPreviewUrl(spec.id, "fish", spec);
          const unlockLv = Number(spec.unlock_level || 1);
          const isLocked = Number(st.level || 1) < unlockLv;
          const ownCount = tankCounts[spec.id] || 0;
          const cycleTxt = formatCycleLabel((spec.drop && spec.drop.cycle_sec) || 3600);
          return (
            `<div class="src-tip-fish-row">` +
              `<img class="src-tip-fish-img" src="${fishImg}" alt="${escapeHtml(spec.name)}" />` +
              `<div class="src-tip-fish-meta">` +
                `<div class="src-tip-fish-top">` +
                  `<span class="src-tip-fish-name">${escapeHtml(spec.name)}</span>` +
                  `<span class="src-tip-tag">T${Number(spec.tier || 1)}</span>` +
                  `<span class="src-tip-tag${isLocked ? " locked" : ""}">Lv.${unlockLv}${isLocked ? " 解鎖" : ""}</span>` +
                `</div>` +
                `<div class="src-tip-fish-sub">${escapeHtml(cycleTxt)}</div>` +
                `<div class="src-tip-own${ownCount > 0 ? "" : " none"}">${ownCount > 0 ? `本缸已養 ${ownCount} 隻` : "尚未在本缸飼養 · 可至商店購買"}</div>` +
              `</div>` +
            `</div>`
          );
        }).join("");
      }

      itemSourceTooltip.innerHTML =
        `<div class="src-tip-head">` +
          `<img class="src-tip-item-img" src="${itemImgUrl}" alt="${escapeHtml(itemName)}" />` +
          `<div class="src-tip-head-meta">` +
            `<div class="src-tip-item-name">${escapeHtml(itemName)}</div>` +
            `<span class="src-tip-status${isMissing ? " missing" : ""}">${escapeHtml(statusTxt)}</span>` +
          `</div>` +
        `</div>` +
        `<div class="src-tip-section-title">取得來源</div>` +
        `<div class="src-tip-fish-list">${sourceBodyHtml}</div>`;

      itemSourceTooltip.classList.remove("hidden");
      const rect = anchorEl.getBoundingClientRect();
      const tipW = itemSourceTooltip.offsetWidth || 298;
      const tipH = itemSourceTooltip.offsetHeight || 168;
      let left = rect.left + rect.width * 0.5 - tipW * 0.5;
      left = Math.max(12, Math.min(window.innerWidth - tipW - 12, left));
      let top = rect.top - tipH - 10;
      if (top < 12) {
        top = Math.min(window.innerHeight - tipH - 12, rect.bottom + 10);
      }
      itemSourceTooltip.style.left = `${Math.round(left)}px`;
      itemSourceTooltip.style.top = `${Math.round(top)}px`;
    }

    function updateItemSourceTooltipAt(cx, cy) {
      if (
        !interactive ||
        (activeTab !== "fusion" && activeTab !== "orders") ||
        drawerPanel.classList.contains("hidden")
      ) {
        if (hoveredItemSourceKey) hideItemSourceTooltip();
        return;
      }
      const el = document.elementFromPoint(cx, cy);
      const target = el && el.closest ? el.closest("[data-item-id]") : null;
      if (!target) {
        if (hoveredItemSourceKey) hideItemSourceTooltip();
        return;
      }
      const iid = target.getAttribute("data-item-id");
      const have = Number(target.getAttribute("data-have") || 0);
      const need = Number(target.getAttribute("data-need") || 0);
      showItemSourceTooltip(iid, target, have, need);
    }

    function setDecorMode(next) {
      const target = Boolean(next) && interactive;
      decorMode = target;
      if (btnDecorMode) btnDecorMode.classList.toggle("active", decorMode);
      if (decorModeBanner) decorModeBanner.classList.toggle("hidden", !decorMode);
      pixiApp.setDecorMode(decorMode);
      if (decorMode) {
        hidePetUpgradeTooltip(); hideItemSourceTooltip();
        closeInspector();
        activeTab = null;
        stopFusionTicker();
        drawerPanel.classList.add("hidden");
        navBtns.forEach((b) => b.classList.remove("active"));
        showToast("已進入自由造景模式：可拖曳、縮放與水平翻轉中景／前景裝飾");
      } else {
        selectedDecorUid = null;
      }
      updateDecorActionBar();
    }

    function resetReleaseConfirm() {
      releaseConfirmUid = null;
      if (releaseConfirmTimer) {
        clearTimeout(releaseConfirmTimer);
        releaseConfirmTimer = null;
      }
      if (inspReleaseBtn) inspReleaseBtn.textContent = "放歸大海";
    }

    function centerInspector() {
      if (!inspector) return;
      const pmLeft = parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--pm-left")) || 0;
      const pmTop = parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--pm-top")) || 0;
      const pmWidth = parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--pm-width")) || window.innerWidth;
      const pmHeight = parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--pm-height")) || window.innerHeight;
      const safeRight = parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--safe-right")) || 26;
      const safeBottom = parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--safe-bottom")) || 56;
      const cardW = inspector.offsetWidth || 392;
      const cardH = inspector.offsetHeight || 430;
      const availW = Math.max(cardW, pmWidth - safeRight);
      const availH = Math.max(cardH, pmHeight - safeBottom);
      const left = Math.max(12, Math.min(window.innerWidth - cardW - 12, pmLeft + (availW - cardW) * 0.5));
      const top = Math.max(64, Math.min(window.innerHeight - cardH - 12, pmTop + (availH - cardH) * 0.5));
      inspector.style.left = `${Math.round(left)}px`;
      inspector.style.top = `${Math.round(top)}px`;
      inspector.style.right = "auto";
    }

    function beginInspectorDrag(cx, cy) {
      if (!interactive || !inspector || inspector.classList.contains("hidden")) return false;
      const el = document.elementFromPoint(cx, cy);
      if (!el || !inspector.contains(el)) return false;
      if (el.closest("button, input, select, textarea, a")) return false;
      const rect = inspector.getBoundingClientRect();
      inspectorDragging = true;
      inspectorDragOffX = cx - rect.left;
      inspectorDragOffY = cy - rect.top;
      inspector.classList.add("dragging");
      return true;
    }

    function moveInspectorDrag(cx, cy) {
      if (!inspectorDragging || !inspector) return;
      const rect = inspector.getBoundingClientRect();
      const left = Math.max(8, Math.min(window.innerWidth - rect.width - 8, cx - inspectorDragOffX));
      const top = Math.max(8, Math.min(window.innerHeight - rect.height - 8, cy - inspectorDragOffY));
      inspector.style.left = `${Math.round(left)}px`;
      inspector.style.top = `${Math.round(top)}px`;
      inspector.style.right = "auto";
    }

    function endInspectorDrag() {
      if (!inspectorDragging) return false;
      inspectorDragging = false;
      if (inspector) inspector.classList.remove("dragging");
      return true;
    }

    function syncBgUpdateState(patch) {
      if (!patch || typeof patch !== "object") return;
      bgUpdateState = Object.assign({}, bgUpdateState, patch);
      if (typeof bgUpdateState.progress === "number") {
        bgUpdateState.progress = Math.max(0, Math.min(100, Math.round(bgUpdateState.progress)));
      }
      updateInProgress = bgUpdateState.status === "downloading";
      renderUpdateBgPill();
      syncSettingsUpdateControls();
    }

    function renderUpdateBgPill() {
      if (!updateBgPill) return;
      const st = bgUpdateState.status;
      if (st !== "downloading" && st !== "ready" && st !== "error") {
        updateBgPill.classList.add("hidden");
        updateBgPill.classList.remove("is-downloading", "is-ready", "is-error");
        return;
      }
      updateBgPill.classList.remove("hidden", "is-downloading", "is-ready", "is-error");
      updateBgPill.classList.add(`is-${st}`);
      const ver = bgUpdateState.remote_version ? `v${bgUpdateState.remote_version}` : "新版本";
      const pct = Math.max(0, Math.min(100, Number(bgUpdateState.progress) || 0));
      if (st === "downloading") {
        if (ubpTitle) ubpTitle.textContent = `背景下載 ${ver} · ${pct}%`;
        if (ubpSub) ubpSub.textContent = interactive ? "可安心繼續遊玩（點此看詳情）" : "背景下載中・不影響遊玩";
        if (ubpFill) ubpFill.style.width = `${pct}%`;
      } else if (st === "ready") {
        if (ubpTitle) ubpTitle.textContent = `${ver} 更新下載完成！`;
        if (ubpSub) ubpSub.textContent = interactive ? "點此重新啟動遊戲套用" : "按 Alt+H 重啟套用更新";
        if (ubpFill) ubpFill.style.width = "100%";
      } else {
        if (ubpTitle) ubpTitle.textContent = "更新下載中斷";
        if (ubpSub) ubpSub.textContent = interactive ? "點此重新嘗試" : "按 Alt+H 查看詳情";
      }
    }

    function syncSettingsUpdateControls() {
      const line = document.getElementById("update-status-line");
      const applyBtn = document.getElementById("btn-apply-update");
      const st = bgUpdateState.status;
      const ver = bgUpdateState.remote_version ? `v${bgUpdateState.remote_version}` : "新版本";
      if (line && (st === "downloading" || st === "ready" || st === "error")) {
        line.textContent = bgUpdateState.message || updateStatusText;
      }
      if (!applyBtn) return;
      if (st === "ready") {
        applyBtn.classList.remove("hidden");
        applyBtn.disabled = false;
        applyBtn.textContent = `重啟套用 ${ver}`;
      } else if (st === "downloading") {
        applyBtn.classList.remove("hidden");
        applyBtn.disabled = false;
        applyBtn.textContent = `下載進度 ${Math.round(bgUpdateState.progress || 0)}%`;
      } else if (st === "available" || st === "error") {
        applyBtn.classList.remove("hidden");
        applyBtn.disabled = false;
        applyBtn.textContent = st === "error" ? `重試下載 ${ver}` : `背景下載 ${ver}`;
      }
    }

    function openUpdateModal(info, mode) {
      if (!updateModal) return;
      const data = info || bgUpdateState;
      const resolvedMode = mode || (
        bgUpdateState.status === "ready" ? "ready"
          : bgUpdateState.status === "downloading" ? "downloading"
            : bgUpdateState.status === "error" ? "error"
              : "available"
      );
      if (resolvedMode === "available" && (!data || (!data.available && bgUpdateState.status === "idle"))) return;
      if (resolvedMode === "available" && updatePromptDismissed && !updateInProgress) return;

      const localVer = data.local_version || bgUpdateState.local_version || appInfoCache.version || "5.2.0";
      const remoteVer = data.remote_version || bgUpdateState.remote_version || "";
      if (updateLocalVer) updateLocalVer.textContent = `v${localVer}`;
      if (updateRemoteVer) updateRemoteVer.textContent = `v${remoteVer}`;
      if (updateChangelog) {
        const raw = String(data.changelog || bgUpdateState.changelog || "包含最新功能與穩定性優化。").trim();
        updateChangelog.textContent = raw;
      }

      const isReady = resolvedMode === "ready";
      const isDownloading = resolvedMode === "downloading";
      const isError = resolvedMode === "error";
      updateModal.classList.toggle("is-ready", isReady);

      if (updateHeaderTitle) {
        updateHeaderTitle.textContent = isReady
          ? `v${remoteVer} 更新已下載完成！`
          : isDownloading
            ? `正在背景下載 v${remoteVer}`
            : isError
              ? "更新下載遇到小問題"
              : "發現微光深海新版本！";
      }
      if (updateSafeBadge) {
        updateSafeBadge.textContent = isReady
          ? "重啟前會自動替您安全備份魚群、海貝與造景存檔"
          : "自動備份並 100% 保留你的魚群、海貝與造景存檔";
      }
      if (updateReadyBanner) {
        updateReadyBanner.classList.toggle("hidden", !isReady);
        if (isReady) {
          updateReadyBanner.textContent = `新版本 v${remoteVer} 已全部下載並通過安全校驗！請重新啟動遊戲以套用更新，重啟前會自動替您安全存檔。`;
        }
      }

      if (isReady) {
        if (updateProgressWrap) updateProgressWrap.classList.remove("hidden");
        if (updateBarFill) updateBarFill.style.width = "100%";
        if (updateProgressText) updateProgressText.textContent = "下載與 SHA-256 校驗 100% 完成，等待重新啟動";
        if (btnUpdateNow) {
          btnUpdateNow.disabled = false;
          btnUpdateNow.textContent = "立即重新啟動遊戲";
        }
        if (btnUpdateSkip) {
          btnUpdateSkip.disabled = false;
          btnUpdateSkip.textContent = "稍後再重啟";
        }
      } else if (isDownloading) {
        const pct = Math.max(0, Math.min(100, Number(bgUpdateState.progress) || 0));
        if (updateProgressWrap) updateProgressWrap.classList.remove("hidden");
        if (updateBarFill) updateBarFill.style.width = `${pct}%`;
        if (updateProgressText) updateProgressText.textContent = bgUpdateState.message || `正在背景下載... ${pct}%`;
        if (btnUpdateNow) {
          btnUpdateNow.disabled = true;
          btnUpdateNow.textContent = `背景下載中 ${pct}%`;
        }
        if (btnUpdateSkip) {
          btnUpdateSkip.disabled = false;
          btnUpdateSkip.textContent = "收合回背景繼續玩";
        }
      } else if (isError) {
        if (updateProgressWrap) updateProgressWrap.classList.remove("hidden");
        if (updateBarFill) updateBarFill.style.width = "0%";
        if (updateProgressText) updateProgressText.textContent = data.message || bgUpdateState.message || "下載或校驗失敗，可重試或跳過";
        if (btnUpdateNow) {
          btnUpdateNow.disabled = false;
          btnUpdateNow.textContent = "重新背景下載";
        }
        if (btnUpdateSkip) {
          btnUpdateSkip.disabled = false;
          btnUpdateSkip.textContent = "跳過更新";
        }
      } else {
        if (updateProgressWrap) updateProgressWrap.classList.add("hidden");
        if (updateBarFill) updateBarFill.style.width = "0%";
        if (updateProgressText) updateProgressText.textContent = "準備下載...";
        if (btnUpdateNow) {
          btnUpdateNow.disabled = false;
          btnUpdateNow.textContent = "背景下載更新";
        }
        if (btnUpdateSkip) {
          btnUpdateSkip.disabled = false;
          btnUpdateSkip.textContent = "跳過更新";
        }
      }
      if (lastEnv) applyScreenLayout(lastEnv);
      updateModal.classList.remove("hidden");
    }

    function setUpdateProgress(pct, text) {
      const clamped = Math.max(0, Math.min(100, Number(pct) || 0));
      const msg = text ? String(text) : bgUpdateState.message;
      if (bgUpdateState.status === "idle" || bgUpdateState.status === "available" || bgUpdateState.status === "error") {
        bgUpdateState.status = "downloading";
      }
      bgUpdateState.progress = Math.round(clamped);
      if (msg) bgUpdateState.message = msg;
      updateInProgress = bgUpdateState.status === "downloading";

      if (updateProgressWrap && updateModal && !updateModal.classList.contains("hidden")) {
        updateProgressWrap.classList.remove("hidden");
      }
      if (updateBarFill) updateBarFill.style.width = `${clamped}%`;
      if (updateProgressText && msg) updateProgressText.textContent = msg;
      if (bgUpdateState.status === "downloading" && btnUpdateNow && updateModal && !updateModal.classList.contains("hidden")) {
        btnUpdateNow.disabled = true;
        btnUpdateNow.textContent = `背景下載中 ${Math.round(clamped)}%`;
      }
      renderUpdateBgPill();
      syncSettingsUpdateControls();
    }

    function closeUpdateModal(notifyBackend) {
      if (!updateModal) return;
      updateModal.classList.add("hidden");
      const keepActive = bgUpdateState.status === "downloading" || bgUpdateState.status === "ready";
      if (!keepActive) updatePromptDismissed = true;
      if (notifyBackend && !keepActive && hasPyWebView() && root.pywebview.api.dismiss_update_prompt) {
        root.pywebview.api.dismiss_update_prompt().catch(() => {});
      }
    }

    async function handleTabTankSwitch(step) {
      if (!interactive || tabSwitchBusy || !hasPyWebView() || !root.pywebview.api.cycle_tank) return;
      const activeEl = document.activeElement;
      const tag = activeEl && activeEl.tagName ? String(activeEl.tagName).toUpperCase() : "";
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
      tabSwitchBusy = true;
      try {
        const res = await root.pywebview.api.cycle_tank(step || 1);
        if (res && res.snapshot) applySnapshot(res.snapshot);
        if (res && res.ok && root.LuminaAudio) root.LuminaAudio.playClick();
        if (res && res.msg) showToast(res.msg);
      } catch (_err) {
      } finally {
        tabSwitchBusy = false;
      }
    }

    function handleEscapeAction() {
      if (!interactive) return;
      if (updateModal && !updateModal.classList.contains("hidden")) {
        closeUpdateModal(bgUpdateState.status !== "downloading" && bgUpdateState.status !== "ready");
        return;
      }
      if (v51WelcomeModal && !v51WelcomeModal.classList.contains("hidden")) {
        v51WelcomeModal.classList.add("hidden");
        return;
      }
      if (offlineModal && !offlineModal.classList.contains("hidden")) {
        offlineModal.classList.add("hidden");
        if (hasPyWebView()) {
          root.pywebview.api.dismiss_offline_summary().then((res) => {
            if (res && res.snapshot) applySnapshot(res.snapshot);
          }).catch(() => {});
        }
        return;
      }
      if (starChartFullscreen) {
        setStarChartFullscreen(false);
        renderTalents();
        return;
      }
      if (selectedFishUid || (inspector && !inspector.classList.contains("hidden"))) {
        closeInspector();
      } else if (activeTab) {
        setStarChartFullscreen(false);
        hidePetUpgradeTooltip(); hideItemSourceTooltip();
        activeTab = null;
        stopFusionTicker();
        drawerPanel.classList.add("hidden");
        navBtns.forEach((b) => b.classList.remove("active"));
      } else if (decorMode) {
        setDecorMode(false);
      }
    }

    function resetBatchSellConfirm() {
      batchSellConfirm = false;
      if (batchSellConfirmTimer) {
        clearTimeout(batchSellConfirmTimer);
        batchSellConfirmTimer = null;
      }
    }

    function closeInspector() {
      endInspectorDrag();
      selectedFishUid = null;
      resetSellConfirm();
      resetReleaseConfirm();
      pixiApp.setSelectedFish(null);
      inspector.classList.add("hidden");
      inspNickForm.classList.add("hidden");
      if (inspectorTicker) {
        clearInterval(inspectorTicker);
        inspectorTicker = null;
      }
    }

    function openInspector(uid) {
      const wasHidden = inspector.classList.contains("hidden");
      selectedFishUid = uid;
      resetSellConfirm();
      resetReleaseConfirm();
      pixiApp.setSelectedFish(uid);
      inspNickForm.classList.add("hidden");
      inspector.classList.remove("hidden");
      renderInspector();
      if (wasHidden) {
        requestAnimationFrame(() => centerInspector());
      }
      if (!inspectorTicker) {
        inspectorTicker = setInterval(() => {
          if (interactive && selectedFishUid && !inspector.classList.contains("hidden")) {
            renderInspectorTimersOnly();
          }
        }, 1000);
      }
    }

    function findFishRecord(uid) {
      if (!snapshot || !snapshot.state || !uid) return null;
      return (snapshot.state.fish || []).find((f) => f.uid === uid) || null;
    }

    function findFishSpec(speciesId) {
      if (!cachedCatalogs) return null;
      return (cachedCatalogs.fish || []).find((s) => s.id === speciesId) || null;
    }

    function getItemLabel(itemId) {
      return itemNameMap.get(itemId) || itemId;
    }

    function renderInspectorTimersOnly() {
      const fish = findFishRecord(selectedFishUid);
      const spec = fish ? findFishSpec(fish.species_id) : null;
      if (!fish || !spec) return;
      const nowSrv = getServerNow();
      const cdRemain = Math.max(0, Number(fish.feeding_cd_until || 0) - nowSrv);
      if (cdRemain > 0.2) {
        inspFeedStatus.textContent = `飽足中：CD 剩餘 ${Math.ceil(cdRemain)} 秒`;
        inspFeedStatus.className = "insp-v full";
      } else if (fish.hungry) {
        inspFeedStatus.textContent = "飢餓可餵食";
        inspFeedStatus.className = "insp-v gold";
      } else {
        inspFeedStatus.textContent = "可餵食";
        inspFeedStatus.className = "insp-v ok";
      }

      if (Number(fish.stage || 0) < 1) {
        inspDropTimer.textContent = "幼魚成長中";
      } else {
        const elapsedSinceSnap = Math.max(0, Date.now() / 1000 - snapshotClientTs);
        const dropRemain = fish.hungry
          ? Number(fish.cooldown_remain || 0)
          : Math.max(0, Number(fish.cooldown_remain || 0) - elapsedSinceSnap);
        inspDropTimer.textContent = formatHMS(dropRemain);
      }
    }

    function renderInspector() {
      const fish = findFishRecord(selectedFishUid);
      const spec = fish ? findFishSpec(fish.species_id) : null;
      if (!fish || !spec) {
        closeInspector();
        return;
      }
      const displayName = (fish.nickname && fish.nickname.trim()) ? fish.nickname.trim() : spec.name;
      inspImg.src = pixiApp.getPreviewUrl(spec.id, "fish", spec, fish.variant || "normal");
      inspName.textContent = displayName;
      inspSpecies.textContent = spec.name;
      inspTier.textContent = typeof spec.tier === "number" ? `T${spec.tier}` : (spec.tier || "T1");
      const stage = Number(fish.stage || 0);
      inspStage.textContent = stage >= 3 ? "星輝昇華魚" : (stage >= 2 ? "皇冠魚" : (stage === 1 ? "成魚" : "幼魚"));
      inspStage.className = stage >= 3 ? "insp-tag stage astral" : "insp-tag stage";

      const qRevealed = Boolean(fish.quality_revealed);
      const qKey = qRevealed && QUALITY_META[fish.quality] ? fish.quality : null;
      const qMeta = qKey ? QUALITY_META[qKey] : null;
      inspVariant.innerHTML = renderQualityBadgeHtml(qKey, qRevealed, { lit: Boolean(qKey), crowned: stage >= 2 && Boolean(qKey) });
      inspVariant.className = "insp-tag variant-bubble-wrap";

      const st = (snapshot && snapshot.state) || {};
      const fishStars = Math.max(0, Math.min(5, Number(fish.star_level || 0)));
      const stars = Number((st.species_stars && st.species_stars[spec.id]) || 0);
      if (fishStars > 0 || stars > 0) {
        inspStars.textContent = `${fishStars > 0 ? `強化 ${fishStars}★` : ""}${fishStars > 0 && stars > 0 ? " · " : ""}${stars > 0 ? `圖鑑星 ×${stars}` : ""}`;
        inspStars.classList.remove("hidden");
      } else {
        inspStars.classList.add("hidden");
      }

      const dropSpec = spec.drop || {};
      const qMultMap = { normal: 1.0, jade: 1.25, azure: 1.6, astral: 2.2, prism: 3.2 };
      const qCrownMap = { normal: 2.0, jade: 2.5, azure: 3.2, astral: 4.0, prism: 5.0 };
      const stageQMult = qKey
        ? (stage >= 3 ? qCrownMap[qKey] * 1.4 : (stage >= 2 ? qCrownMap[qKey] : qMultMap[qKey]))
        : (stage >= 3 ? 3.5 : (stage >= 2 ? 2.5 : 1.0));
      const valMult = Number(st.value_mult || 1.0);
      const estVal = Math.round(Number(dropSpec.base_value_shells || 0) * stageQMult * (1 + fishStars * 0.12) * valMult * (1 + stars * 0.05));
      const qLabel = qMeta ? qMeta.label : "未鑑定 ?";
      inspDropInfo.textContent = `品質：${qLabel}｜產出：${dropSpec.item_name || "珍珠"}｜預估價值 ${estVal} 海貝`;

      inspAdopted.textContent = formatAdoptedDate(fish.adopted_at);

      if (stage === 0) {
        const need = Math.max(1, Number(spec.growth_food_needed || 4));
        const cur = Number(fish.growth_exp || fish.food_eaten || 0);
        inspGrowthLabel.textContent = "成長進度（幼魚 → 成魚）";
        inspGrowthVal.textContent = `${Math.min(cur, need)} / ${need}`;
        inspGrowthFill.style.width = `${Math.min(100, (cur / need) * 100).toFixed(1)}%`;
      } else if (stage === 1) {
        const need = Math.max(1, Number(spec.crown_drops_needed || 12));
        const cur = Number(fish.drops_produced || 0);
        inspGrowthLabel.textContent = "皇冠進度（成魚 → 皇冠魚）";
        inspGrowthVal.textContent = `${Math.min(cur, need)} / ${need} 次產出`;
        inspGrowthFill.style.width = `${Math.min(100, (cur / need) * 100).toFixed(1)}%`;
      } else if (stage === 2) {
        inspGrowthLabel.textContent = "皇冠成熟期（可昇華 / 進化 / 放歸）";
        inspGrowthVal.textContent = "CROWN";
        inspGrowthFill.style.width = "100%";
      } else {
        inspGrowthLabel.textContent = "星輝昇華終局（3.5x 產值）";
        inspGrowthVal.textContent = "ASTRAL";
        inspGrowthFill.style.width = "100%";
      }

      inspTotalFeeds.textContent = `${Number(fish.total_feeds || fish.food_eaten || 0)} 次`;
      inspTotalDrops.textContent = `${Number(fish.total_drops || fish.drops_produced || 0)} 次`;
      inspTotalShells.textContent = `${Number(fish.total_value_shells || 0)} 海貝`;
      inspTotalPearls.textContent = `${Number(fish.total_value_pearls || 0)} 珍珠`;

      const springs = Number(st.time_springs || 0);
      if (springs > 0) {
        inspSpringBtn.classList.remove("hidden");
        inspSpringBtn.textContent = stage === 0 ? `發條成長 (+3) [x${springs}]` : `發條加速 (-2h) [x${springs}]`;
      } else {
        inspSpringBtn.classList.add("hidden");
      }

      if (stage === 2) {
        inspAscendBtn.classList.remove("hidden");
        inspAscendBtn.textContent = "留缸昇華(15珍珠)";
      } else {
        inspAscendBtn.classList.add("hidden");
      }

      const evoOpts = (st.fish_evolution_map && st.fish_evolution_map[fish.uid]) || [];
      if (stage >= 2 && evoOpts.length > 0) {
        inspEvolveBtn.classList.remove("hidden");
      } else {
        inspEvolveBtn.classList.add("hidden");
        inspEvolveList.classList.add("hidden");
      }

      if (inspSellBtn) {
        inspSellBtn.textContent = sellConfirmUid === fish.uid ? "確定販售？" : getSellButtonLabel(fish.uid);
      }

      if (stage >= 2) {
        inspReleaseBtn.classList.remove("hidden");
        inspReleaseBtn.textContent = releaseConfirmUid === fish.uid ? "確定放歸？" : "放歸大海";
      } else {
        inspReleaseBtn.classList.add("hidden");
      }

      // Cross-tank transfer selector when >= 2 tanks unlocked
      const unlocked = st.unlocked_tanks || ["tank01_reef"];
      const otherTanks = unlocked.filter((tid) => tid !== st.active_tank);
      if (otherTanks.length > 0) {
        inspTransferRow.classList.remove("hidden");
        inspTransferSelect.innerHTML = otherTanks
          .map((tid) => {
            const tObj = (cachedCatalogs.tanks || []).find((t) => t.id === tid);
            return `<option value="${escapeHtml(tid)}">${escapeHtml(tObj ? tObj.name : tid)}</option>`;
          })
          .join("");
      } else {
        inspTransferRow.classList.add("hidden");
      }

      renderInspectorTimersOnly();
    }

    function setInteractionMode(nextInteractive, shouldToast) {
      interactive = Boolean(nextInteractive);
      document.body.classList.toggle("mode-interactive", interactive);
      document.body.classList.toggle("mode-passthrough", !interactive);
      if (!interactive) {
        endInspectorDrag();
        selectedRosterUids.clear();
        resetBatchSellConfirm();
        hidePetUpgradeTooltip(); hideItemSourceTooltip();
        clearNavHover();
        if (decorMode) setDecorMode(false);
        activeTab = null;
        stopFusionTicker();
        drawerPanel.classList.add("hidden");
        navBtns.forEach((b) => b.classList.remove("active"));
        setRevealed(false);
        setStarChartFullscreen(false);
        toastMsg.classList.remove("show");
        if (v51WelcomeModal) v51WelcomeModal.classList.add("hidden");
        closeInspector();
      } else {
        setRevealed(true);
        if (hasPyWebView()) {
          root.pywebview.api.get_snapshot().then((snap) => applySnapshot(snap)).catch(() => {});
        }
        if (pendingReadyModal && bgUpdateState.status === "ready") {
          pendingReadyModal = false;
          openUpdateModal(bgUpdateState, "ready");
        }
      }
      renderUpdateBgPill();
      if (shouldToast) showModeToast(interactive);
    }

    function rebuildItemNameMap() {
      itemNameMap = new Map();
      itemSourceMap = new Map();
      itemNameMap.set("star_pearl", "星輝珍珠");
      for (const f of cachedCatalogs.fish || []) {
        if (f && f.drop && f.drop.item_id) {
          const iid = f.drop.item_id;
          itemNameMap.set(iid, f.drop.item_name || iid);
          if (!itemSourceMap.has(iid)) itemSourceMap.set(iid, []);
          itemSourceMap.get(iid).push(f);
        }
      }
      for (const list of itemSourceMap.values()) {
        list.sort((a, b) => Number(a.unlock_level || 1) - Number(b.unlock_level || 1));
      }
    }

    function mergeCatalogs(incoming) {
      if (!incoming || typeof incoming !== "object") return;
      for (const key of ["fish", "pets", "decor", "tanks", "recipes", "talents", "tank"]) {
        if (incoming[key] !== undefined) {
          cachedCatalogs[key] = incoming[key];
        }
      }
      rebuildItemNameMap();
    }

    function applySnapshot(snap) {
      if (!snap || !snap.state) return;
      if (snap.catalogs) mergeCatalogs(snap.catalogs);
      snapshot = { state: snap.state, catalogs: cachedCatalogs };
      snapshotClientTs = Date.now() / 1000;
      const st = snap.state;
      if (typeof st.server_time === "number") {
        serverOffsetSec = st.server_time - snapshotClientTs;
      }

      hudLevel.textContent = st.transcendence_level > 0 ? `Lv.${st.level} +${st.transcendence_level}` : `Lv.${st.level}`;
      hudTitle.textContent = st.level_title || "淺海飼主";
      const nextExp = Math.max(1, st.next_level_exp || 420);
      hudExpText.textContent = `${st.exp}/${nextExp}`;
      hudExpFill.style.width = `${Math.min(100, (st.exp / nextExp) * 100).toFixed(1)}%`;
      hudShells.textContent = String(st.shells || 0);
      hudPearls.textContent = String(st.star_pearls || 0);
      hudQuality.textContent = `${Math.round(st.water_quality || 100)}%`;
      if (hudEssence) hudEssence.textContent = String(st.abyssal_essence || 0);
      if (collectAllBadge) {
        const pCount = (st.pending_drops || []).length;
        collectAllBadge.textContent = String(pCount);
        collectAllBadge.classList.toggle("hidden", pCount <= 0);
      }
      if (hudCombo) {
        const fever = Number(st.fever_remaining || 0) > 0;
        const combo = Number(st.combo || 0);
        if (fever) {
          hudCombo.textContent = `FEVER ${Math.ceil(st.fever_remaining)}s`;
          hudCombo.className = "hud-combo fever";
        } else if (combo >= 5) {
          hudCombo.textContent = `${combo}x · ×${st.combo_mult || 1}`;
          hudCombo.className = "hud-combo";
        } else {
          hudCombo.className = "hud-combo hidden";
        }
      }

      if (root.LuminaAudio) {
        root.LuminaAudio.setEnabled(Boolean(st.settings && st.settings.sound_enabled));
      }
      if (desktopClock) {
        desktopClock.classList.toggle("hidden", !(st.settings && st.settings.desktop_clock));
      }
      if (st.settings && typeof st.settings.combo_hud_enabled === "boolean") {
        comboHudEnabled = st.settings.combo_hud_enabled;
      }
      updateDesktopCombo(Number(st.combo || 0), Number(st.fever_remaining || 0), false);

      pixiApp.syncCatalogs(snap.catalogs);
      pixiApp.syncState(st);

      if (st.offline_summary && interactive) {
        const os = st.offline_summary;
        const hrs = Math.floor((os.elapsed_sec || 0) / 3600);
        const mins = Math.floor(((os.elapsed_sec || 0) % 3600) / 60);
        offlineBody.innerHTML =
          `離線時長：${hrs} 小時 ${mins} 分鐘（效率 ${os.efficiency_pct || 70}%）<br>` +
          `魚群產出：${os.drops_produced || 0} 件寶物<br>` +
          `預估總價值：約 ${os.estimated_shells || 0} 海貝幣`;
        offlineModal.classList.remove("hidden");
      }
      if (v51WelcomeModal && interactive && st.v51_migration_notice_seen === false && !st.v51_welcome_gift_claimed) {
        const ms = st.v51_migration_summary || {};
        if (v51WelcomeBody) {
          v51WelcomeBody.innerHTML =
            `舊存檔已無損升級至 <strong>v5.1 微光海潮星盤（schema v17）</strong>！<br>` +
            `• 已為您永久備份升級前完整快照至 AppData/backups<br>` +
            `• 退還舊天賦深海晶粹：<strong>${Number(ms.refunded_essence || 0).toLocaleString()}</strong><br>` +
            `• 發放新版星盤點數：<strong>${Number(ms.granted_talent_points || st.talent_points || 0)}</strong> 點（微光海心免費解鎖）<br>` +
            `• 升級既有魚隻：<strong>${Number(ms.migrated_fish_count || 0)}</strong> 條 / 圖鑑對齊：<strong>${Number(ms.migrated_codex_count || 0)}</strong> 種`;
        }
        v51WelcomeModal.classList.remove("hidden");
      }

      if (activeTab && !drawerPanel.classList.contains("hidden") && activeTab !== "settings") {
        renderDrawer();
      }
      if (selectedFishUid && !inspector.classList.contains("hidden")) {
        renderInspector();
      }
      if (decorMode) {
        updateDecorActionBar();
      }
    }

    function setToolbarContent(pills, activeValue, onSelect, extraConfig) {
      drawerToolbar.innerHTML = "";
      drawerToolbar.classList.remove("hidden");
      for (const p of pills) {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = `filter-pill${p.value === activeValue ? " active" : ""}`;
        btn.textContent = p.label;
        btn.addEventListener("click", (ev) => {
          ev.stopPropagation();
          onSelect(p.value);
        });
        drawerToolbar.appendChild(btn);
      }
      if (extraConfig && extraConfig.toggleLabel) {
        const tbtn = document.createElement("button");
        tbtn.type = "button";
        tbtn.className = `filter-pill${extraConfig.toggleActive ? " active" : ""}`;
        tbtn.textContent = extraConfig.toggleLabel;
        tbtn.addEventListener("click", (ev) => {
          ev.stopPropagation();
          extraConfig.onToggle();
        });
        drawerToolbar.appendChild(tbtn);
      }
      if (extraConfig && typeof extraConfig.onSearch === "function") {
        const input = document.createElement("input");
        input.type = "search";
        input.className = "search-input";
        input.placeholder = extraConfig.searchPlaceholder || "搜尋名稱...";
        input.value = extraConfig.searchValue || "";
        input.addEventListener("click", (ev) => ev.stopPropagation());
        input.addEventListener("input", () => {
          if (searchDebounceTimer) clearTimeout(searchDebounceTimer);
          const v = input.value.trim();
          searchDebounceTimer = setTimeout(() => extraConfig.onSearch(v), 120);
        });
        drawerToolbar.appendChild(input);
      }
    }

    function renderShop() {
      const prevScrollTop = drawerPanel ? drawerPanel.scrollTop : 0;
      const st = snapshot.state;
      const allFish = cachedCatalogs.fish || [];
      const discount = Number(st.fish_discount_pct || 0);

      const filterPills = [
        { value: "all", label: "全部" },
        { value: "T1", label: "T1" },
        { value: "T2", label: "T2" },
        { value: "T3", label: "T3" },
        { value: "T4", label: "T4" },
        { value: "T5", label: "T5" },
        { value: "T6", label: "T6" },
        { value: "marine_fauna", label: "海洋珍靈" },
        { value: "tropical_ext", label: "熱帶" }
      ];
      setToolbarContent(
        filterPills,
        shopFilter,
        (val) => {
          shopFilter = val;
          shopVisibleCount = 36;
          renderShop();
        },
        {
          toggleLabel: "僅已解鎖",
          toggleActive: shopUnlockedOnly,
          onToggle: () => {
            shopUnlockedOnly = !shopUnlockedOnly;
            shopVisibleCount = 36;
            renderShop();
          },
          searchValue: shopSearch,
          searchPlaceholder: "搜尋魚種...",
          onSearch: (txt) => {
            shopSearch = txt;
            shopVisibleCount = 36;
            renderShopCards(allFish, st, discount);
          }
        }
      );
      renderShopCards(allFish, st, discount);

      // Compact Feed Quality Workshop strip
      const foodLv = Number(st.food_level || 1);
      const foodCost = st.food_upgrade_cost || { shells: 250, star_pearls: 0 };
      const tierNames = ["珊瑚原味", "海藻嫩萃", "琥珀營養", "珍珠凝露", "秘境星光", "潮汐精華", "晨曦蜜珠", "極光秘方", "星雲仙糧", "黃金極品"];
      const tierLabel = tierNames[Math.max(0, Math.min(tierNames.length - 1, foodLv - 1))];
      drawerCustom.innerHTML = "";
      drawerCustom.classList.remove("hidden");
      const strip = document.createElement("div");
      strip.className = "preset-strip";
      const costTxt = `${foodCost.shells || 0} 海貝${foodCost.star_pearls ? ` + ${foodCost.star_pearls} 珍珠` : ""}`;
      strip.innerHTML =
        `<div style="font-size:11.5px;"><strong>飼料工坊</strong> · ${escapeHtml(tierLabel)} <span class="card-badge">Lv.${foodLv}/10</span> · 縮時 +${(foodLv - 1) * 8}% · 冷卻 -${((foodLv - 1) * 0.5).toFixed(1)}s</div>` +
        `<div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">` +
          `<select id="shop-sort-select" class="shop-sort-select" aria-label="商店排序">` +
            `<option value="default"${shopSort === "default" ? " selected" : ""}>預設排序</option>` +
            `<option value="price_asc"${shopSort === "price_asc" ? " selected" : ""}>價格由低到高</option>` +
            `<option value="price_desc"${shopSort === "price_desc" ? " selected" : ""}>價格由高到低</option>` +
            `<option value="value_desc"${shopSort === "value_desc" ? " selected" : ""}>時薪效率最高</option>` +
          `</select>` +
          `<button id="btn-upgrade-food" type="button" class="card-btn" style="min-height:25px;padding:3px 12px;margin-top:0;" ${foodLv >= 10 ? "disabled" : ""}>${foodLv >= 10 ? "已滿級" : `升級 (${costTxt})`}</button>` +
        `</div>`;
      const sortSel = strip.querySelector("#shop-sort-select");
      if (sortSel) {
        sortSel.addEventListener("change", () => {
          shopSort = sortSel.value || "default";
          shopVisibleCount = 36;
          renderShopCards(allFish, st, discount);
        });
      }
      const upBtn = strip.querySelector("#btn-upgrade-food");
      if (upBtn && foodLv < 10) {
        upBtn.addEventListener("click", async (ev) => {
          ev.stopPropagation();
          if (!hasPyWebView()) return;
          const res = await root.pywebview.api.upgrade_food_quality();
          showToast((res && res.msg) || "");
          if (res && res.ok && root.LuminaAudio) root.LuminaAudio.playLevelUp();
          if (res && res.snapshot) applySnapshot(res.snapshot);
        });
      }
      drawerCustom.appendChild(strip);

      // v5.1 Blind-Raise Quality Probability Strip (replaces removed auto-sell toggles)
      const qProbs = st.quality_probs || { normal: 0.55, jade: 0.26, azure: 0.12, astral: 0.055, prism: 0.015 };
      const probStrip = document.createElement("div");
      probStrip.className = "shop-prob-strip";
      const probBadges = QUALITY_ORDER.map((q) => {
        const pct = ((Number(qProbs[q] || 0)) * 100).toFixed(1);
        return `${renderQualityBadgeHtml(q, true, { lit: true })}<span>${pct}%</span>`;
      }).join("");
      probStrip.innerHTML =
        `<strong>盲養幼魚鑑定機率</strong>${probBadges}` +
        `<span class="shop-fusion-hint">15 大主題分館魚種已移至「融合實驗室」合成</span>`;
      drawerCustom.appendChild(probStrip);

      if (drawerPanel && prevScrollTop > 0) {
        drawerPanel.scrollTop = prevScrollTop;
      }
    }

    function renderShopCards(allFish, st, discount) {
      drawerGrid.innerHTML = "";
      const kw = shopSearch.toLowerCase();
      const fusionOnlySet = new Set(st.fusion_only_pavilions || FUSION_PAVILION_LIST.map((x) => x[0]));
      const filtered = allFish.filter((f) => {
        if (f.fusion_only || f.acquisition === "fusion") return false;
        if (fusionOnlySet.has(f.pavilion || "")) return false;
        if (shopUnlockedOnly && st.level < (f.unlock_level || 1)) return false;
        if (shopFilter.startsWith("T")) {
          const wantTier = Number(shopFilter.slice(1));
          if (Number(f.tier || 1) !== wantTier) return false;
        } else if (shopFilter !== "all") {
          if ((f.pavilion || "base") !== shopFilter) return false;
        }
        if (kw && !String(f.name || "").toLowerCase().includes(kw) && !String(f.id || "").toLowerCase().includes(kw)) {
          return false;
        }
        return true;
      });

      const sorted = filtered.slice();
      if (shopSort === "price_asc" || shopSort === "price_desc") {
        const effPrice = (sp) => {
          const bs = (sp.cost && sp.cost.shells) || 0;
          const es = discount > 0 && bs > 0 ? Math.max(1, Math.round(bs * (1 - discount / 100))) : bs;
          const ps = (sp.cost && (sp.cost.star_pearls || sp.cost.pearls)) || 0;
          return es + ps * 5000;
        };
        sorted.sort((a, b) => shopSort === "price_asc" ? effPrice(a) - effPrice(b) : effPrice(b) - effPrice(a));
      } else if (shopSort === "value_desc") {
        const rateOf = (sp) => {
          const v = Number((sp.drop && sp.drop.base_value_shells) || 0);
          const cd = Math.max(60, Number((sp.drop && sp.drop.base_cooldown_sec) || 3600));
          return v / cd;
        };
        sorted.sort((a, b) => rateOf(b) - rateOf(a));
      }

      const visibleFish = sorted.slice(0, shopVisibleCount);
      const slotCounts = st.slot_counts || { fish: (st.fish || []).length, benthic: 0, pelagic_show: 0 };
      const benthicCap = Number(st.benthic_slots || 3);
      const pelagicCap = Number(st.pelagic_show_slots || 1);
      drawerTitle.textContent = "魚群商店（含購買前情報預覽）";
      drawerMeta.textContent = `魚位 ${slotCounts.fish}/${st.fish_cap} · 底棲 ${slotCounts.benthic}/${benthicCap} · 巡遊 ${slotCounts.pelagic_show}/${pelagicCap} · 符合 ${filtered.length} 種${discount > 0 ? ` · 狸貓折扣 -${discount}%` : ""}`;

      const countBySpecies = {};
      for (const ownedFish of st.fish || []) {
        countBySpecies[ownedFish.species_id] = (countBySpecies[ownedFish.species_id] || 0) + 1;
      }

      for (const f of visibleFish) {
        const locked = st.level < f.unlock_level;
        const ownedCount = countBySpecies[f.id] || 0;
        const baseShells = (f.cost && f.cost.shells) || 0;
        const effShells = discount > 0 && baseShells > 0 ? Math.max(1, Math.round(baseShells * (1 - discount / 100))) : baseShells;
        const costPearls = (f.cost && (f.cost.star_pearls || f.cost.pearls)) || 0;
        const costText = `${effShells} 海貝${costPearls > 0 ? ` + ${costPearls} 珍珠` : ""}`;
        const dropName = (f.drop && f.drop.item_name) || "珍珠";
        const dropVal = (f.drop && f.drop.base_value_shells) || 0;
        const cycleText = formatCycleShort(f.drop && f.drop.base_cooldown_sec);
        const needFeeds = Number(f.growth_food_needed || 4);
        const tierLabel = typeof f.tier === "number" ? `T${f.tier}` : (f.tier || "T1");
        const affordable = !locked && Number(st.shells || 0) >= effShells && Number(st.star_pearls || 0) >= costPearls;
        const previewUrl = pixiApp.getPreviewUrl(f.id, "fish", f);

        const tierNum = Math.max(1, Math.min(6, Number(String(tierLabel).replace(/[^\d]/g, "")) || 1));
        const card = document.createElement("div");
        card.className = `card card-tier-${tierNum}${locked ? " locked" : ""}`;
        const ecoTagHtml = renderEcologyTagHtml(f);
        card.innerHTML =
          `<div class="card-preview-box"><img class="card-preview" loading="lazy" decoding="async" src="${previewUrl}" alt="${escapeHtml(f.name)}" /></div>` +
          (locked ? `<span class="lock-overlay">${LOCK_SVG}Lv.${f.unlock_level}</span>` : "") +
          `<div class="card-title-row"><span class="card-title">${escapeHtml(f.name)}</span><span style="display:inline-flex;align-items:center;gap:4px;">${ecoTagHtml}${affordable ? '<span class="card-afford-tag">可購買</span>' : ""}<span class="card-badge">${escapeHtml(tierLabel)}</span></span></div>` +
          `<div class="card-spec-grid">` +
            `<div class="card-spec-cell"><span>產值 (${escapeHtml(dropName)})</span><strong>${dropVal} 海貝</strong></div>` +
            `<div class="card-spec-cell"><span>週期 / 成長</span><strong>${cycleText} · 成長${needFeeds}次</strong></div>` +
          `</div>` +
          `<div class="card-info-list">` +
            `<span>持有 <strong class="info-hl">${ownedCount} 隻</strong> · Lv.${f.unlock_level}${discount > 0 ? ` · <span class="card-discount">-${discount}%</span>` : ""}</span>` +
          `</div>` +
          `<button class="card-btn" type="button" ${locked ? "disabled" : ""}>${locked ? `Lv.${f.unlock_level} 解鎖` : costText}</button>`;
        if (!locked) {
          card.querySelector(".card-btn").addEventListener("click", async () => {
            if (!hasPyWebView()) return;
            const res = await root.pywebview.api.buy_fish(f.id);
            showToast(res.msg || "");
            if (res && res.ok && root.LuminaAudio) {
              if (res.auto_sold) {
                root.LuminaAudio.playPearlCollect(false);
              } else if (res.fish && (res.fish.variant === "shiny" || res.fish.variant === "crystal")) {
                root.LuminaAudio.playLevelUp();
              }
            }
            if (res.snapshot) applySnapshot(res.snapshot);
          });
        }
        drawerGrid.appendChild(card);
      }

      if (filtered.length > visibleFish.length) {
        const moreBtn = document.createElement("button");
        moreBtn.type = "button";
        moreBtn.className = "card-btn";
        moreBtn.style.gridColumn = "1 / -1";
        moreBtn.style.height = "34px";
        moreBtn.textContent = `顯示更多魚種（目前 ${visibleFish.length} / ${filtered.length}）`;
        moreBtn.addEventListener("click", (ev) => {
          ev.stopPropagation();
          shopVisibleCount += 48;
          renderShopCards(allFish, st, discount);
        });
        drawerGrid.appendChild(moreBtn);
      }
    }

    function renderPets() {
      const st = snapshot.state;
      const syns = st.active_synergies || [];
      const pills = Object.keys(PET_ARCHETYPE_LABELS).map((k) => ({
        value: k,
        label: PET_ARCHETYPE_LABELS[k]
      }));
      setToolbarContent(pills, petFilter, (val) => {
        petFilter = val;
        renderPets();
      });

      drawerTitle.textContent = "特殊夥伴寵物（可升至 Lv.20）";
      drawerMeta.textContent = `進駐 ${(st.equipped_pets || []).length}/${st.pet_cap}${syns.length > 0 ? ` · 羈絆：${syns.join(" / ")}` : ""}`;
      drawerGrid.innerHTML = "";

      const petLevels = st.pet_levels || {};
      const upCosts = st.pet_upgrade_costs || {};
      const pets = (cachedCatalogs.pets || []).filter(
        (p) => petFilter === "all" || p.archetype === petFilter
      );

      for (const p of pets) {
        const owned = (st.owned_pets || []).includes(p.id);
        const equipped = (st.equipped_pets || []).includes(p.id);
        const locked = !owned && st.level < p.unlock_level;
        const lv = Number(petLevels[p.id] || 1);
        const up = upCosts[p.id];
        const tierBadge = lv >= 20
          ? '<span class="pet-tier-badge t20">神話</span>'
          : lv >= 15
            ? '<span class="pet-tier-badge t15">星輝</span>'
            : lv >= 10
              ? '<span class="pet-tier-badge t10">金環</span>'
              : lv >= 5
                ? '<span class="pet-tier-badge t5">星銀</span>'
                : "";
        const previewUrl = pixiApp.getPreviewUrl(p.id, "pet", p);
        const costLabel =
          `${(p.cost && p.cost.shells) || 0} 海貝` +
          (p.cost && p.cost.star_pearls ? ` + ${p.cost.star_pearls} 珍珠` : "");
        const card = document.createElement("div");
        card.className = `card${locked ? " locked" : ""}`;
        const upCostTxt = `${up ? up.shells : 0}海貝${up && up.star_pearls ? ` + ${up.star_pearls}珍珠` : ""}`;
        const upLabel = lv >= 20
          ? "MAX"
          : `<span class="btn-main-txt">升 Lv.${lv + 1}</span><span class="btn-sub-txt">${upCostTxt}</span>`;
        card.innerHTML =
          `<div class="card-preview-box"><img class="card-preview" loading="lazy" decoding="async" src="${previewUrl}" alt="${escapeHtml(p.name)}" /></div>` +
          (locked ? `<span class="lock-overlay">${LOCK_SVG}Lv.${p.unlock_level}</span>` : "") +
          `<div class="card-title-row"><span class="card-title">${escapeHtml(p.name)}</span>${owned ? `<span class="card-badge">Lv.${lv}${tierBadge}</span>` : `<span class="card-badge">${escapeHtml(PET_ARCHETYPE_LABELS[p.archetype] || "夥伴")}</span>`}</div>` +
          `<div class="card-sub">${escapeHtml(p.passive_desc)}</div>` +
          (owned
            ? `<div class="card-btn-row">` +
                `<button class="card-btn btn-eq${equipped ? " equipped" : ""}" type="button">${equipped ? "收回" : "進駐"}</button>` +
                `<button class="card-btn secondary btn-up" type="button" data-pet-id="${escapeHtml(p.id)}" ${lv >= 20 ? "disabled" : ""}>${upLabel}</button>` +
              `</div>`
            : `<button class="card-btn btn-buy" type="button" ${locked ? "disabled" : ""}>${locked ? `Lv.${p.unlock_level} 解鎖` : costLabel}</button>`);

        if (owned) {
          card.querySelector(".btn-eq").addEventListener("click", async () => {
            if (!hasPyWebView()) return;
            const res = await root.pywebview.api.toggle_equip_pet(p.id);
            showToast(res.msg || "");
            if (res.snapshot) applySnapshot(res.snapshot);
          });
          const upBtn = card.querySelector(".btn-up");
          if (upBtn) {
            upBtn.addEventListener("pointerenter", () => showPetUpgradeTooltip(p.id, upBtn));
            upBtn.addEventListener("pointerleave", () => hidePetUpgradeTooltip());
          }
          if (upBtn && lv < 20) {
            upBtn.addEventListener("click", async () => {
              if (!hasPyWebView()) return;
              const wasHovered = hoveredUpgradePetId === p.id;
              const res = await root.pywebview.api.upgrade_pet(p.id);
              showToast(res.msg || "");
              if (res.snapshot) applySnapshot(res.snapshot);
              if (wasHovered) {
                const nextBtn = drawerGrid.querySelector(`.btn-up[data-pet-id="${p.id}"]`);
                if (nextBtn) showPetUpgradeTooltip(p.id, nextBtn);
              }
            });
          }
        } else if (!locked) {
          card.querySelector(".btn-buy").addEventListener("click", async () => {
            if (!hasPyWebView()) return;
            const res = await root.pywebview.api.buy_pet(p.id);
            showToast(res.msg || "");
            if (res.snapshot) applySnapshot(res.snapshot);
          });
        }
        drawerGrid.appendChild(card);
      }
    }

    function renderOrders() {
      const st = snapshot.state;
      drawerTitle.textContent = "深海商人訂單與每週史詩委託";
      drawerMeta.textContent = `每日 ${(st.orders || []).length} 筆 · 每週 ${(st.weekly_orders || []).length} 筆`;
      drawerCustom.innerHTML = "";
      const inv = st.inventory || {};

      const dailyTitle = document.createElement("div");
      dailyTitle.className = "section-title-row";
      dailyTitle.innerHTML = "<span>每日商人訂單</span><span>每日刷新</span>";
      drawerCustom.appendChild(dailyTitle);

      const dGrid = document.createElement("div");
      dGrid.className = "custom-grid";
      for (const ord of st.orders || []) {
        const have = inv[ord.item_id] || 0;
        const missing = have < ord.required_qty;
        const card = document.createElement("div");
        card.className = "card";
        card.innerHTML =
          `<div class="card-title-row">` +
            `<div class="order-item-row" data-item-id="${escapeHtml(ord.item_id)}" data-have="${have}" data-need="${ord.required_qty}" data-missing="${missing ? "1" : "0"}">` +
              `<img class="order-item-img" loading="lazy" decoding="async" src="${getItemPreviewUrl(ord.item_id)}" alt="${escapeHtml(ord.item_name)}" />` +
              `<span class="card-title">${escapeHtml(ord.item_name)} ×${ord.required_qty}</span>` +
            `</div>` +
            `${ord.is_bonus ? '<span class="card-badge">加碼</span>' : ""}` +
          `</div>` +
          `<div class="card-sub">庫存 ${have}/${ord.required_qty}<br>獎勵：${ord.reward_shells} 海貝 / ${ord.reward_exp} EXP${ord.reward_pearls ? ` / ${ord.reward_pearls} 珍珠` : ""}</div>` +
          `<button class="card-btn${ord.claimed ? " equipped" : ""}" type="button" ${ord.claimed || missing ? "disabled" : ""}>` +
          `${ord.claimed ? "已交付" : !missing ? "立即交付" : "素材不足"}</button>`;
        const itemRow = card.querySelector(".order-item-row[data-item-id]");
        if (itemRow) {
          itemRow.addEventListener("pointerenter", () => showItemSourceTooltip(ord.item_id, itemRow, have, ord.required_qty));
          itemRow.addEventListener("pointerleave", () => hideItemSourceTooltip());
        }
        if (!ord.claimed && !missing) {
          card.querySelector(".card-btn").addEventListener("click", async () => {
            if (!hasPyWebView()) return;
            const res = await root.pywebview.api.claim_order(ord.order_id);
            showToast(res.msg || "");
            if (res.snapshot) applySnapshot(res.snapshot);
          });
        }
        dGrid.appendChild(card);
      }
      drawerCustom.appendChild(dGrid);

      const weeklyTitle = document.createElement("div");
      weeklyTitle.className = "section-title-row";
      weeklyTitle.innerHTML = "<span>每週史詩委託（深淵精華）</span><span>每週刷新</span>";
      drawerCustom.appendChild(weeklyTitle);

      const wGrid = document.createElement("div");
      wGrid.className = "custom-grid";
      for (const ord of st.weekly_orders || []) {
        const reqs = ord.required_items || [];
        const allReady = reqs.every((r) => (inv[r.item_id] || 0) >= r.qty);
        const ingHtml = reqs
          .map((r) => {
            const have = inv[r.item_id] || 0;
            const ok = have >= r.qty;
            return (
              `<span class="ing-pill${ok ? " ok" : " missing"}" data-item-id="${escapeHtml(r.item_id)}" data-have="${have}" data-need="${r.qty}" data-missing="${ok ? "0" : "1"}">` +
                `<img class="ing-pill-img" loading="lazy" decoding="async" src="${getItemPreviewUrl(r.item_id)}" alt="" />` +
                `<span class="ing-pill-name">${escapeHtml(r.item_name)}</span>` +
                `<span class="ing-pill-count">${have}/${r.qty}</span>` +
              `</span>`
            );
          })
          .join("");
        const card = document.createElement("div");
        card.className = "card";
        card.innerHTML =
          `<div class="card-title-row"><span class="card-title">${escapeHtml(ord.title)}</span><span class="card-badge">+${ord.reward_essence} 晶粹</span></div>` +
          `<div class="ing-list">${ingHtml}</div>` +
          `<div class="card-sub">獎勵：${ord.reward_shells} 海貝 / ${ord.reward_pearls} 珍珠 / ${ord.reward_exp} EXP</div>` +
          `<button class="card-btn${ord.claimed ? " equipped" : ""}" type="button" ${ord.claimed || !allReady ? "disabled" : ""}>` +
          `${ord.claimed ? "已交付" : allReady ? "交付每週委託" : "素材不足"}</button>`;
        card.querySelectorAll(".ing-pill[data-item-id]").forEach((pill) => {
          pill.addEventListener("pointerenter", () =>
            showItemSourceTooltip(
              pill.getAttribute("data-item-id"),
              pill,
              pill.getAttribute("data-have"),
              pill.getAttribute("data-need")
            )
          );
          pill.addEventListener("pointerleave", () => hideItemSourceTooltip());
        });
        if (!ord.claimed && allReady) {
          card.querySelector(".card-btn").addEventListener("click", async () => {
            if (!hasPyWebView()) return;
            const res = await root.pywebview.api.claim_weekly_order(ord.order_id);
            showToast(res.msg || "");
            if (res.snapshot) applySnapshot(res.snapshot);
          });
        }
        wGrid.appendChild(card);
      }
      drawerCustom.appendChild(wGrid);
    }

    function renderDecor() {
      const st = snapshot.state;
      const sets = st.active_sets || [];
      const pills = Object.keys(DECOR_LAYER_LABELS).map((k) => ({
        value: k,
        label: DECOR_LAYER_LABELS[k]
      }));
      setToolbarContent(pills, decorFilter, (val) => {
        decorFilter = val;
        renderDecor();
      });

      drawerTitle.textContent = "主題裝飾配置";
      const setNames = sets.map((sid) => SET_LABELS[sid] || sid).join("、");
      drawerMeta.textContent = `美感值 ${st.beauty_score || 0}${sets.length > 0 ? ` · 共鳴：${setNames} (+${sets.length * 12}%)` : ""}`;

      drawerCustom.innerHTML = "";
      drawerCustom.classList.remove("hidden");

      const modeStrip = document.createElement("div");
      modeStrip.className = "preset-strip";
      modeStrip.innerHTML =
        `<div style="font-size:11.5px;"><strong>自由造景模式</strong> · 中景／前景裝飾支援重複購買、拖曳、縮放與翻轉</div>` +
        `<button id="btn-drawer-decor-mode" type="button" class="card-btn${decorMode ? " equipped" : ""}" style="min-height:26px;padding:3px 14px;margin-top:0;">${decorMode ? "退出自由造景" : "進入自由造景模式"}</button>`;
      modeStrip.querySelector("#btn-drawer-decor-mode").addEventListener("click", (ev) => {
        ev.stopPropagation();
        setDecorMode(!decorMode);
      });
      drawerCustom.appendChild(modeStrip);

      // 3-Slot Aquascape Decor Presets strip
      const tankPresets = (st.decor_presets && st.decor_presets[st.active_tank]) || {};
      const pStrip = document.createElement("div");
      pStrip.className = "preset-strip";
      for (const slot of [1, 2, 3]) {
        const rawSlot = tankPresets[String(slot)];
        const slotCount = Array.isArray(rawSlot)
          ? rawSlot.length
          : (rawSlot && typeof rawSlot === "object"
              ? ((rawSlot.equipped_decor || []).length + (rawSlot.placed_decor || []).length)
              : 0);
        const grp = document.createElement("div");
        grp.className = "preset-slot-group";
        grp.innerHTML =
          `<span>配置 #${slot}${slotCount > 0 ? ` (${slotCount}件)` : ""}</span>` +
          `<button type="button" class="card-btn secondary btn-save-pre">儲存</button>` +
          `<button type="button" class="card-btn btn-apply-pre" ${slotCount > 0 ? "" : "disabled"}>套用</button>`;
        grp.querySelector(".btn-save-pre").addEventListener("click", async (ev) => {
          ev.stopPropagation();
          if (!hasPyWebView()) return;
          const res = await root.pywebview.api.save_decor_preset(slot);
          showToast((res && res.msg) || "");
          if (res && res.snapshot) applySnapshot(res.snapshot);
        });
        if (slotCount > 0) {
          grp.querySelector(".btn-apply-pre").addEventListener("click", async (ev) => {
            ev.stopPropagation();
            if (!hasPyWebView()) return;
            const res = await root.pywebview.api.apply_decor_preset(slot);
            showToast((res && res.msg) || "");
            if (res && res.snapshot) applySnapshot(res.snapshot);
          });
        }
        pStrip.appendChild(grp);
      }
      drawerCustom.appendChild(pStrip);
      drawerGrid.innerHTML = "";

      const decorInv = st.decor_inventory || {};
      const placedCounts = {};
      for (const inst of st.placed_decor || []) {
        if (inst && inst.decor_id) {
          placedCounts[inst.decor_id] = (placedCounts[inst.decor_id] || 0) + 1;
        }
      }

      const list = (cachedCatalogs.decor || []).filter(
        (d) => decorFilter === "all" || d.slot_layer === decorFilter
      );
      for (const d of list) {
        const isPlaceable = d.slot_layer === "midground" || d.slot_layer === "foreground";
        const ownedQty = Number(decorInv[d.id] || ((st.owned_decor || []).includes(d.id) ? 1 : 0));
        const owned = ownedQty > 0;
        const placedQty = Number(placedCounts[d.id] || 0);
        const equipped = isPlaceable ? placedQty > 0 : (st.equipped_decor || []).includes(d.id);
        const locked = !owned && st.level < d.unlock_level;
        const previewUrl = pixiApp.getPreviewUrl(d.id, "decor", d);
        const setLabel = d.set_id ? (SET_LABELS[d.set_id] || d.set_id) : "";
        const card = document.createElement("div");
        card.className = `card${locked ? " locked" : ""}`;
        const subExtra = isPlaceable ? ` · 已擺 ${placedQty}/${ownedQty}` : "";
        const actionsHtml = locked
          ? `<button class="card-btn" type="button" disabled>Lv.${d.unlock_level} 解鎖</button>`
          : isPlaceable
            ? (owned
                ? `<div class="card-btn-row">` +
                    `<button class="card-btn secondary btn-place-decor" type="button" ${placedQty >= ownedQty ? "disabled" : ""}>擺放 +1</button>` +
                    `<button class="card-btn btn-buy-decor" type="button"><span class="btn-main-txt">購買</span><span class="btn-sub-txt">${d.cost.shells}海貝</span></button>` +
                  `</div>`
                : `<button class="card-btn btn-buy-decor" type="button">購買 (${d.cost.shells}海貝)</button>`)
            : `<button class="card-btn btn-toggle-decor${equipped ? " equipped" : ""}" type="button">${owned ? (equipped ? "擺放中" : "點擊擺放") : `${d.cost.shells} 海貝`}</button>`;
        card.innerHTML =
          `<div class="card-preview-box"><img class="card-preview" loading="lazy" decoding="async" src="${previewUrl}" alt="${escapeHtml(d.name)}" /></div>` +
          (locked ? `<span class="lock-overlay">${LOCK_SVG}Lv.${d.unlock_level}</span>` : "") +
          `<div class="card-title-row"><span class="card-title">${escapeHtml(d.name)}</span><span class="card-badge">${escapeHtml(DECOR_LAYER_LABELS[d.slot_layer] || "裝飾")}</span></div>` +
          `<div class="card-sub">美感 +${d.beauty_score}${setLabel ? ` · ${escapeHtml(setLabel)}套裝` : ""}${subExtra}</div>` +
          actionsHtml;
        if (!locked) {
          if (isPlaceable) {
            const placeBtn = card.querySelector(".btn-place-decor");
            if (placeBtn && placedQty < ownedQty) {
              placeBtn.addEventListener("click", async () => {
                if (!hasPyWebView()) return;
                const res = await root.pywebview.api.place_decor(d.id);
                showToast((res && res.msg) || "");
                if (res && res.instance && decorMode) {
                  selectedDecorUid = res.instance.uid;
                  pixiApp.selectDecor(selectedDecorUid);
                }
                if (res && res.snapshot) applySnapshot(res.snapshot);
              });
            }
            const buyBtn = card.querySelector(".btn-buy-decor");
            if (buyBtn) {
              buyBtn.addEventListener("click", async () => {
                if (!hasPyWebView()) return;
                const res = await root.pywebview.api.buy_decor(d.id);
                showToast((res && res.msg) || "");
                if (res && res.snapshot) applySnapshot(res.snapshot);
              });
            }
          } else {
            card.querySelector(".btn-toggle-decor").addEventListener("click", async () => {
              if (!hasPyWebView()) return;
              const res = owned
                ? await root.pywebview.api.toggle_equip_decor(d.id)
                : await root.pywebview.api.buy_decor(d.id);
              showToast((res && res.msg) || "");
              if (res && res.snapshot) applySnapshot(res.snapshot);
            });
          }
        }
        drawerGrid.appendChild(card);
      }
    }

    function renderTanks() {
      const st = snapshot.state;
      const rotMin = (st.settings && st.settings.auto_rotate_min) || 0;
      const fishList = Array.isArray(st.fish) ? st.fish : [];
      const fishById = {};
      for (const sp of cachedCatalogs.fish || []) fishById[sp.id] = sp;
      const stageLabels = ["幼魚", "成魚", "皇冠", "星輝"];

      drawerTitle.textContent = "海底主題水箱";
      drawerMeta.textContent = `產值倍率 ×${st.value_mult || 1.0}${rotMin > 0 ? ` · 每 ${rotMin} 分輪播` : ""}`;

      // TOP: Tank backgrounds grid (switch, unlock, per-tank expansion)
      drawerCustom.classList.remove("hidden");
      drawerCustom.innerHTML = "";

      const tanksTitle = document.createElement("div");
      tanksTitle.className = "section-title-row";
      tanksTitle.innerHTML = "<span>海底主題水箱背景</span><span>點擊切換、解鎖或擴容</span>";
      drawerCustom.appendChild(tanksTitle);

      const tankGrid = document.createElement("div");
      tankGrid.className = "tank-top-grid";
      const unlocked = st.unlocked_tanks || ["tank01_reef"];
      for (const t of cachedCatalogs.tanks || []) {
        const isUnlocked = unlocked.includes(t.id);
        const isActive = st.active_tank === t.id;
        const locked = !isUnlocked && st.level < t.unlock_level;
        const previewUrl = pixiApp.getPreviewUrl(`${t.id}_bg`, "tank", t);
        const costText = `${(t.cost && t.cost.shells) || 0} 海貝${t.cost && t.cost.star_pearls ? ` + ${t.cost.star_pearls} 珍珠` : ""}`;
        const bonusTxt = t.value_bonus ? `產值 +${Math.round(t.value_bonus * 100)}%` : t.growth_bonus ? `成長 +${Math.round(t.growth_bonus * 100)}%` : "平衡環境";
        const expInfo = (st.tank_expansion_info && st.tank_expansion_info[t.id]) || null;
        const fmtExp = (c) => c ? `${c.shells}海貝${c.star_pearls ? `+${c.star_pearls}珍珠` : ""}` : "";
        const expandHtml = isUnlocked && expInfo
          ? `<div class="tank-expand-row">` +
              `<button class="card-btn secondary tank-expand-btn" type="button" data-exp-kind="fish" ${expInfo.fish_cost ? "" : "disabled"}>` +
                `${expInfo.fish_cost ? `魚位+1 (${fmtExp(expInfo.fish_cost)})` : `魚位已滿`}` +
              `</button>` +
              `<button class="card-btn secondary tank-expand-btn" type="button" data-exp-kind="pet" ${expInfo.pet_cost ? "" : "disabled"}>` +
                `${expInfo.pet_cost ? `寵槽+1 (${fmtExp(expInfo.pet_cost)})` : `寵槽已滿`}` +
              `</button>` +
            `</div>` +
            `<div class="tank-expand-row">` +
              `<button class="card-btn secondary tank-expand-btn" type="button" data-exp-kind="benthic" ${expInfo.benthic_cost ? "" : "disabled"}>` +
                `${expInfo.benthic_cost ? `底棲+1 (${fmtExp(expInfo.benthic_cost)})` : `底棲已滿`}` +
              `</button>` +
              `<button class="card-btn secondary tank-expand-btn" type="button" data-exp-kind="pelagic_show" ${expInfo.pelagic_show_cost ? "" : "disabled"}>` +
                `${expInfo.pelagic_show_cost ? `巡遊+1 (${fmtExp(expInfo.pelagic_show_cost)})` : `巡遊已滿`}` +
              `</button>` +
            `</div>`
          : "";
        const card = document.createElement("div");
        card.className = `card${locked ? " locked" : ""}`;
        const tCounts = (expInfo && expInfo.slot_counts) || { fish: 0, benthic: 0, pelagic_show: 0 };
        const ecoCapNote = expInfo
          ? ` · 魚${tCounts.fish} 底棲${tCounts.benthic}/${expInfo.benthic_slots || 3} 巡遊${tCounts.pelagic_show}/${expInfo.pelagic_show_slots || 1}`
          : "";
        card.innerHTML =
          `<div class="card-preview-box tank-box"><img class="card-preview" loading="lazy" decoding="async" src="${previewUrl}" alt="${escapeHtml(t.name)}" /></div>` +
          (locked ? `<span class="lock-overlay">${LOCK_SVG}Lv.${t.unlock_level}</span>` : "") +
          `<div class="card-title">${escapeHtml(t.name)}</div>` +
          `<div class="card-sub">${bonusTxt} · Lv.${t.unlock_level} 開放${ecoCapNote}</div>` +
          `<button class="card-btn btn-tank-main${isActive ? " equipped" : ""}" type="button" ${locked || isActive ? "disabled" : ""}>` +
          `${isActive ? "目前使用中" : isUnlocked ? "切換水箱" : locked ? `Lv.${t.unlock_level} 解鎖` : costText}</button>` +
          expandHtml;
        if (!locked && !isActive) {
          card.querySelector(".btn-tank-main").addEventListener("click", async () => {
            if (!hasPyWebView()) return;
            const res = isUnlocked
              ? await root.pywebview.api.switch_tank(t.id)
              : await root.pywebview.api.unlock_tank(t.id);
            showToast(res.msg || "");
            if (res.snapshot) applySnapshot(res.snapshot);
          });
        }
        card.querySelectorAll("[data-exp-kind]").forEach((eb) => {
          eb.addEventListener("click", async (ev) => {
            ev.stopPropagation();
            if (!hasPyWebView()) return;
            const res = await root.pywebview.api.expand_tank(t.id, eb.getAttribute("data-exp-kind"));
            showToast((res && res.msg) || "");
            if (res && res.ok && root.LuminaAudio) root.LuminaAudio.playLevelUp();
            if (res && res.snapshot) applySnapshot(res.snapshot);
          });
        });
        tankGrid.appendChild(card);
      }
      drawerCustom.appendChild(tankGrid);

      const rosterTitle = document.createElement("div");
      rosterTitle.className = "section-title-row";
      const rCounts = st.slot_counts || { fish: fishList.length, benthic: 0, pelagic_show: 0 };
      rosterTitle.innerHTML = `<span>魚位 ${rCounts.fish}/${st.fish_cap || 0} · 底棲位 ${rCounts.benthic}/${st.benthic_slots || 3} · 巡遊位 ${rCounts.pelagic_show}/${st.pelagic_show_slots || 1}</span><span>點卡片勾選淘汰 · 點「檢視」查看檔案卡</span>`;
      drawerCustom.appendChild(rosterTitle);

      // Clear stale selections on tank switch or sold fish
      if (lastRosterTankId !== st.active_tank) {
        lastRosterTankId = st.active_tank;
        selectedRosterUids.clear();
        resetBatchSellConfirm();
      }
      const validUids = new Set(fishList.map((f) => f.uid));
      for (const uid of Array.from(selectedRosterUids)) {
        if (!validUids.has(uid)) selectedRosterUids.delete(uid);
      }
      if (selectedRosterUids.size === 0) resetBatchSellConfirm();

      const sellMap = st.fish_sell_values || {};
      let selShells = 0;
      let selPearls = 0;
      for (const uid of selectedRosterUids) {
        const info = sellMap[uid];
        if (info) {
          selShells += Number(info.shells || 0);
          selPearls += Number(info.star_pearls || 0);
        }
      }
      const batchBar = document.createElement("div");
      batchBar.className = "roster-batch-bar";
      const payoutTxt = selectedRosterUids.size > 0
        ? `預計 <strong>${selShells.toLocaleString()} 海貝${selPearls > 0 ? ` + ${selPearls} 珍珠` : ""}</strong>`
        : "可一次選取多條魚批次放生換海貝";
      const batchBtnTxt = batchSellConfirm
        ? `確定販售 ${selectedRosterUids.size} 隻？`
        : `一鍵販售 (${selectedRosterUids.size})`;
      batchBar.innerHTML =
        `<div class="roster-batch-summary">已選取 <strong>${selectedRosterUids.size}</strong> 隻 · ${payoutTxt}</div>` +
        `<div class="roster-batch-btns">` +
          `<button type="button" class="card-btn secondary" id="btn-roster-select-all" ${fishList.length <= 1 ? "disabled" : ""}>全選(留1隻)</button>` +
          `<button type="button" class="card-btn secondary" id="btn-roster-clear" ${selectedRosterUids.size === 0 ? "disabled" : ""}>取消選取</button>` +
          `<button type="button" class="card-btn secondary" id="btn-roster-batch-reserve" ${selectedRosterUids.size === 0 ? "disabled" : ""}>移入水池 (${selectedRosterUids.size})</button>` +
          `<button type="button" class="card-btn danger" id="btn-roster-batch-sell" ${selectedRosterUids.size === 0 ? "disabled" : ""}>${escapeHtml(batchBtnTxt)}</button>` +
        `</div>`;
      const rerenderTanksKeepScroll = () => {
        const bodyEl = document.getElementById("drawer-body");
        const prevTop = bodyEl ? bodyEl.scrollTop : 0;
        renderTanks();
        if (bodyEl) bodyEl.scrollTop = prevTop;
      };
      batchBar.querySelector("#btn-roster-select-all").addEventListener("click", (ev) => {
        ev.stopPropagation();
        selectedRosterUids.clear();
        resetBatchSellConfirm();
        // Keep the oldest/first fish safe so batch sell always leaves at least 1 fish
        for (let i = 1; i < fishList.length; i++) {
          selectedRosterUids.add(fishList[i].uid);
        }
        rerenderTanksKeepScroll();
      });
      batchBar.querySelector("#btn-roster-clear").addEventListener("click", (ev) => {
        ev.stopPropagation();
        selectedRosterUids.clear();
        resetBatchSellConfirm();
        rerenderTanksKeepScroll();
      });
      const batchReserveBtn = batchBar.querySelector("#btn-roster-batch-reserve");
      if (batchReserveBtn) {
        batchReserveBtn.addEventListener("click", async (ev) => {
          ev.stopPropagation();
          if (reserveTransferBusy || selectedRosterUids.size === 0 || !hasPyWebView()) return;
          const uids = Array.from(selectedRosterUids);
          const fishMap = new Map(fishList.map((ff) => [ff.uid, ff]));
          const sampleVisuals = uids.slice(0, 4).map((uid) => {
            const ff = fishMap.get(uid);
            const sp = ff ? fishById[ff.species_id] : null;
            const pos = pixiApp.getFishScreenPos ? pixiApp.getFishScreenPos(uid) : null;
            return {
              uid,
              url: sp ? pixiApp.getPreviewUrl(sp.id, "fish", sp, (ff && ff.variant) || "normal") : "",
              x: pos ? pos.x : window.innerWidth * 0.5,
              y: pos ? pos.y : window.innerHeight * 0.45
            };
          });
          reserveTransferBusy = true;
          batchReserveBtn.disabled = true;
          try {
            const res = await root.pywebview.api.store_fish_batch_in_reserve(uids);
            showToast((res && res.msg) || "");
            if (res && res.ok) {
              const movedUids = Array.isArray(res.moved_uids) && res.moved_uids.length > 0 ? res.moved_uids : uids;
              const nowMs = Date.now();
              for (const mUid of movedUids) recentReserveUids.set(mUid, nowMs + 8000);
              selectedRosterUids.clear();
              resetBatchSellConfirm();
              if (selectedFishUid && movedUids.includes(selectedFishUid)) closeInspector();
              if (root.LuminaAudio) root.LuminaAudio.playPearlCollect(false);
              sampleVisuals.forEach((sv, idx) => {
                if (pixiApp.playReserveStoreFx) pixiApp.playReserveStoreFx(sv.uid, sv.x, sv.y);
                playFishArcToNav(
                  sv.url,
                  sv.x,
                  sv.y,
                  '[data-tab="reserve"]',
                  idx === 0 ? `+${movedUids.length}` : "",
                  idx * 75
                );
              });
            }
            if (res && res.snapshot) applySnapshot(res.snapshot);
          } finally {
            reserveTransferBusy = false;
            batchReserveBtn.disabled = selectedRosterUids.size === 0;
          }
        });
      }
      batchBar.querySelector("#btn-roster-batch-sell").addEventListener("click", async (ev) => {
        ev.stopPropagation();
        if (selectedRosterUids.size === 0 || !hasPyWebView()) return;
        if (!batchSellConfirm) {
          batchSellConfirm = true;
          if (batchSellConfirmTimer) clearTimeout(batchSellConfirmTimer);
          batchSellConfirmTimer = setTimeout(() => {
            resetBatchSellConfirm();
            if (activeTab === "tanks") rerenderTanksKeepScroll();
          }, 4000);
          rerenderTanksKeepScroll();
          return;
        }
        const uids = Array.from(selectedRosterUids);
        resetBatchSellConfirm();
        const res = await root.pywebview.api.sell_fish_batch(uids);
        showToast((res && res.msg) || "");
        if (res && res.ok) {
          selectedRosterUids.clear();
          if (selectedFishUid && uids.includes(selectedFishUid)) closeInspector();
          if (root.LuminaAudio) {
            const hasPearls = Boolean(res.payout && res.payout.star_pearls > 0);
            root.LuminaAudio.playPearlCollect(hasPearls);
          }
        }
        if (res && res.snapshot) applySnapshot(res.snapshot);
      });
      drawerCustom.appendChild(batchBar);

      // BOTTOM: Wrapped multi-row visual Fish Roster cards (no horizontal scroll)
      drawerGrid.innerHTML = "";
      if (fishList.length === 0) {
        const empty = document.createElement("div");
        empty.style.gridColumn = "1 / -1";
        empty.style.padding = "16px";
        empty.style.textAlign = "center";
        empty.style.fontSize = "12px";
        empty.style.color = "var(--muted-text)";
        empty.textContent = "此水箱目前沒有魚隻，可至「商店」領養新夥伴。";
        drawerGrid.appendChild(empty);
        return;
      }

      for (const f of fishList) {
        const sp = fishById[f.species_id] || {};
        const label = (f.nickname && f.nickname.trim()) ? f.nickname.trim() : (sp.name || f.species_id);
        const stageIdx = Math.min(3, Math.max(0, Number(f.stage || 0)));
        const stageTxt = stageLabels[stageIdx] || "幼魚";
        const tierNum = Math.max(1, Math.min(6, Number(String(sp.tier || 1).replace(/[^\d]/g, "")) || 1));
        const variant = f.variant || "normal";
        const qRevealed = Boolean(f.quality_revealed);
        const varHtml = renderQualityBadgeHtml(f.quality, qRevealed, {
          lit: qRevealed,
          crowned: stageIdx >= 2 && qRevealed
        });
        const starLv = Math.max(0, Math.min(5, Number(f.star_level || 0)));
        const starHtml = starLv > 0 ? `<span class="card-badge">${starLv}★</span>` : "";
        const previewUrl = pixiApp.getPreviewUrl(sp.id || f.species_id, "fish", sp, variant);
        const cdSec = Math.max(0, Number(f.cooldown_remain || 0));
        const cdTxt = stageIdx === 0
          ? "成長中"
          : f.hungry
            ? "飢餓暫停"
            : (cdSec >= 3600 ? formatHMS(cdSec) : formatMS(cdSec));
        const sInfo = sellMap[f.uid] || { shells: 30, star_pearls: 0 };
        const sellTxt = `${sInfo.shells} 海貝${sInfo.star_pearls > 0 ? `+${sInfo.star_pearls}珍珠` : ""}`;
        const isSelected = selectedRosterUids.has(f.uid);

        const card = document.createElement("div");
        card.className = `card card-tier-${tierNum} roster-fish-card${isSelected ? " selected" : ""}`;
        card.setAttribute("data-roster-uid", f.uid);
        const ecoTagRoster = renderEcologyTagHtml(sp);
        card.innerHTML =
          `<span class="roster-select-check">${isSelected ? "已選" : "選取"}</span>` +
          `<div class="card-preview-box"><img class="card-preview" loading="lazy" decoding="async" src="${previewUrl}" alt="${escapeHtml(label)}" /></div>` +
          `<div class="card-title-row"><span class="card-title">${escapeHtml(label)}</span><span style="display:inline-flex;align-items:center;gap:4px;">${ecoTagRoster}${varHtml}${starHtml}<span class="card-badge">${escapeHtml(stageTxt)}</span></span></div>` +
          `<div class="card-spec-grid">` +
            `<div class="card-spec-cell"><span>產出倒數</span><strong>${escapeHtml(cdTxt)}</strong></div>` +
            `<div class="card-spec-cell"><span>放生價值</span><strong>${escapeHtml(sellTxt)}</strong></div>` +
          `</div>` +
          `<button type="button" class="card-btn secondary btn-roster-inspect">檢視檔案</button>`;
        card.addEventListener("click", (ev) => {
          ev.stopPropagation();
          resetBatchSellConfirm();
          if (selectedRosterUids.has(f.uid)) {
            selectedRosterUids.delete(f.uid);
          } else {
            selectedRosterUids.add(f.uid);
          }
          rerenderTanksKeepScroll();
        });
        card.querySelector(".btn-roster-inspect").addEventListener("click", (ev) => {
          ev.stopPropagation();
          pixiApp.summonFishToView(f.uid);
          openInspector(f.uid);
        });
        drawerGrid.appendChild(card);
      }
    }

    function renderFusion() {
      const st = snapshot.state;
      const pods = st.fusion_pods || [];
      const inv = st.inventory || {};
      const recipes = cachedCatalogs.recipes || [];
      drawerTitle.textContent = "寶物融合實驗室";
      drawerMeta.textContent = `孵化槽 ${pods.length}/3 · 日常打字自動加速`;
      drawerCustom.innerHTML = "";

      // 1) 3 Live Incubation Pods
      const podRow = document.createElement("div");
      podRow.className = "fusion-pods-row";
      for (let i = 0; i < 3; i++) {
        const pod = pods[i];
        const el = document.createElement("div");
        if (!pod) {
          el.className = "pod-card empty";
          el.textContent = `融合槽 #${i + 1}（閒置）`;
        } else {
          const isReady = Boolean(pod.ready) || Number(pod.remain_sec || 0) <= 0;
          const dur = Math.max(1, Number(pod.duration_sec || 1));
          const pct = isReady ? 100 : Math.max(0, Math.min(100, ((dur - Number(pod.remain_sec || 0)) / dur) * 100));
          el.className = `pod-card${isReady ? " ready" : ""}`;
          el.innerHTML =
            `<div class="pod-head"><span>${escapeHtml(pod.result_name)}</span><span data-pod-remain="${isReady ? 0 : Number(pod.remain_sec || 0)}">${isReady ? "可收成" : formatMS(pod.remain_sec)}</span></div>` +
            `<div class="insp-bar-track"><div style="height:100%;width:${pct.toFixed(1)}%;background:linear-gradient(90deg,#24D0C4,#FFB636);border-radius:999px;"></div></div>` +
            `<button class="card-btn" type="button" ${isReady ? "" : "disabled"}>${isReady ? "孵化收成" : "孵化中..."}</button>`;
          if (isReady) {
            el.querySelector(".card-btn").addEventListener("click", async () => {
              if (!hasPyWebView()) return;
              const res = await root.pywebview.api.claim_fusion(pod.pod_id);
              showToast(res.msg || "");
              if (res.snapshot) applySnapshot(res.snapshot);
            });
          }
        }
        podRow.appendChild(el);
      }
      drawerCustom.appendChild(podRow);

      // 2) Dynamic 3-Item Fusion Matrix (v3.0)
      const matBox = document.createElement("div");
      matBox.className = "matrix-box";
      const invKeys = Object.keys(inv).filter((k) => Number(inv[k] || 0) > 0);
      const countsPicked = {};
      matrixSelection.forEach((id) => { countsPicked[id] = (countsPicked[id] || 0) + 1; });

      const slotChips = [0, 1, 2]
        .map((i) => {
          const itemId = matrixSelection[i];
          if (!itemId) {
            return `<span class="matrix-slot" data-slot-idx="${i}">素材槽 ${i + 1}</span>`;
          }
          return (
            `<span class="matrix-slot filled" data-slot-idx="${i}">` +
              `<img class="matrix-slot-img" src="${getItemPreviewUrl(itemId)}" alt="" />` +
              `<span>${escapeHtml(getItemLabel(itemId))}</span>` +
            `</span>`
          );
        })
        .join("");
      const dynCapLv = Number((derived && derived.dynamic_fusion_cap_level) || 0);
      const dynPoolCnt = Number((derived && derived.dynamic_fusion_pool_count) || 0);
      const dynHint = dynCapLv > 0 ? `目前可融合至 Lv.${dynCapLv}（${dynPoolCnt} 種候選）` : "任意 3 件產物 → 水晶 / 融合魚";
      matBox.innerHTML =
        `<div class="section-title-row"><span>動態三件融合矩陣</span><span>${escapeHtml(dynHint)}</span></div>` +
        `<div class="matrix-slots">${slotChips}<button id="btn-matrix-go" class="card-btn" type="button" style="min-height:26px;padding:3px 12px;margin-top:0;" ${matrixSelection.length === 3 && pods.length < 3 ? "" : "disabled"}>啟動矩陣融合</button><button id="btn-matrix-clear" class="card-btn secondary" type="button" style="min-height:26px;padding:3px 10px;margin-top:0;">清空</button></div>` +
        `<div class="inv-picker" id="matrix-inv-picker"></div>`;
      const picker = matBox.querySelector("#matrix-inv-picker");
      if (invKeys.length === 0) {
        picker.innerHTML = '<span style="font-size:11px;color:var(--muted-text);">背包尚無產物素材，請先收成魚群掉落物。</span>';
      } else {
        for (const iid of invKeys) {
          const avail = Number(inv[iid] || 0) - (countsPicked[iid] || 0);
          const itemLabel = getItemLabel(iid);
          const btn = document.createElement("button");
          btn.type = "button";
          btn.className = "item-tile";
          btn.disabled = avail <= 0 || matrixSelection.length >= 3;
          btn.setAttribute("data-item-id", iid);
          btn.setAttribute("data-have", String(Math.max(0, avail)));
          btn.innerHTML =
            `<span class="item-tile-qty">×${Math.max(0, avail)}</span>` +
            `<img class="item-tile-img" loading="lazy" decoding="async" src="${getItemPreviewUrl(iid)}" alt="${escapeHtml(itemLabel)}" />` +
            `<span class="item-tile-name">${escapeHtml(itemLabel)}</span>`;
          btn.addEventListener("pointerenter", () => showItemSourceTooltip(iid, btn, Math.max(0, avail), 0));
          btn.addEventListener("pointerleave", () => hideItemSourceTooltip());
          btn.addEventListener("click", (ev) => {
            ev.stopPropagation();
            hideItemSourceTooltip();
            if (matrixSelection.length < 3 && avail > 0) {
              matrixSelection.push(iid);
              renderFusion();
            }
          });
          picker.appendChild(btn);
        }
      }
      matBox.querySelectorAll(".matrix-slot.filled").forEach((s) => {
        s.addEventListener("click", (ev) => {
          ev.stopPropagation();
          const idx = Number(s.getAttribute("data-slot-idx"));
          matrixSelection.splice(idx, 1);
          renderFusion();
        });
      });
      matBox.querySelector("#btn-matrix-clear").addEventListener("click", (ev) => {
        ev.stopPropagation();
        matrixSelection = [];
        renderFusion();
      });
      matBox.querySelector("#btn-matrix-go").addEventListener("click", async (ev) => {
        ev.stopPropagation();
        if (!hasPyWebView() || matrixSelection.length !== 3) return;
        const res = await root.pywebview.api.start_dynamic_fusion(matrixSelection);
        showToast(res.msg || "");
        if (res.ok) matrixSelection = [];
        if (res.snapshot) applySnapshot(res.snapshot);
      });
      drawerCustom.appendChild(matBox);

      // 3) Curated 15 T5 Recipes
      const recTitle = document.createElement("div");
      recTitle.className = "section-title-row";
      recTitle.innerHTML = `<span>精選融合食譜（${recipes.length} 道）</span><span>Lv.20 開放</span>`;
      drawerCustom.appendChild(recTitle);

      const recGrid = document.createElement("div");
      recGrid.className = "custom-grid";
      for (const r of recipes) {
        const locked = st.level < (r.unlock_level || 20);
        const needMap = {};
        for (const iid of r.ingredients || []) needMap[iid] = (needMap[iid] || 0) + 1;
        const canCraft = !locked && pods.length < 3 && Object.keys(needMap).every((k) => (inv[k] || 0) >= needMap[k]);
        const ingHtml = Object.keys(needMap)
          .map((k) => {
            const have = inv[k] || 0;
            const need = needMap[k];
            const ok = have >= need;
            return (
              `<span class="ing-pill${ok ? " ok" : " missing"}" data-item-id="${escapeHtml(k)}" data-have="${have}" data-need="${need}" data-missing="${ok ? "0" : "1"}">` +
                `<img class="ing-pill-img" loading="lazy" decoding="async" src="${getItemPreviewUrl(k)}" alt="" />` +
                `<span class="ing-pill-name">${escapeHtml(getItemLabel(k))}</span>` +
                `<span class="ing-pill-count">${have}/${need}</span>` +
              `</span>`
            );
          })
          .join("");
        const resSpec = findFishSpec(r.result_species_id);
        const resPreview = resSpec ? pixiApp.getPreviewUrl(resSpec.id, "fish", resSpec) : "";
        const resEco = renderEcologyTagHtml(resSpec);
        const card = document.createElement("div");
        card.className = `card${locked ? " locked" : ""}`;
        card.innerHTML =
          (resPreview ? `<div class="card-preview-box"><img class="card-preview" loading="lazy" src="${resPreview}" alt="${escapeHtml(r.result_name)}" /></div>` : "") +
          `<div class="card-title-row"><span class="card-title">${escapeHtml(r.result_name)}</span><span style="display:inline-flex;align-items:center;gap:4px;">${resEco}<span class="card-badge">${Math.round((r.hatch_sec || 1800) / 60)}m</span></span></div>` +
          `<div class="ing-list">${ingHtml}</div>` +
          `<button class="card-btn" type="button" ${canCraft ? "" : "disabled"}>${locked ? `Lv.${r.unlock_level} 解鎖` : pods.length >= 3 ? "槽位已滿" : canCraft ? "開始融合" : "素材不足"}</button>`;
        card.querySelectorAll(".ing-pill[data-item-id]").forEach((pill) => {
          pill.addEventListener("pointerenter", () =>
            showItemSourceTooltip(
              pill.getAttribute("data-item-id"),
              pill,
              pill.getAttribute("data-have"),
              pill.getAttribute("data-need")
            )
          );
          pill.addEventListener("pointerleave", () => hideItemSourceTooltip());
        });
        if (canCraft) {
          card.querySelector(".card-btn").addEventListener("click", async () => {
            if (!hasPyWebView()) return;
            const res = await root.pywebview.api.start_fusion(r.id);
            showToast(res.msg || "");
            if (res.snapshot) applySnapshot(res.snapshot);
          });
        }
        recGrid.appendChild(card);
      }
      drawerCustom.appendChild(recGrid);

      // 4) v5.1 15 Theme Pavilions moved into Fusion Lab (lazy per-pavilion recipe loading)
      const pavTitle = document.createElement("div");
      pavTitle.className = "section-title-row";
      pavTitle.style.marginTop = "12px";
      pavTitle.innerHTML = `<span>15 大主題分館合成配方</span><span>依等級門檻解鎖</span>`;
      drawerCustom.appendChild(pavTitle);

      const pavBar = document.createElement("div");
      pavBar.className = "pavilion-bar";
      for (const [pk, plabel] of FUSION_PAVILION_LIST) {
        const pb = document.createElement("button");
        pb.type = "button";
        pb.className = `pavilion-pill${fusionPavilionFilter === pk ? " active" : ""}`;
        pb.textContent = plabel;
        pb.addEventListener("click", async (ev) => {
          ev.stopPropagation();
          fusionPavilionFilter = pk;
          if (!fusionPavilionCache[pk] && hasPyWebView() && root.pywebview.api.get_pavilion_fusion_recipes) {
            const res = await root.pywebview.api.get_pavilion_fusion_recipes(pk, "");
            if (res && Array.isArray(res.recipes)) fusionPavilionCache[pk] = res.recipes;
          }
          renderFusion();
        });
        pavBar.appendChild(pb);
      }
      drawerCustom.appendChild(pavBar);

      const pavGrid = document.createElement("div");
      pavGrid.className = "custom-grid";
      const pavRecs = fusionPavilionCache[fusionPavilionFilter];
      if (!pavRecs && hasPyWebView() && root.pywebview.api.get_pavilion_fusion_recipes) {
        pavGrid.innerHTML = `<div style="font-size:12px;color:#7A5A3A;padding:8px;">載入分館合成配方中...</div>`;
        root.pywebview.api.get_pavilion_fusion_recipes(fusionPavilionFilter, "").then((res) => {
          fusionPavilionCache[fusionPavilionFilter] = (res && Array.isArray(res.recipes)) ? res.recipes : [];
          if (activeTab === "fusion") renderFusion();
        }).catch(() => {});
      } else if (Array.isArray(pavRecs)) {
        for (const r of pavRecs.slice(0, 24)) {
          const locked = Number(st.level || 1) < Number(r.unlock_level || 20);
          const needMap = {};
          for (const iid of r.ingredients || []) needMap[iid] = (needMap[iid] || 0) + 1;
          const hasItems = Object.keys(needMap).every((k) => Number(inv[k] || 0) >= needMap[k]);
          const canAfford = Number(st.shells || 0) >= Number(r.cost_shells || 0) && Number(st.star_pearls || 0) >= Number(r.cost_pearls || 0);
          const canCraft = !locked && pods.length < 3 && hasItems && canAfford;
          const ingHtml = Object.keys(needMap).map((k) => {
            const have = Number(inv[k] || 0);
            const need = needMap[k];
            const ok = have >= need;
            return `<span class="ing-pill${ok ? " ok" : " missing"}" data-item-id="${escapeHtml(k)}" data-have="${have}" data-need="${need}" data-missing="${ok ? "0" : "1"}"><img class="ing-pill-img" loading="lazy" src="${getItemPreviewUrl(k)}" alt="" /><span class="ing-pill-name">${escapeHtml(getItemLabel(k))}</span><span class="ing-pill-count">${have}/${need}</span></span>`;
          }).join("");
          const card = document.createElement("div");
          card.className = `card${locked ? " locked" : ""}`;
          const fSpec = findFishSpec(r.result_species_id);
          const previewUrl = fSpec ? pixiApp.getPreviewUrl(fSpec.id, "fish", fSpec) : "";
          card.innerHTML =
            (previewUrl ? `<div class="card-preview-box"><img class="card-preview" loading="lazy" src="${previewUrl}" alt="${escapeHtml(r.result_name)}" /></div>` : "") +
            `<div class="card-title-row"><span class="card-title">${escapeHtml(r.result_name)}</span><span class="card-badge">T${r.tier || 3}</span></div>` +
            `<div class="ing-list">${ingHtml}</div>` +
            `<div class="card-sub">${Number(r.cost_shells || 0).toLocaleString()} 海貝${r.cost_pearls ? ` + ${r.cost_pearls} 珍珠` : ""}</div>` +
            `<button class="card-btn" type="button" ${canCraft ? "" : "disabled"}>${locked ? `${LOCK_SVG}Lv.${r.unlock_level} 解鎖合成公式` : pods.length >= 3 ? "槽位已滿" : canCraft ? "開始分館融合" : "素材或貨幣不足"}</button>`;
          card.querySelectorAll(".ing-pill[data-item-id]").forEach((pill) => {
            pill.addEventListener("pointerenter", () => showItemSourceTooltip(pill.getAttribute("data-item-id"), pill, pill.getAttribute("data-have"), pill.getAttribute("data-need")));
            pill.addEventListener("pointerleave", () => hideItemSourceTooltip());
          });
          if (canCraft) {
            card.querySelector(".card-btn").addEventListener("click", async () => {
              if (!hasPyWebView()) return;
              const res = await root.pywebview.api.start_pavilion_fusion(r.result_species_id);
              showToast((res && res.msg) || "");
              if (res && res.snapshot) applySnapshot(res.snapshot);
            });
          }
          pavGrid.appendChild(card);
        }
      }
      drawerCustom.appendChild(pavGrid);
      startFusionTicker();
    }

    function renderReserve() {
      const st = snapshot.state;
      const pool = Array.isArray(st.reserve_pool) ? st.reserve_pool : [];
      const cap = Math.max(30, Number(st.reserve_pool_cap || 30));
      const nxt = st.reserve_pool_next_expand;
      drawerTitle.textContent = "深海備用水池（無損休眠收藏）";
      drawerMeta.textContent = `已收藏 ${pool.length} / ${cap} 格`;
      drawerCustom.innerHTML = "";
      drawerGrid.innerHTML = "";
      drawerGrid.classList.remove("hidden");

      const bar = document.createElement("div");
      bar.className = "reserve-header-bar";
      bar.innerHTML =
        `<span>備用水池容量：<strong>${pool.length} / ${cap}</strong>（保留完整領養日期、暱稱、星級與產出履歷）</span>` +
        (nxt
          ? `<button id="btn-expand-reserve" type="button" class="card-btn" style="min-height:26px;padding:3px 12px;margin-top:0;">擴充至 ${nxt.target_cap} 格（${Number(nxt.cost_shells || 0).toLocaleString()} 海貝）</button>`
          : `<span class="card-badge">已達最大 500 格</span>`);
      const expBtn = bar.querySelector("#btn-expand-reserve");
      if (expBtn) {
        expBtn.addEventListener("click", async (ev) => {
          ev.stopPropagation();
          if (!hasPyWebView()) return;
          const res = await root.pywebview.api.expand_reserve_pool();
          showToast((res && res.msg) || "");
          if (res && res.snapshot) applySnapshot(res.snapshot);
        });
      }
      drawerCustom.appendChild(bar);

      if (pool.length === 0) {
        const empty = document.createElement("div");
        empty.className = "card";
        empty.style.gridColumn = "1 / -1";
        empty.style.textAlign = "center";
        empty.innerHTML = `<div class="card-sub">目前備用水池空空如也。點擊水箱內的魚隻開啟個人檔案卡，即可按「移入水池」安全收藏！</div>`;
        drawerGrid.appendChild(empty);
        return;
      }

      const nowMs = Date.now();
      for (const [k, exp] of Array.from(recentReserveUids.entries())) {
        if (exp <= nowMs) recentReserveUids.delete(k);
      }

      for (const f of pool) {
        const spec = findFishSpec(f.species_id);
        if (!spec) continue;
        const name = (f.nickname && f.nickname.trim()) ? f.nickname.trim() : spec.name;
        const previewUrl = pixiApp.getPreviewUrl(spec.id, "fish", spec, f.variant || "normal");
        const qBadge = renderQualityBadgeHtml(f.quality, Boolean(f.quality_revealed), { lit: Boolean(f.quality_revealed), crowned: Number(f.stage || 0) >= 2 });
        const starLv = Math.max(0, Math.min(5, Number(f.star_level || 0)));
        const days = Math.max(1, Math.floor((Date.now() / 1000 - Number(f.adopted_at || Date.now() / 1000)) / 86400) + 1);
        const isFresh = recentReserveUids.has(f.uid);
        const card = document.createElement("div");
        card.className = `card${isFresh ? " reserve-card-new" : ""}`;
        const ecoRes = renderEcologyTagHtml(spec);
        card.innerHTML =
          `<div class="card-preview-box"><img class="card-preview" loading="lazy" src="${previewUrl}" alt="${escapeHtml(name)}" /></div>` +
          `<div class="card-title-row"><span class="card-title">${escapeHtml(name)}</span><span style="display:inline-flex;align-items:center;gap:4px;">${ecoRes}${starLv > 0 ? `<span class="card-badge">${starLv}★</span>` : ""}</span></div>` +
          `<div class="q-badge-row">${qBadge}</div>` +
          `<div class="card-sub">已陪伴 ${days} 天 · 累計 ${Number(f.total_value_shells || 0).toLocaleString()} 海貝 / ${Number(f.total_value_pearls || 0)} 珍珠</div>` +
          `<button class="card-btn" type="button">放回目前水箱</button>`;
        const retBtn = card.querySelector(".card-btn");
        retBtn.addEventListener("click", async (ev) => {
          ev.stopPropagation();
          if (reserveTransferBusy || !hasPyWebView()) return;
          const imgEl = card.querySelector(".card-preview");
          const rect = (imgEl || card).getBoundingClientRect();
          const startX = rect.left + rect.width * 0.5;
          const startY = rect.top + rect.height * 0.5;
          reserveTransferBusy = true;
          retBtn.disabled = true;
          try {
            const res = await root.pywebview.api.retrieve_fish_from_reserve(f.uid, st.active_tank);
            showToast((res && res.msg) || "");
            if (res && res.ok) {
              recentReserveUids.delete(f.uid);
              card.classList.add("reserve-card-leaving");
              if (root.LuminaAudio) root.LuminaAudio.playPearlCollect(false);
              playFishArcToNav(previewUrl, startX, startY, '[data-tab="tanks"]', "+1");
              await new Promise((resolve) => setTimeout(resolve, 200));
              if (res.snapshot) applySnapshot(res.snapshot);
              if (pixiApp.playReserveRetrieveFx) pixiApp.playReserveRetrieveFx(f.uid);
            } else if (res && res.snapshot) {
              applySnapshot(res.snapshot);
            }
          } finally {
            reserveTransferBusy = false;
            if (retBtn.isConnected) retBtn.disabled = false;
          }
        });
        drawerGrid.appendChild(card);
      }
    }

    function renderUpgradeWorkshop() {
      const st = snapshot.state;
      const fishes = Array.isArray(st.fish) ? st.fish : [];
      const upMap = st.fish_upgrade_map || {};
      drawerTitle.textContent = "Mstar 式拚升階工坊（絕不碎魚・祝福保底）";
      drawerMeta.textContent = `海貝 ${Number(st.shells || 0).toLocaleString()} · 珍珠 ${Number(st.star_pearls || 0)}`;
      drawerCustom.innerHTML = "";

      if (fishes.length === 0) {
        drawerCustom.innerHTML = `<div class="card"><div class="card-sub">目前水箱沒有可強化的魚隻。</div></div>`;
        return;
      }
      if (!workshopSelectedUid || !fishes.some((f) => f.uid === workshopSelectedUid)) {
        workshopSelectedUid = fishes[0].uid;
      }

      const wrap = document.createElement("div");
      wrap.className = "workshop-wrap";

      const list = document.createElement("div");
      list.className = "workshop-list";
      for (const f of fishes) {
        const spec = findFishSpec(f.species_id);
        if (!spec) continue;
        const name = (f.nickname && f.nickname.trim()) ? f.nickname.trim() : spec.name;
        const row = document.createElement("div");
        row.className = `workshop-fish-item${f.uid === workshopSelectedUid ? " active" : ""}`;
        const url = pixiApp.getPreviewUrl(spec.id, "fish", spec, f.variant || "normal");
        const qBadge = renderQualityBadgeHtml(f.quality, Boolean(f.quality_revealed), { lit: Boolean(f.quality_revealed) });
        row.innerHTML =
          `<img src="${url}" alt="" />` +
          `<div style="min-width:0;flex:1;"><div style="font-size:12px;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${escapeHtml(name)}</div><div style="display:flex;gap:4px;align-items:center;margin-top:2px;">${qBadge}<span style="font-size:11px;font-weight:700;">${Number(f.star_level || 0)}★</span></div></div>`;
        row.addEventListener("click", () => {
          workshopSelectedUid = f.uid;
          workshopLastFx = null;
          renderUpgradeWorkshop();
        });
        list.appendChild(row);
      }

      const selFish = fishes.find((f) => f.uid === workshopSelectedUid) || fishes[0];
      const selSpec = findFishSpec(selFish.species_id) || {};
      const selName = (selFish.nickname && selFish.nickname.trim()) ? selFish.nickname.trim() : (selSpec.name || selFish.species_id);
      const info = upMap[selFish.uid] || { star_level: 0, upgrade_pity: 0, star: {}, quality_upgrade: {} };
      const branch = workshopMode === "quality" ? (info.quality_upgrade || {}) : (info.star || {});
      const pity = Math.max(0, Math.min(100, Number(info.upgrade_pity || 0)));

      const stage = document.createElement("div");
      stage.className = "workshop-stage";
      const imgUrl = selSpec.id ? pixiApp.getPreviewUrl(selSpec.id, "fish", selSpec, selFish.variant || "normal") : "";
      const modeBar =
        `<div style="display:flex;gap:8px;justify-content:center;">` +
          `<button id="ws-mode-star" type="button" class="filter-pill${workshopMode === "star" ? " active" : ""}">星級強化 (${info.star_level || 0}★→5★)</button>` +
          `<button id="ws-mode-qual" type="button" class="filter-pill${workshopMode === "quality" ? " active" : ""}">品質突破 (常鱗→虹霓)</button>` +
        `</div>`;

      let detailHtml = "";
      if (branch.can_upgrade) {
        const haveIt = Number(branch.have_item_qty || 0);
        const needIt = Number(branch.cost_item_qty || 1);
        const okIt = haveIt >= needIt;
        detailHtml =
          `<div style="text-align:center;font-size:13px;font-weight:800;">成功率：<span style="color:#B86E10;font-size:16px;">${branch.rate_pct || 0}%</span>${pity >= 100 ? "（祝福滿額・本次必過！）" : ""}</div>` +
          `<div class="ing-list" style="justify-content:center;">` +
            `<span class="ing-pill ${Number(st.shells || 0) >= Number(branch.cost_shells || 0) ? "ok" : "missing"}">${Number(branch.cost_shells || 0).toLocaleString()} 海貝</span>` +
            `<span class="ing-pill ${Number(st.star_pearls || 0) >= Number(branch.cost_pearls || 0) ? "ok" : "missing"}">${Number(branch.cost_pearls || 0)} 星輝珍珠</span>` +
            `<span class="ing-pill ${okIt ? "ok" : "missing"}" data-item-id="${escapeHtml(branch.cost_item_id || "")}" data-have="${haveIt}" data-need="${needIt}" data-missing="${okIt ? "0" : "1"}"><img class="ing-pill-img" src="${getItemPreviewUrl(branch.cost_item_id || "")}" alt="" /><span class="ing-pill-name">${escapeHtml(branch.cost_item_name || "素材")}</span><span class="ing-pill-count">${haveIt}/${needIt}</span></span>` +
          `</div>` +
          `<button id="ws-do-upgrade" type="button" class="card-btn" style="align-self:center;min-width:190px;">立即凝萃升階</button>`;
      } else {
        detailHtml = `<div class="card-sub" style="text-align:center;">${escapeHtml(branch.reason || "已達最高階級！")}</div>`;
      }

      const fxBanner = workshopLastFx
        ? `<div class="workshop-fx-banner ${workshopLastFx.success ? "ok" : "fail"}">${escapeHtml(workshopLastFx.msg)}</div>`
        : "";

      stage.innerHTML =
        modeBar +
        `<div style="display:flex;flex-direction:column;align-items:center;gap:6px;padding:6px 0;">` +
          `<img src="${imgUrl}" alt="" style="width:96px;height:72px;object-fit:contain;" />` +
          `<div style="font-size:16px;font-weight:900;">${escapeHtml(selName)} · ${Number(info.star_level || 0)}★</div>` +
          `<div class="q-badge-row">${renderQualityBadgeHtml(info.quality, Boolean(info.quality_revealed), { lit: Boolean(info.quality_revealed) })}</div>` +
        `</div>` +
        `<div style="font-size:12px;font-weight:800;display:flex;justify-content:space-between;"><span>祝福值保底（絕不碎魚）</span><span>${pity}% / 100%</span></div>` +
        `<div class="workshop-pity-track"><div class="workshop-pity-fill" style="width:${pity}%;"></div></div>` +
        fxBanner +
        detailHtml;

      if (workshopLastFx && workshopLastFx.triggerAnim) {
        const sparkColor = workshopLastFx.success ? "#F6C46D" : "#7DD3FC";
        const cnt = workshopLastFx.success ? 18 : 10;
        for (let i = 0; i < cnt; i++) {
          const sp = document.createElement("span");
          sp.className = "workshop-spark";
          const ang = (Math.PI * 2 * i) / cnt;
          const dist = 48 + Math.random() * 68;
          sp.style.background = sparkColor;
          sp.style.setProperty("--dx", `${Math.round(Math.cos(ang) * dist)}px`);
          sp.style.setProperty("--dy", `${Math.round(Math.sin(ang) * dist)}px`);
          stage.appendChild(sp);
        }
        workshopLastFx.triggerAnim = false;
      }

      stage.querySelector("#ws-mode-star").addEventListener("click", () => {
        workshopMode = "star";
        renderUpgradeWorkshop();
      });
      stage.querySelector("#ws-mode-qual").addEventListener("click", () => {
        workshopMode = "quality";
        renderUpgradeWorkshop();
      });
      stage.querySelectorAll(".ing-pill[data-item-id]").forEach((pill) => {
        const iid = pill.getAttribute("data-item-id");
        if (!iid) return;
        pill.addEventListener("pointerenter", () => showItemSourceTooltip(iid, pill, pill.getAttribute("data-have"), pill.getAttribute("data-need")));
        pill.addEventListener("pointerleave", () => hideItemSourceTooltip());
      });
      const doBtn = stage.querySelector("#ws-do-upgrade");
      if (doBtn) {
        doBtn.addEventListener("click", async () => {
          if (!hasPyWebView()) return;
          const res = await root.pywebview.api.upgrade_fish_workshop(selFish.uid, workshopMode);
          showToast((res && res.msg) || "");
          if (res && res.detail) {
            workshopLastFx = { success: Boolean(res.detail.success), msg: res.msg || "", triggerAnim: true };
            if (root.LuminaAudio && res.detail.success) root.LuminaAudio.playLevelUp();
          }
          if (res && res.snapshot) applySnapshot(res.snapshot);
        });
      }

      wrap.appendChild(list);
      wrap.appendChild(stage);
      drawerCustom.appendChild(wrap);
    }

    function renderCodex() {
      const st = snapshot.state;
      const allFish = cachedCatalogs.fish || [];
      const codex = st.codex_v2 || {};
      const starsMap = st.species_stars || {};
      const pills = Object.keys(PAVILION_LABELS).map((k) => ({
        value: k,
        label: PAVILION_LABELS[k]
      }));
      setToolbarContent(
        pills,
        codexFilter,
        (val) => {
          codexFilter = val;
          codexVisibleCount = 48;
          renderCodex();
        },
        {
          toggleLabel: "僅已收錄",
          toggleActive: codexOwnedOnly,
          onToggle: () => {
            codexOwnedOnly = !codexOwnedOnly;
            codexVisibleCount = 48;
            renderCodex();
          },
          searchValue: codexSearch,
          searchPlaceholder: "搜尋圖鑑...",
          onSearch: (txt) => {
            codexSearch = txt;
            codexVisibleCount = 48;
            renderCodexCards(allFish, codex, starsMap);
          }
        }
      );
      renderCodexCards(allFish, codex, starsMap);
    }

    function renderCodexCards(allFish, codexV2, starsMap) {
      let totalGot = 0;
      let totalAllCrown = 0;
      let totalCrownBadges = 0;
      for (const f of allFish) {
        const rec = codexV2[f.id];
        if (!rec) continue;
        const seen = Array.isArray(rec.seen_qualities) ? rec.seen_qualities : [];
        const crowned = Array.isArray(rec.crowned_qualities) ? rec.crowned_qualities : [];
        if (seen.length > 0 || crowned.length > 0) totalGot++;
        totalCrownBadges += crowned.length;
        if (crowned.length >= 5) totalAllCrown++;
      }

      drawerTitle.textContent = "深海魚類全圖鑑（養至皇冠點亮五階徽章）";
      drawerMeta.textContent = `發現 ${totalGot}/${allFish.length} · 皇冠徽章 ${totalCrownBadges} · 全冠制霸 ${totalAllCrown}`;

      const msList = (snapshot && snapshot.state && snapshot.state.codex_milestones) || [];
      const nextMs = msList.find((m) => m.ready) || msList.find((m) => !m.claimed);
      drawerCustom.innerHTML = "";
      if (nextMs) {
        drawerCustom.classList.remove("hidden");
        const bar = document.createElement("div");
        bar.className = "synergy-banner";
        bar.style.display = "flex";
        bar.style.justifyContent = "space-between";
        bar.style.alignItems = "center";
        bar.style.marginBottom = "8px";
        bar.innerHTML =
          `<span>圖鑑里程碑：${nextMs.discovered}/${nextMs.count} 種（獎勵 +${nextMs.reward_pearls} 珍珠 / +${nextMs.reward_essence} 晶粹 / +${nextMs.reward_exp} EXP）</span>` +
          (nextMs.ready
            ? `<button id="btn-claim-codex-ms" type="button" class="card-btn" style="min-height:24px;padding:3px 12px;margin-top:0;">領取獎勵</button>`
            : `<span style="color:var(--muted-text);font-size:10.5px;">進行中</span>`);
        const btn = bar.querySelector("#btn-claim-codex-ms");
        if (btn) {
          btn.addEventListener("click", async (ev) => {
            ev.stopPropagation();
            if (!hasPyWebView()) return;
            const res = await root.pywebview.api.claim_codex_milestone(nextMs.count);
            showToast((res && res.msg) || "");
            if (res && res.snapshot) applySnapshot(res.snapshot);
          });
        }
        drawerCustom.appendChild(bar);
      } else {
        drawerCustom.classList.add("hidden");
      }

      const kw = codexSearch.toLowerCase();
      const filtered = allFish.filter((f) => {
        const rec = codexV2[f.id] || {};
        const discovered = (rec.seen_qualities && rec.seen_qualities.length > 0) || (rec.crowned_qualities && rec.crowned_qualities.length > 0);
        if (codexOwnedOnly && !discovered) return false;
        if (codexFilter !== "all" && (f.pavilion || "base") !== codexFilter) return false;
        if (kw && !String(f.name || "").toLowerCase().includes(kw)) return false;
        return true;
      });
      const visible = filtered.slice(0, codexVisibleCount);
      drawerGrid.innerHTML = "";
      for (const f of visible) {
        const rec = codexV2[f.id] || {};
        const seenSet = new Set(rec.seen_qualities || []);
        const crownSet = new Set(rec.crowned_qualities || []);
        const discovered = seenSet.size > 0 || crownSet.size > 0;
        const stars = Number(starsMap[f.id] || 0);
        const pityPct = (Number(rec.pity_prism_bonus || 0) * 100).toFixed(1);
        const previewUrl = pixiApp.getPreviewUrl(f.id, "fish", f);
        const badgesHtml = QUALITY_ORDER.map((q) =>
          renderQualityBadgeHtml(q, true, {
            crowned: crownSet.has(q),
            seen: !crownSet.has(q) && seenSet.has(q)
          })
        ).join("");
        const card = document.createElement("div");
        card.className = `card${discovered ? "" : " locked"}`;
        const ecoCodex = renderEcologyTagHtml(f);
        card.innerHTML =
          `<div class="card-preview-box"><img class="card-preview" loading="lazy" decoding="async" src="${previewUrl}" alt="${escapeHtml(f.name)}" /></div>` +
          `<div class="card-title-row"><span class="card-title">${escapeHtml(discovered ? f.name : "未發現魚種")}</span><span style="display:inline-flex;align-items:center;gap:4px;">${ecoCodex}${stars > 0 ? `<span class="card-badge">圖鑑星 ×${stars}</span>` : ""}</span></div>` +
          `<div class="q-badge-row">${badgesHtml}</div>` +
          (crownSet.size >= 5 ? `<div class="q-all-crown-tag">全冠制霸</div>` : (Number(pityPct) > 0 ? `<div class="card-sub">虹霓保底 +${pityPct}%</div>` : ""));
        drawerGrid.appendChild(card);
      }

      if (filtered.length > visible.length) {
        const moreBtn = document.createElement("button");
        moreBtn.type = "button";
        moreBtn.className = "card-btn";
        moreBtn.style.gridColumn = "1 / -1";
        moreBtn.style.height = "34px";
        moreBtn.textContent = `載入更多圖鑑（${visible.length} / ${filtered.length}）`;
        moreBtn.addEventListener("click", (ev) => {
          ev.stopPropagation();
          codexVisibleCount += 48;
          renderCodexCards(allFish, codexV2, starsMap);
        });
        drawerGrid.appendChild(moreBtn);
      }
    }

    function renderTalents() {
      const st = snapshot.state;
      const talents = cachedCatalogs.talents || [];
      const branches = cachedCatalogs.talent_branches || {};
      const byId = {};
      for (const t of talents) byId[t.id] = t;
      const curRanks = st.talents || {};
      const pts = Number(st.talent_points || 0);
      const respecCost = Number(st.talent_respec_cost || 0);
      drawerTitle.textContent = "微光海潮星盤（28 節點原創療癒天賦樹）";
      drawerMeta.textContent = `可用星辰點數：${pts} · 拖曳平移／滾輪縮放`;
      drawerCustom.innerHTML = "";

      const getRank = (tid) => tid === "core_lumina" ? Math.max(1, Number(curRanks[tid] || 1)) : Math.max(0, Number(curRanks[tid] || 0));
      const prereqMet = (t) => {
        const reqs = Array.isArray(t.requires) ? t.requires : [];
        if (reqs.length === 0) return true;
        return t.requires_any ? reqs.some((r) => getRank(r) >= 1) : reqs.every((r) => getRank(r) >= 1);
      };

      if (!byId[starChartSelectedId] && talents.length > 0) {
        starChartSelectedId = "core_lumina";
      }

      const wrap = document.createElement("div");
      wrap.className = "starchart-wrap";

      const vp = document.createElement("div");
      vp.className = "starchart-viewport";

      if (uiAssetsMap.talent_chart_bg) {
        const bgImg = document.createElement("img");
        bgImg.className = "starchart-bg-img";
        bgImg.src = uiAssetsMap.talent_chart_bg;
        bgImg.alt = "";
        vp.appendChild(bgImg);
      }

      const ctrls = document.createElement("div");
      ctrls.className = "starchart-controls";
      ctrls.innerHTML =
        `<button id="sc-fullscreen-btn" type="button" class="starchart-ctrl-btn${starChartFullscreen ? " active" : ""}">${starChartFullscreen ? "縮小 (Esc)" : "全螢幕"}</button>` +
        `<button id="sc-zoom-in" type="button" class="starchart-ctrl-btn">+</button>` +
        `<button id="sc-zoom-out" type="button" class="starchart-ctrl-btn">-</button>` +
        `<button id="sc-reset-view" type="button" class="starchart-ctrl-btn">重置視角</button>`;
      vp.appendChild(ctrls);

      const svgNS = "http://www.w3.org/2000/svg";
      const svg = document.createElementNS(svgNS, "svg");
      svg.setAttribute("class", "starchart-svg");
      svg.setAttribute("viewBox", "0 0 1000 780");
      svg.setAttribute("preserveAspectRatio", "xMidYMid meet");

      const defs = document.createElementNS(svgNS, "defs");
      svg.appendChild(defs);

      const gRoot = document.createElementNS(svgNS, "g");
      const updateTransform = () => {
        gRoot.setAttribute("transform", `translate(${500 + starChartPanX}, ${380 + starChartPanY}) scale(${starChartZoom}) translate(-500, -380)`);
      };
      updateTransform();

      // Concentric pale-gold parchment compass rings (fallback backdrop)
      for (const r of [110, 210, 315]) {
        const c = document.createElementNS(svgNS, "circle");
        c.setAttribute("cx", "500");
        c.setAttribute("cy", "380");
        c.setAttribute("r", String(r));
        c.setAttribute("fill", "none");
        c.setAttribute("stroke", "rgba(246, 196, 109, 0.20)");
        c.setAttribute("stroke-width", "1.5");
        c.setAttribute("stroke-dasharray", r === 210 ? "6 6" : "none");
        gRoot.appendChild(c);
      }

      const dirLabels = [
        [500, 32, "北・星鍵洋流線", "#7DD3FC"],
        [905, 336, "東・豐饒潮汐線", "#FCD34D"],
        [500, 762, "南・琉璃星蘊線", "#C4B5FD"],
        [95, 336, "西・百寵共生線", "#6EE7B7"]
      ];
      for (const [lx, ly, txt, col] of dirLabels) {
        const tl = document.createElementNS(svgNS, "text");
        tl.setAttribute("x", String(lx));
        tl.setAttribute("y", String(ly));
        tl.setAttribute("text-anchor", "middle");
        tl.setAttribute("fill", col);
        tl.setAttribute("font-size", "16");
        tl.setAttribute("font-weight", "800");
        tl.textContent = txt;
        gRoot.appendChild(tl);
      }

      // Constellation connecting lines
      for (const t of talents) {
        const reqs = Array.isArray(t.requires) ? t.requires : [];
        for (const reqId of reqs) {
          const p = byId[reqId];
          if (!p) continue;
          const activeLine = getRank(reqId) >= 1 && getRank(t.id) >= 1;
          const readyLine = getRank(reqId) >= 1 && getRank(t.id) === 0;
          const line = document.createElementNS(svgNS, "line");
          line.setAttribute("x1", String(p.x));
          line.setAttribute("y1", String(p.y));
          line.setAttribute("x2", String(t.x));
          line.setAttribute("y2", String(t.y));
          line.setAttribute("stroke", activeLine ? "#F6C46D" : (readyLine ? "rgba(246, 196, 109, 0.56)" : "rgba(120, 152, 204, 0.34)"));
          line.setAttribute("stroke-width", activeLine ? "3.8" : "2.2");
          line.setAttribute("stroke-linecap", "round");
          gRoot.appendChild(line);
        }
      }

      // 28 interactive nodes
      for (const t of talents) {
        const rank = getRank(t.id);
        const maxRank = Number(t.max_rank || 1);
        const isCore = t.id === "core_lumina";
        const isKey = Boolean(t.is_keystone);
        const met = prereqMet(t);
        const isUnlocked = rank >= 1;
        const isUnlockable = !isUnlocked && met && pts > 0;
        const isSelected = t.id === starChartSelectedId;
        const bMeta = branches[t.branch] || { color: "#F6C46D" };
        const radius = isCore ? 32 : (isKey ? 30 : 21);

        const g = document.createElementNS(svgNS, "g");
        g.setAttribute("class", `starchart-node ${isUnlocked ? "state-unlocked" : (isUnlockable ? "state-unlockable" : "state-locked")}`);
        g.setAttribute("data-talent-id", t.id);

        if (isSelected) {
          const selRing = document.createElementNS(svgNS, "circle");
          selRing.setAttribute("cx", String(t.x));
          selRing.setAttribute("cy", String(t.y));
          selRing.setAttribute("r", String(radius + 8));
          selRing.setAttribute("fill", "none");
          selRing.setAttribute("stroke", "#FFF4C2");
          selRing.setAttribute("stroke-width", "2.6");
          selRing.setAttribute("stroke-dasharray", "5 4");
          g.appendChild(selRing);
        }

        const ring = document.createElementNS(svgNS, "circle");
        ring.setAttribute("class", "sc-node-ring");
        ring.setAttribute("cx", String(t.x));
        ring.setAttribute("cy", String(t.y));
        ring.setAttribute("r", String(radius));
        ring.setAttribute("fill", isUnlocked ? "#FDF7EC" : (met ? "#EFE7D8" : "#243B55"));
        ring.setAttribute("stroke", isUnlocked ? "#F6C46D" : (isUnlockable ? "#FFE49A" : (met ? bMeta.color : "#4A6184")));
        ring.setAttribute("stroke-width", isCore || isKey ? "3.8" : "2.6");
        g.appendChild(ring);

        const iconKey = t.icon || `talent_${t.id}`;
        if (uiAssetsMap[iconKey]) {
          const clipId = `sc-clip-${t.id}`;
          const cp = document.createElementNS(svgNS, "clipPath");
          cp.setAttribute("id", clipId);
          const cc = document.createElementNS(svgNS, "circle");
          cc.setAttribute("cx", String(t.x));
          cc.setAttribute("cy", String(t.y));
          cc.setAttribute("r", String(radius - 3));
          cp.appendChild(cc);
          defs.appendChild(cp);

          const im = document.createElementNS(svgNS, "image");
          im.setAttribute("href", uiAssetsMap[iconKey]);
          im.setAttribute("x", String(t.x - radius + 3));
          im.setAttribute("y", String(t.y - radius + 3));
          im.setAttribute("width", String((radius - 3) * 2));
          im.setAttribute("height", String((radius - 3) * 2));
          im.setAttribute("preserveAspectRatio", "xMidYMid slice");
          im.setAttribute("clip-path", `url(#${clipId})`);
          g.appendChild(im);
        } else {
          // Clean minimal branch glyph fallback (zero plain dots)
          const glyphColor = isUnlocked ? bMeta.color : (isUnlockable ? "#FDE68A" : "#8AA6CE");
          const glyph = document.createElementNS(svgNS, "path");
          if (t.branch === "north") {
            glyph.setAttribute("d", `M${t.x - 8} ${t.y + 3} Q${t.x - 2} ${t.y - 7} ${t.x + 2} ${t.y} T${t.x + 8} ${t.y - 4}`);
          } else if (t.branch === "east") {
            glyph.setAttribute("d", `M${t.x} ${t.y - 8} L${t.x + 7} ${t.y} L${t.x} ${t.y + 8} L${t.x - 7} ${t.y} Z`);
          } else if (t.branch === "south") {
            glyph.setAttribute("d", `M${t.x} ${t.y - 8} L${t.x + 2.5} ${t.y - 2.5} L${t.x + 8} ${t.y} L${t.x + 2.5} ${t.y + 2.5} L${t.x} ${t.y + 8} L${t.x - 2.5} ${t.y + 2.5} L${t.x - 8} ${t.y} L${t.x - 2.5} ${t.y - 2.5} Z`);
          } else {
            glyph.setAttribute("d", `M${t.x - 7} ${t.y + 2} C${t.x - 7} ${t.y - 7} ${t.x + 7} ${t.y - 7} ${t.x + 7} ${t.y + 2} Q${t.x} ${t.y + 8} ${t.x - 7} ${t.y + 2} Z`);
          }
          glyph.setAttribute("fill", t.branch === "north" ? "none" : glyphColor);
          glyph.setAttribute("stroke", glyphColor);
          glyph.setAttribute("stroke-width", t.branch === "north" ? "2.6" : "1.2");
          glyph.setAttribute("stroke-linecap", "round");
          glyph.setAttribute("stroke-linejoin", "round");
          g.appendChild(glyph);
        }

        const nameTxt = document.createElementNS(svgNS, "text");
        nameTxt.setAttribute("x", String(t.x));
        nameTxt.setAttribute("y", String(t.y + radius + 15));
        nameTxt.setAttribute("text-anchor", "middle");
        nameTxt.setAttribute("fill", isUnlocked ? "#FFF6D6" : "#CBD5E1");
        nameTxt.setAttribute("font-size", isKey || isCore ? "13" : "11");
        nameTxt.setAttribute("font-weight", isKey || isCore ? "800" : "700");
        nameTxt.textContent = `${t.name} ${rank}/${maxRank}`;
        g.appendChild(nameTxt);

        g.addEventListener("click", (ev) => {
          ev.stopPropagation();
          starChartSelectedId = t.id;
          renderTalents();
        });
        gRoot.appendChild(g);
      }

      svg.appendChild(gRoot);
      vp.appendChild(svg);

      // Pan & zoom controls (native DOM + wheel)
      vp.addEventListener("pointerdown", (ev) => {
        if (ev.target.closest(".starchart-node") || ev.target.closest(".starchart-ctrl-btn")) return;
        starChartDragging = true;
        starChartDragStartX = ev.clientX;
        starChartDragStartY = ev.clientY;
        starChartPanOriginX = starChartPanX;
        starChartPanOriginY = starChartPanY;
      });
      vp.addEventListener("pointermove", (ev) => {
        if (!starChartDragging) return;
        starChartPanX = Math.max(-360, Math.min(360, starChartPanOriginX + (ev.clientX - starChartDragStartX)));
        starChartPanY = Math.max(-280, Math.min(280, starChartPanOriginY + (ev.clientY - starChartDragStartY)));
        updateTransform();
      });
      const stopScDrag = () => { starChartDragging = false; };
      vp.addEventListener("pointerup", stopScDrag);
      vp.addEventListener("pointerleave", stopScDrag);
      vp.addEventListener("wheel", (ev) => {
        ev.preventDefault();
        const delta = ev.deltaY < 0 ? 0.14 : -0.14;
        starChartZoom = Math.max(0.6, Math.min(1.8, Number((starChartZoom + delta).toFixed(2))));
        updateTransform();
      }, { passive: false });

      ctrls.querySelector("#sc-fullscreen-btn").addEventListener("click", (ev) => {
        ev.stopPropagation();
        setStarChartFullscreen(!starChartFullscreen);
        renderTalents();
      });
      ctrls.querySelector("#sc-zoom-in").addEventListener("click", (ev) => {
        ev.stopPropagation();
        starChartZoom = Math.min(1.8, Number((starChartZoom + 0.18).toFixed(2)));
        updateTransform();
      });
      ctrls.querySelector("#sc-zoom-out").addEventListener("click", (ev) => {
        ev.stopPropagation();
        starChartZoom = Math.max(0.6, Number((starChartZoom - 0.18).toFixed(2)));
        updateTransform();
      });
      ctrls.querySelector("#sc-reset-view").addEventListener("click", (ev) => {
        ev.stopPropagation();
        starChartZoom = 1.0;
        starChartPanX = 0;
        starChartPanY = 0;
        updateTransform();
      });

      // Right detail sidebar
      const sel = byId[starChartSelectedId] || talents[0];
      const side = document.createElement("div");
      side.className = "starchart-side";
      if (sel) {
        const sRank = getRank(sel.id);
        const sMax = Number(sel.max_rank || 1);
        const sMet = prereqMet(sel);
        const sCan = !sel.free_core && sRank < sMax && sMet && pts >= 1;
        const bName = (branches[sel.branch] && branches[sel.branch].name) || sel.branch;
        side.innerHTML =
          `<div class="starchart-points-box"><span>剩餘星辰點數</span><span class="starchart-pts-val">${pts}</span></div>` +
          `<div class="starchart-node-branch">${escapeHtml(bName)}${sel.is_keystone ? " · 大天賦" : ""}</div>` +
          `<div class="starchart-node-title">${escapeHtml(sel.name)}</div>` +
          `<div style="font-size:12px;font-weight:800;color:#8C6239;">目前階級：Lv.${sRank} / ${sMax}</div>` +
          `<div class="starchart-node-desc">${escapeHtml(sel.desc)}</div>` +
          `<button id="sc-upgrade-btn" type="button" class="card-btn" ${sCan ? "" : "disabled"}>${sel.free_core ? "初始免費啟動" : (sRank >= sMax ? "已達最高階" : (!sMet ? "需先點亮前置節點" : (pts < 1 ? "星辰點數不足" : "點亮節點 (-1 星辰點)")))}</button>` +
          `<div style="flex:1;"></div>` +
          `<button id="sc-respec-btn" type="button" class="card-btn secondary" ${respecCost > 0 ? "" : "disabled"}>${respecCost > 0 ? `星辰重置洗點（${respecCost.toLocaleString()} 海貝）` : "尚未投入星辰點數"}</button>`;
        const upBtn = side.querySelector("#sc-upgrade-btn");
        if (upBtn && sCan) {
          upBtn.addEventListener("click", async () => {
            if (!hasPyWebView()) return;
            const res = await root.pywebview.api.upgrade_talent(sel.id);
            showToast((res && res.msg) || "");
            if (res && res.ok && root.LuminaAudio) root.LuminaAudio.playLevelUp();
            if (res && res.snapshot) applySnapshot(res.snapshot);
          });
        }
        const rsBtn = side.querySelector("#sc-respec-btn");
        if (rsBtn && respecCost > 0) {
          rsBtn.addEventListener("click", async () => {
            if (!hasPyWebView()) return;
            const res = await root.pywebview.api.respec_talents();
            showToast((res && res.msg) || "");
            if (res && res.snapshot) applySnapshot(res.snapshot);
          });
        }
      }

      wrap.appendChild(vp);
      wrap.appendChild(side);
      drawerCustom.appendChild(wrap);
    }

    function renderStats() {
      const st = snapshot.state;
      const s = st.stats || {};
      const bd = st.value_breakdown || {};
      const ms = st.daily_milestones || {};
      drawerTitle.textContent = "工作陪伴統計儀表板";
      drawerMeta.textContent = `版本 v${escapeHtml(st.app_version || appInfoCache.version)}`;
      drawerCustom.innerHTML = "";

      const kpi = document.createElement("div");
      kpi.className = "stats-grid";
      const kpis = [
        ["今日敲擊", s.daily_keys || 0],
        ["累計敲擊", s.total_keys || 0],
        ["今日點擊", s.daily_clicks || 0],
        ["累計點擊", s.total_clicks || 0],
        ["最高連擊", s.best_combo || 0],
        ["Fever 次數", s.fever_count || 0],
        ["海豚寶箱", s.pomodoro_count || 0],
        ["產值倍率", `×${st.value_mult || 1.0}`]
      ];
      kpi.innerHTML = kpis
        .map(([l, v]) => `<div class="stat-kpi"><span class="stat-kpi-label">${escapeHtml(l)}</span><span class="stat-kpi-val">${escapeHtml(v)}</span></div>`)
        .join("");
      drawerCustom.appendChild(kpi);

      // 7-Day Activity Inline SVG Bar Chart
      const histMap = new Map();
      for (const row of s.daily_history || []) {
        if (row && row.date) histMap.set(row.date, row);
      }
      const days7 = [];
      const nowD = new Date();
      for (let i = 6; i >= 0; i--) {
        const d = new Date(nowD.getFullYear(), nowD.getMonth(), nowD.getDate() - i);
        const key = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
        const row = histMap.get(key) || { keys: 0, clicks: 0, pomodoros: 0 };
        days7.push({ label: `${d.getMonth() + 1}/${d.getDate()}`, keys: Number(row.keys || 0) });
      }
      const maxK = Math.max(10, ...days7.map((d) => d.keys));
      const chartCard = document.createElement("div");
      chartCard.className = "chart-card";
      const bars = days7
        .map((d, i) => {
          const x = 18 + i * 64;
          const bh = Math.max(4, Math.round((d.keys / maxK) * 64));
          const y = 84 - bh;
          return (
            `<rect x="${x}" y="${y}" width="34" height="${bh}" rx="6" fill="url(#luminaBarGrad)" opacity="${d.keys > 0 ? "0.95" : "0.28"}"/>` +
            `<text x="${x + 17}" y="${y - 4}" text-anchor="middle" fill="#A4540A" font-size="10" font-weight="800">${d.keys}</text>` +
            `<text x="${x + 17}" y="102" text-anchor="middle" fill="#346B86" font-size="10" font-weight="700">${escapeHtml(d.label)}</text>`
          );
        })
        .join("");
      chartCard.innerHTML =
        `<div class="section-title-row"><span>近 7 日陪伴敲擊趨勢</span><span>最高 ${maxK} 鍵</span></div>` +
        `<svg class="chart-svg" viewBox="0 0 468 110" aria-label="近7日敲擊趨勢">` +
          `<defs><linearGradient id="luminaBarGrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#FFB638"/><stop offset="100%" stop-color="#24C8C4"/></linearGradient></defs>` +
          bars +
        `</svg>`;
      drawerCustom.appendChild(chartCard);

      const bdTitle = document.createElement("div");
      bdTitle.className = "section-title-row";
      bdTitle.innerHTML = "<span>目前產值倍率拆解</span><span>基礎 ×1.00</span>";
      drawerCustom.appendChild(bdTitle);

      const bdWrap = document.createElement("div");
      bdWrap.className = "breakdown-grid";
      const parts = [
        ["水質", bd.water || 0],
        ["美感", bd.beauty || 0],
        ["水箱環境", bd.tank || 0],
        ["套裝共鳴", bd.sets || 0],
        ["全域天賦", bd.talent || 0],
        ["超越階級", bd.transcendence || 0],
        ["夥伴光環", bd.pets || 0]
      ];
      bdWrap.innerHTML = parts
        .map(([k, v]) => `<span class="breakdown-pill">${k}：+${Math.round(v * 100)}%</span>`)
        .join("");
      drawerCustom.appendChild(bdWrap);

      const msTitle = document.createElement("div");
      msTitle.className = "section-title-row";
      msTitle.innerHTML = "<span>今日陪伴里程碑</span><span>每日重置</span>";
      drawerCustom.appendChild(msTitle);

      const msList = document.createElement("div");
      msList.className = "milestone-list";
      const rows = [
        ["combo30", "達成 30 連擊（獎勵 +120 海貝）"],
        ["fever", "觸發 Fever 黃金飼料雨（獎勵 +240 海貝）"],
        ["pomodoro", "觸發海豚領航員寶箱（獎勵 +360 海貝）"]
      ];
      msList.innerHTML = rows
        .map(([key, label]) => `<div class="milestone-row${ms[key] ? " done" : ""}"><span>${escapeHtml(label)}</span><strong>${ms[key] ? "已達成" : "進行中"}</strong></div>`)
        .join("");
      drawerCustom.appendChild(msList);

      const achs = st.achievements || [];
      const claimedCnt = achs.filter((a) => a.claimed).length;
      const achTitle = document.createElement("div");
      achTitle.className = "section-title-row";
      achTitle.innerHTML = `<span>深海成就徽章</span><span>已達成 ${claimedCnt}/${achs.length}</span>`;
      drawerCustom.appendChild(achTitle);

      const achGrid = document.createElement("div");
      achGrid.className = "ach-grid";
      for (const a of achs) {
        const pct = Math.min(100, (Number(a.current || 0) / Math.max(1, Number(a.target || 1))) * 100);
        const card = document.createElement("div");
        card.className = `ach-card${a.claimed ? " claimed" : (a.ready ? " ready" : "")}`;
        card.innerHTML =
          `<div class="card-title-row"><span class="card-title">${escapeHtml(a.name)}</span><span class="card-badge">${a.current}/${a.target}</span></div>` +
          `<div class="card-sub" style="min-height:0;">${escapeHtml(a.desc)}<br>+${a.reward_pearls} 珍珠 / +${a.reward_essence} 晶粹</div>` +
          `<div class="ach-bar-track"><div class="ach-bar-fill" style="width:${pct.toFixed(1)}%;"></div></div>` +
          (a.ready
            ? `<button type="button" class="card-btn" style="min-height:24px;margin-top:0;">領取獎勵</button>`
            : `<button type="button" class="card-btn${a.claimed ? " equipped" : ""}" style="min-height:24px;margin-top:0;" disabled>${a.claimed ? "已領取" : "進行中"}</button>`);
        if (a.ready) {
          card.querySelector(".card-btn").addEventListener("click", async (ev) => {
            ev.stopPropagation();
            if (!hasPyWebView()) return;
            const res = await root.pywebview.api.claim_achievement(a.id);
            showToast((res && res.msg) || "");
            if (res && res.ok && root.LuminaAudio) root.LuminaAudio.playLevelUp();
            if (res && res.snapshot) applySnapshot(res.snapshot);
          });
        }
        achGrid.appendChild(card);
      }
      drawerCustom.appendChild(achGrid);
    }

    function renderSettingsPanel() {
      const s = (snapshot && snapshot.state && snapshot.state.settings) || {};
      const curLimit = s.display_fish_limit || 30;
      const daylight = s.daylight_mode || "auto";
      const season = s.season_mode || "auto";
      const rotateMin = Number(s.auto_rotate_min || 0);
      const targetFps = (s.target_fps === 24 || s.target_fps === 30 || s.target_fps === 60) ? s.target_fps : 60;
      const lowPowerOn = Boolean(s.low_power_mode);
      const typingFxOn = s.typing_fx_enabled !== false;
      const comboHudOn = s.combo_hud_enabled !== false;
      const startupOn = Boolean(appInfoCache.startup_enabled);
      const presets = [15, 30, 60, 100, 150];

      settingsPanel.innerHTML =
        '<div class="setting-row">' +
          `<div class="setting-head"><span>水族箱顯示魚群數量</span><span id="set-fish-limit-label" class="info-hl">${curLimit} 隻</span></div>` +
          '<div class="setting-controls">' +
            `<input id="set-fish-limit-range" type="range" min="15" max="150" step="1" value="${curLimit}" />` +
            `<input id="set-fish-limit-num" type="number" min="15" max="150" step="1" value="${curLimit}" />` +
          "</div>" +
          `<div class="preset-row">${presets.map((p) => `<button type="button" class="preset-btn${p === curLimit ? " active" : ""}" data-preset="${p}">${p} 隻</button>`).join("")}</div>` +
          '<div class="setting-desc">畫面同時顯示魚隻上限（15–150）；持有魚超過上限時自動由左右邊緣自由輪替。超過 45 隻自動啟用魚身網格隔幀降載。</div>' +
        "</div>" +

        '<div class="setting-row">' +
          '<div class="setting-head"><span>畫質幀率與效能模式</span><span style="font-size:11px;color:var(--aqua-soft);">遮擋時自動降為 5 FPS</span></div>' +
          '<div class="preset-row" data-group="target-fps">' +
            [[60, "60 FPS"], [30, "30 FPS"], [24, "節能 24 FPS"]]
              .map(([v, l]) => `<button type="button" class="preset-btn${targetFps === v ? " active" : ""}" data-val="${v}">${l}</button>`).join("") +
          "</div>" +
          '<div class="setting-btn-row" style="margin-top:8px;">' +
            `<button id="btn-low-power-toggle" type="button" class="card-btn${lowPowerOn ? " equipped" : ""}">${lowPowerOn ? "省電效能模式：開啟" : "省電效能模式：關閉"}</button>` +
            `<button id="btn-typing-fx-toggle" type="button" class="card-btn${typingFxOn ? " equipped" : ""}">${typingFxOn ? "打字微光特效：開啟" : "打字微光特效：關閉"}</button>` +
            `<button id="btn-combo-hud-toggle" type="button" class="card-btn${comboHudOn ? " equipped" : ""}">${comboHudOn ? "桌面連擊浮標：開啟" : "桌面連擊浮標：關閉"}</button>` +
          "</div>" +
          '<div class="setting-desc">省電模式會關閉焦散光網與景深視差、降低漂浮粒子與氣泡上限，並啟用魚身網格隔幀更新。</div>' +
        "</div>" +

        '<div class="setting-row">' +
          '<div class="setting-head"><span>晝夜光影循環</span></div>' +
          '<div class="preset-row" data-group="daylight">' +
            [["auto", "自動晝夜"], ["day", "永晝晨光"], ["night", "微光深夜"]]
              .map(([v, l]) => `<button type="button" class="preset-btn${daylight === v ? " active" : ""}" data-val="${v}">${l}</button>`).join("") +
          "</div>" +
          '<div class="setting-head" style="margin-top:6px;"><span>四季環境粒子</span></div>' +
          '<div class="preset-row" data-group="season">' +
            [["auto", "自動四季"], ["spring", "春櫻"], ["summer", "盛夏"], ["autumn", "秋楓"], ["winter", "冬雪"]]
              .map(([v, l]) => `<button type="button" class="preset-btn${season === v ? " active" : ""}" data-val="${v}">${l}</button>`).join("") +
          "</div>" +
          '<div class="setting-head" style="margin-top:6px;"><span>自動輪播水箱</span></div>' +
          '<div class="preset-row" data-group="rotate">' +
            [[0, "關閉"], [15, "15 分鐘"], [30, "30 分鐘"], [60, "60 分鐘"], [120, "120 分鐘"]]
              .map(([v, l]) => `<button type="button" class="preset-btn${rotateMin === v ? " active" : ""}" data-val="${v}">${l}</button>`).join("") +
          "</div>" +
          '<div class="setting-btn-row" style="margin-top:8px;">' +
            `<button id="btn-roaming-toggle" type="button" class="card-btn${s.open_ocean_roaming !== false ? " equipped" : ""}">${s.open_ocean_roaming !== false ? "開放海域巡遊：開啟" : "開放海域巡遊：關閉"}</button>` +
            `<button id="btn-parallax-toggle" type="button" class="card-btn${s.parallax_enabled !== false ? " equipped" : ""}">${s.parallax_enabled !== false ? "景深微視差：開啟" : "景深微視差：關閉"}</button>` +
            `<button id="btn-clock-toggle" type="button" class="card-btn${s.desktop_clock ? " equipped" : ""}">${s.desktop_clock ? "桌面微光時鐘：開啟" : "桌面微光時鐘：關閉"}</button>` +
            `<button id="btn-sound-toggle" type="button" class="card-btn${s.sound_enabled ? " equipped" : ""}">${s.sound_enabled ? "柔和互動音效：開啟" : "柔和互動音效：靜音"}</button>` +
          "</div>" +
        "</div>" +

        '<div class="setting-row">' +
          `<div class="setting-head"><span>系統整合與更新</span><span style="font-size:11px;color:var(--aqua-soft);">v${escapeHtml(appInfoCache.version || "5.0.0")}</span></div>` +
          '<div class="setting-btn-row">' +
            `<button id="btn-startup-toggle" type="button" class="card-btn${startupOn ? " equipped" : ""}">${startupOn ? "開機自啟：開啟" : "開機自啟：關閉"}</button>` +
            '<button id="btn-manual-save" type="button" class="card-btn">立即存檔</button>' +
            '<button id="btn-backup-appdata" type="button" class="card-btn secondary">備份至 AppData</button>' +
            '<button id="btn-open-snapshots" type="button" class="card-btn secondary">截圖資料夾</button>' +
            '<button id="btn-open-backups" type="button" class="card-btn secondary">備份資料夾</button>' +
            '<button id="btn-export-diag" type="button" class="card-btn secondary">匯出診斷報告</button>' +
            '<button id="btn-check-updates" type="button" class="card-btn secondary">檢查更新</button>' +
            '<button id="btn-apply-update" type="button" class="card-btn hidden">立即安全更新</button>' +
          "</div>" +
          `<div id="update-status-line" class="setting-desc">${escapeHtml(updateStatusText || "每 60 秒自動存檔・每 5 分鐘精簡備份（跨日後每日留 6 份間隔 4 小時，上限 30 天）。")}</div>` +
        "</div>" +

        '<div class="setting-row">' +
          '<div class="setting-head"><span>操作與鍵鼠連動速查表</span><span style="font-size:11px;color:var(--aqua-soft);">隱私僅記錄事件頻率</span></div>' +
          '<div class="shortcut-table">' +
            [
              ["Alt+H", "切換桌布穿透／互動模式"],
              ["30 / 100 Combo", "自動投餵／黃金飼料雨 Fever"],
              ["Enter", "終結技推進最接近產出魚隻"],
              ["Backspace", "淨化能量與擦除缸壁青苔"],
              ["Ctrl+C/V/S", "高權重互動與煉金寵物觸發"],
              ["Alt+Tab", "時光龜加速與跨水箱代收"],
              ["滾輪", "每 5 格觸發深海洋流加速"],
              ["雙擊魚隻", "互動模式魚兒旋轉慶祝"],
              ["點擊寵物", "互動／施放寵物主動技能"],
              ["Esc", "互動模式關閉檔案卡或抽屜"],
              ["Tab", "互動模式快速切換已解鎖水箱"],
              ["1–0 / C / P", "快切 10 分頁／一鍵收成／拍照"],
            ].map(([k, desc]) => `<div class="shortcut-row"><span class="shortcut-key">${k}</span><span>${desc}</span></div>`).join("") +
          "</div>" +
        "</div>" +

        '<div class="setting-row qa-section">' +
          '<div class="setting-head"><span>常見問題 Q&amp;A</span><span style="font-size:11px;color:var(--aqua-soft);">點擊題目展開／折疊</span></div>' +
          '<div class="qa-list">' +
            FAQ_ITEMS.map((item, idx) =>
              `<div class="qa-item${idx === 0 ? " open" : ""}">` +
                `<button type="button" class="qa-q" aria-expanded="${idx === 0 ? "true" : "false"}">` +
                  `<span>${escapeHtml(item.q)}</span>${FAQ_CHEVRON_SVG}` +
                `</button>` +
                `<div class="qa-a">${item.a}</div>` +
              `</div>`
            ).join("") +
          "</div>" +
        "</div>";

      settingsPanel.querySelectorAll(".qa-q").forEach((btn) => {
        btn.addEventListener("click", (ev) => {
          ev.stopPropagation();
          const item = btn.closest(".qa-item");
          if (!item) return;
          const isOpen = item.classList.toggle("open");
          btn.setAttribute("aria-expanded", isOpen ? "true" : "false");
        });
      });

      const rangeEl = document.getElementById("set-fish-limit-range");
      const numEl = document.getElementById("set-fish-limit-num");
      const labelEl = document.getElementById("set-fish-limit-label");
      const presetBtns = Array.from(settingsPanel.querySelectorAll("[data-preset]"));

      const patchSettings = async (patch) => {
        if (!hasPyWebView()) return;
        const res = await root.pywebview.api.update_settings(patch);
        if (res && res.snapshot) applySnapshot(res.snapshot);
      };

      const applyLimit = (rawVal, immediateSave) => {
        const val = Math.max(15, Math.min(150, Math.round(Number(rawVal) || 30)));
        rangeEl.value = String(val);
        numEl.value = String(val);
        labelEl.textContent = `${val} 隻`;
        presetBtns.forEach((b) => b.classList.toggle("active", Number(b.getAttribute("data-preset")) === val));
        pixiApp.setDisplayFishLimit(val);
        if (snapshot && snapshot.state) {
          snapshot.state.settings = Object.assign({}, snapshot.state.settings || {}, { display_fish_limit: val });
        }
        if (settingsSaveTimer) clearTimeout(settingsSaveTimer);
        if (immediateSave) patchSettings({ display_fish_limit: val });
        else settingsSaveTimer = setTimeout(() => patchSettings({ display_fish_limit: val }), 260);
      };

      rangeEl.addEventListener("input", () => applyLimit(rangeEl.value, false));
      numEl.addEventListener("change", () => applyLimit(numEl.value, true));
      presetBtns.forEach((b) => b.addEventListener("click", () => applyLimit(b.getAttribute("data-preset"), true)));

      settingsPanel.querySelectorAll('[data-group="target-fps"] button').forEach((btn) => {
        btn.addEventListener("click", async () => {
          const val = Number(btn.getAttribute("data-val") || 60);
          if (pixiApp.setTargetFps) pixiApp.setTargetFps(val);
          await patchSettings({ target_fps: val });
          renderSettingsPanel();
          showToast(`畫質幀率已切換為 ${val === 24 ? "節能 24 FPS" : `${val} FPS`}`);
        });
      });
      document.getElementById("btn-low-power-toggle").addEventListener("click", async () => {
        const cur = Boolean(snapshot && snapshot.state && snapshot.state.settings && snapshot.state.settings.low_power_mode);
        const nextVal = !cur;
        if (pixiApp.setLowPowerMode) pixiApp.setLowPowerMode(nextVal);
        await patchSettings({ low_power_mode: nextVal });
        renderSettingsPanel();
        showToast(nextVal ? "省電效能模式：已開啟" : "省電效能模式：已關閉");
      });
      document.getElementById("btn-typing-fx-toggle").addEventListener("click", async () => {
        const cur = !(snapshot && snapshot.state && snapshot.state.settings && snapshot.state.settings.typing_fx_enabled === false);
        const nextVal = !cur;
        pixiApp.typingFxEnabled = nextVal;
        await patchSettings({ typing_fx_enabled: nextVal });
        renderSettingsPanel();
        showToast(nextVal ? "打字微光特效：已開啟" : "打字微光特效：已關閉");
      });
      document.getElementById("btn-combo-hud-toggle").addEventListener("click", async () => {
        const cur = !(snapshot && snapshot.state && snapshot.state.settings && snapshot.state.settings.combo_hud_enabled === false);
        const nextVal = !cur;
        comboHudEnabled = nextVal;
        if (!nextVal) hideDesktopComboImmediate();
        await patchSettings({ combo_hud_enabled: nextVal });
        renderSettingsPanel();
        showToast(nextVal ? "桌面連擊浮標：已開啟" : "桌面連擊浮標：已關閉");
      });

      settingsPanel.querySelectorAll('[data-group="daylight"] button').forEach((btn) => {
        btn.addEventListener("click", async () => {
          const val = btn.getAttribute("data-val");
          await patchSettings({ daylight_mode: val });
          renderSettingsPanel();
        });
      });
      settingsPanel.querySelectorAll('[data-group="season"] button').forEach((btn) => {
        btn.addEventListener("click", async () => {
          const val = btn.getAttribute("data-val");
          await patchSettings({ season_mode: val });
          renderSettingsPanel();
        });
      });
      settingsPanel.querySelectorAll('[data-group="rotate"] button').forEach((btn) => {
        btn.addEventListener("click", async () => {
          const val = Number(btn.getAttribute("data-val") || 0);
          await patchSettings({ auto_rotate_min: val });
          renderSettingsPanel();
          showToast(val > 0 ? `已設定每 ${val} 分鐘輪播水箱` : "已關閉自動輪播");
        });
      });

      document.getElementById("btn-roaming-toggle").addEventListener("click", async () => {
        const cur = !(snapshot && snapshot.state && snapshot.state.settings && snapshot.state.settings.open_ocean_roaming === false);
        await patchSettings({ open_ocean_roaming: !cur });
        renderSettingsPanel();
        showToast(!cur ? "已開啟開放海域巡遊" : "已關閉開放海域巡遊");
      });
      document.getElementById("btn-parallax-toggle").addEventListener("click", async () => {
        const cur = !(snapshot && snapshot.state && snapshot.state.settings && snapshot.state.settings.parallax_enabled === false);
        await patchSettings({ parallax_enabled: !cur });
        renderSettingsPanel();
        showToast(!cur ? "已開啟景深微視差" : "已關閉景深微視差");
      });
      document.getElementById("btn-clock-toggle").addEventListener("click", async () => {
        const cur = Boolean(snapshot && snapshot.state && snapshot.state.settings && snapshot.state.settings.desktop_clock);
        await patchSettings({ desktop_clock: !cur });
        if (desktopClock) desktopClock.classList.toggle("hidden", cur);
        renderSettingsPanel();
        showToast(!cur ? "已開啟桌面微光時鐘" : "已隱藏桌面時鐘");
      });
      document.getElementById("btn-sound-toggle").addEventListener("click", async () => {
        const cur = Boolean(snapshot && snapshot.state && snapshot.state.settings && snapshot.state.settings.sound_enabled);
        await patchSettings({ sound_enabled: !cur });
        if (root.LuminaAudio) {
          root.LuminaAudio.setEnabled(!cur);
          if (!cur) root.LuminaAudio.playClick();
        }
        renderSettingsPanel();
        showToast(!cur ? "已開啟柔和互動音效" : "已靜音");
      });

      document.getElementById("btn-startup-toggle").addEventListener("click", async () => {
        if (!hasPyWebView()) return;
        const res = await root.pywebview.api.set_startup_enabled(!appInfoCache.startup_enabled);
        if (res) {
          appInfoCache.startup_enabled = Boolean(res.startup_enabled);
          showToast(res.msg || "");
          if (res.snapshot) applySnapshot(res.snapshot);
          renderSettingsPanel();
        }
      });
      document.getElementById("btn-manual-save").addEventListener("click", async () => {
        if (!hasPyWebView()) return;
        const res = await root.pywebview.api.save_now();
        showToast((res && res.msg) || "已儲存進度！");
      });
      document.getElementById("btn-backup-appdata").addEventListener("click", async () => {
        if (!hasPyWebView()) return;
        const res = await root.pywebview.api.backup_save_now();
        showToast((res && res.msg) || "備份完成");
      });
      document.getElementById("btn-open-snapshots").addEventListener("click", async () => {
        if (!hasPyWebView()) return;
        const res = await root.pywebview.api.open_snapshots_folder();
        showToast((res && res.msg) || "");
      });
      document.getElementById("btn-open-backups").addEventListener("click", async () => {
        if (!hasPyWebView()) return;
        const res = await root.pywebview.api.open_backups_folder();
        showToast((res && res.msg) || "");
      });
      document.getElementById("btn-export-diag").addEventListener("click", async () => {
        if (!hasPyWebView()) return;
        const line = document.getElementById("update-status-line");
        if (line) line.textContent = "正在產生系統診斷報告...";
        const res = await root.pywebview.api.export_diagnostics_report();
        const msg = (res && res.msg) || "匯出完成";
        if (line) line.textContent = msg;
        showToast(msg);
      });
      document.getElementById("btn-check-updates").addEventListener("click", async () => {
        if (!hasPyWebView()) return;
        const line = document.getElementById("update-status-line");
        if (bgUpdateState.status === "downloading") {
          openUpdateModal(bgUpdateState, "downloading");
          return;
        }
        if (bgUpdateState.status === "ready") {
          pendingReadyModal = false;
          openUpdateModal(bgUpdateState, "ready");
          return;
        }
        if (line) line.textContent = "正在檢查最新版本...";
        const res = await root.pywebview.api.check_updates();
        updateStatusText = (res && res.message) || "檢查完成";
        if (line) line.textContent = updateStatusText;
        if (res && res.status === "downloading") {
          syncBgUpdateState(res);
          openUpdateModal(bgUpdateState, "downloading");
        } else if (res && res.status === "ready") {
          syncBgUpdateState(res);
          openUpdateModal(bgUpdateState, "ready");
        } else {
          const canApply = Boolean(res && res.available && res.sha256 && res.download_url);
          if (canApply) {
            updatePromptDismissed = false;
            syncBgUpdateState({
              status: "available",
              progress: 0,
              message: res.message || "",
              remote_version: res.remote_version || "",
              local_version: res.local_version || "",
              changelog: res.changelog || "",
              download_url: res.download_url || "",
              sha256: res.sha256 || ""
            });
            openUpdateModal(res, "available");
          }
        }
        showToast(updateStatusText);
      });
      const applyUpdateBtn = document.getElementById("btn-apply-update");
      if (applyUpdateBtn) {
        syncSettingsUpdateControls();
        applyUpdateBtn.addEventListener("click", async () => {
          if (!hasPyWebView()) return;
          if (bgUpdateState.status === "ready") {
            openUpdateModal(bgUpdateState, "ready");
            return;
          }
          if (bgUpdateState.status === "downloading") {
            openUpdateModal(bgUpdateState, "downloading");
            return;
          }
          const line = document.getElementById("update-status-line");
          const res = await root.pywebview.api.start_background_update();
          const msg = (res && res.message) || "已開始背景下載";
          if (line) line.textContent = msg;
          if (res && res.ok) {
            syncBgUpdateState({
              status: res.status || "downloading",
              progress: res.progress || 4,
              remote_version: res.remote_version || bgUpdateState.remote_version,
              message: msg
            });
          } else {
            syncBgUpdateState({ status: "error", message: msg });
          }
          showToast(msg);
        });
      }
    }

    function renderDrawer() {
      if (!snapshot || !activeTab) return;
      stopFusionTicker();
      if (activeTab !== "talents" && starChartFullscreen) {
        setStarChartFullscreen(false);
      }
      if (activeTab !== "pets") hidePetUpgradeTooltip();
      if (activeTab !== "fusion" && activeTab !== "orders") hideItemSourceTooltip();
      drawerToolbar.classList.add("hidden");
      drawerGrid.classList.add("hidden");
      drawerCustom.classList.add("hidden");
      settingsPanel.classList.add("hidden");

      if (activeTab === "settings") {
        drawerTitle.textContent = "水箱設定與系統整合";
        drawerMeta.textContent = `v${appInfoCache.version || "5.0.0"}`;
        settingsPanel.classList.remove("hidden");
        renderSettingsPanel();
        return;
      }
      if (activeTab === "orders") {
        drawerCustom.classList.remove("hidden");
        renderOrders();
        return;
      }
      if (activeTab === "fusion") {
        drawerCustom.classList.remove("hidden");
        renderFusion();
        return;
      }
      if (activeTab === "reserve") {
        drawerCustom.classList.remove("hidden");
        renderReserve();
        return;
      }
      if (activeTab === "upgrade") {
        drawerCustom.classList.remove("hidden");
        renderUpgradeWorkshop();
        return;
      }
      if (activeTab === "talents") {
        drawerCustom.classList.remove("hidden");
        renderTalents();
        return;
      }
      if (activeTab === "stats") {
        drawerCustom.classList.remove("hidden");
        renderStats();
        return;
      }

      drawerGrid.classList.remove("hidden");
      if (activeTab === "shop") renderShop();
      else if (activeTab === "pets") renderPets();
      else if (activeTab === "decor") renderDecor();
      else if (activeTab === "tanks") renderTanks();
      else if (activeTab === "codex") renderCodex();
    }

    function wireEvents() {
      // Track real native browser events so the Win11 24H2 bridge never double-fires
      window.addEventListener("click", (ev) => {
        if (ev.isTrusted) lastNativeDomClickTs = performance.now();
      }, true);
      window.addEventListener("pointerdown", (ev) => {
        if (ev.isTrusted) lastNativeDomDownTs = performance.now();
        if (!interactive || !ev.isTrusted) return;
        if (beginInspectorDrag(ev.clientX, ev.clientY)) return;
        if (!decorMode || ev.target !== canvas) return;
        pixiApp.handleDecorPointerDown(ev.clientX, ev.clientY);
      }, true);
      window.addEventListener("pointerup", (ev) => {
        if (!interactive || !ev.isTrusted) return;
        if (endInspectorDrag()) return;
        if (!decorMode) return;
        pixiApp.handleDecorPointerUp();
      }, true);
      window.addEventListener("pointermove", (ev) => {
        if (ev.isTrusted) lastNativeDomMoveTs = performance.now();
        if (!interactive) return;
        setRevealed(true);
        if (inspectorDragging) {
          moveInspectorDrag(ev.clientX, ev.clientY);
          return;
        }
        pixiApp.handlePointerMove(ev.clientX, ev.clientY);
        updateNavHoverAt(ev.clientX, ev.clientY);
        updatePetUpgradeTooltipAt(ev.clientX, ev.clientY);
        updateItemSourceTooltipAt(ev.clientX, ev.clientY);
      });
      window.addEventListener("wheel", (ev) => {
        if (ev.isTrusted) lastNativeDomWheelTs = performance.now();
        hidePetUpgradeTooltip(); hideItemSourceTooltip();
      }, { capture: true, passive: true });

      if (drawerCloseBtn) {
        drawerCloseBtn.addEventListener("click", (ev) => {
          ev.stopPropagation();
          hidePetUpgradeTooltip();
          hideItemSourceTooltip();
          activeTab = null;
          stopFusionTicker();
          drawerPanel.classList.add("hidden");
          navBtns.forEach((b) => b.classList.remove("active"));
        });
      }

      topBarWrap.addEventListener("mouseenter", () => {
        toolbarHovered = true;
        if (interactive) setRevealed(true);
      });
      topBarWrap.addEventListener("mouseleave", () => {
        toolbarHovered = false;
      });

      canvas.addEventListener("click", (ev) => {
        if (!interactive || decorMode) return;
        if (pixiApp.tryCollectDropAt && pixiApp.tryCollectDropAt(ev.clientX, ev.clientY)) return;
        if (activeTab) {
          activeTab = null;
          stopFusionTicker();
          drawerPanel.classList.add("hidden");
          navBtns.forEach((b) => b.classList.remove("active"));
          return;
        }
        pixiApp.handleCanvasClick(ev.clientX, ev.clientY);
      });

      navBtns.forEach((btn) => {
        btn.addEventListener("click", (ev) => {
          ev.stopPropagation();
          const tab = btn.getAttribute("data-tab");
          if (activeTab === tab) {
            activeTab = null;
            stopFusionTicker();
            drawerPanel.classList.add("hidden");
            navBtns.forEach((b) => b.classList.remove("active"));
          } else {
            activeTab = tab;
            if (tab === "shop") shopVisibleCount = 36;
            if (tab === "codex") codexVisibleCount = 48;
            navBtns.forEach((b) => b.classList.toggle("active", b === btn));
            drawerPanel.classList.remove("hidden");
            renderDrawer();
          }
        });
      });

      window.addEventListener("keydown", (ev) => {
        if (!interactive || ev.ctrlKey || ev.altKey || ev.metaKey) return;
        const tag = ev.target && ev.target.tagName ? String(ev.target.tagName).toUpperCase() : "";
        if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
        if (ev.key === "Escape") {
          lastNativeDomEscTs = performance.now();
          handleEscapeAction();
          return;
        }
        if (ev.key === "Tab") {
          ev.preventDefault();
          lastNativeDomTabTs = performance.now();
          handleTabTankSwitch(ev.shiftKey ? -1 : 1);
          return;
        }
        const tabOrder = ["shop", "pets", "orders", "decor", "tanks", "fusion", "codex", "talents", "stats", "settings"];
        if (/^[0-9]$/.test(ev.key)) {
          const idx = ev.key === "0" ? 9 : Number(ev.key) - 1;
          const targetTab = tabOrder[idx];
          const btn = targetTab ? navBtns.find((b) => b.getAttribute("data-tab") === targetTab) : null;
          if (btn) {
            setRevealed(true);
            btn.click();
          }
          return;
        }
        const low = String(ev.key || "").toLowerCase();
        if (low === "c" && btnCollectAll) {
          btnCollectAll.click();
        } else if (low === "p" && btnSnapshot) {
          btnSnapshot.click();
        }
      });

      inspClose.addEventListener("click", (ev) => {
        ev.stopPropagation();
        closeInspector();
      });

      inspEditBtn.addEventListener("click", (ev) => {
        ev.stopPropagation();
        const fish = findFishRecord(selectedFishUid);
        inspNickInput.value = (fish && fish.nickname) || "";
        inspNickForm.classList.toggle("hidden");
        if (!inspNickForm.classList.contains("hidden")) inspNickInput.focus();
      });

      const commitNickname = async () => {
        if (!selectedFishUid) return;
        const val = inspNickInput.value.trim().slice(0, 16);
        inspNickForm.classList.add("hidden");
        if (!hasPyWebView()) return;
        const res = await root.pywebview.api.rename_fish(selectedFishUid, val);
        if (res && res.msg) showToast(res.msg);
        if (res && res.snapshot) applySnapshot(res.snapshot);
      };

      inspNickSave.addEventListener("click", (ev) => {
        ev.stopPropagation();
        commitNickname();
      });
      inspNickInput.addEventListener("keydown", (ev) => {
        if (ev.key === "Enter") {
          ev.preventDefault();
          commitNickname();
        }
      });

      inspFeedBtn.addEventListener("click", (ev) => {
        ev.stopPropagation();
        if (!selectedFishUid) return;
        const ent = pixiApp.fishEntities && pixiApp.fishEntities.get(selectedFishUid);
        if (ent) {
          pixiApp.spawnFood(ent.x, Math.max(24, ent.y - 68), pixiApp.feverRemaining > 0);
          showToast("已在魚兒上方投放飼料");
        }
      });

      inspSpringBtn.addEventListener("click", async (ev) => {
        ev.stopPropagation();
        if (!selectedFishUid || !hasPyWebView()) return;
        const res = await root.pywebview.api.use_time_spring(selectedFishUid);
        showToast((res && res.msg) || "");
        if (res && res.ok) {
          pixiApp.spawnTimeSpringBurst(selectedFishUid);
          if (Array.isArray(res.events)) {
            for (const evItem of res.events) {
              if (evItem && evItem.type === "quality_revealed" && pixiApp.triggerQualityRevealFx) {
                pixiApp.triggerQualityRevealFx(evItem.fish_uid || selectedFishUid, evItem.quality);
              }
            }
          }
          if (root.LuminaAudio) root.LuminaAudio.playPearlCollect(true);
        }
        if (res && res.snapshot) applySnapshot(res.snapshot);
      });

      inspAscendBtn.addEventListener("click", async (ev) => {
        ev.stopPropagation();
        if (!selectedFishUid || !hasPyWebView()) return;
        const res = await root.pywebview.api.ascend_fish(selectedFishUid);
        showToast((res && res.msg) || "");
        if (res && res.ok && root.LuminaAudio) root.LuminaAudio.playLevelUp();
        if (res && res.snapshot) applySnapshot(res.snapshot);
      });

      inspEvolveBtn.addEventListener("click", (ev) => {
        ev.stopPropagation();
        if (!selectedFishUid || !snapshot || !snapshot.state) return;
        const opts = (snapshot.state.fish_evolution_map && snapshot.state.fish_evolution_map[selectedFishUid]) || [];
        if (opts.length === 0) return;
        inspEvolveList.classList.toggle("hidden");
        inspEvolveList.innerHTML = opts
          .map(
            (o) =>
              `<div class="insp-evolve-item"><span>${escapeHtml(o.name)} (T${o.tier})</span>` +
              `<button type="button" class="card-btn" data-evo-id="${escapeHtml(o.id)}">進化(2500海貝+3珍珠)</button></div>`
          )
          .join("");
        inspEvolveList.querySelectorAll("[data-evo-id]").forEach((btn) => {
          btn.addEventListener("click", async (e) => {
            e.stopPropagation();
            if (!hasPyWebView()) return;
            const res = await root.pywebview.api.evolve_fish(selectedFishUid, btn.getAttribute("data-evo-id"));
            showToast((res && res.msg) || "");
            inspEvolveList.classList.add("hidden");
            if (res && res.ok && root.LuminaAudio) root.LuminaAudio.playLevelUp();
            if (res && res.snapshot) applySnapshot(res.snapshot);
          });
        });
      });

      inspTransferBtn.addEventListener("click", async (ev) => {
        ev.stopPropagation();
        if (!selectedFishUid || !hasPyWebView()) return;
        const targetTank = inspTransferSelect.value;
        if (!targetTank) return;
        const res = await root.pywebview.api.transfer_fish(selectedFishUid, targetTank);
        showToast((res && res.msg) || "");
        if (res && res.ok) closeInspector();
        if (res && res.snapshot) applySnapshot(res.snapshot);
      });

      btnCollectAll.addEventListener("click", async (ev) => {
        ev.stopPropagation();
        if (!hasPyWebView()) return;
        const res = await root.pywebview.api.collect_all_drops();
        showToast((res && res.msg) || "");
        if (res && res.ok && root.LuminaAudio) root.LuminaAudio.playPearlCollect(Boolean(res.star_pearls > 0));
        if (res && res.snapshot) applySnapshot(res.snapshot);
      });

      if (btnDecorMode) {
        btnDecorMode.addEventListener("click", (ev) => {
          ev.stopPropagation();
          setDecorMode(!decorMode);
        });
      }
      if (btnDecorExit) {
        btnDecorExit.addEventListener("click", (ev) => {
          ev.stopPropagation();
          setDecorMode(false);
        });
      }
      if (decorActFlip) {
        decorActFlip.addEventListener("click", async (ev) => {
          ev.stopPropagation();
          if (!selectedDecorUid || !hasPyWebView()) return;
          const inst = findPlacedDecor(selectedDecorUid);
          if (!inst) return;
          const res = await root.pywebview.api.transform_decor(selectedDecorUid, null, !inst.flip_x);
          if (res && res.snapshot) applySnapshot(res.snapshot);
        });
      }
      if (decorActSmaller) {
        decorActSmaller.addEventListener("click", async (ev) => {
          ev.stopPropagation();
          if (!selectedDecorUid || !hasPyWebView()) return;
          const inst = findPlacedDecor(selectedDecorUid);
          if (!inst) return;
          const nextScale = Math.max(0.55, Number((Number(inst.scale || 1.0) - 0.15).toFixed(2)));
          const res = await root.pywebview.api.transform_decor(selectedDecorUid, nextScale, null);
          if (res && res.snapshot) applySnapshot(res.snapshot);
        });
      }
      if (decorActLarger) {
        decorActLarger.addEventListener("click", async (ev) => {
          ev.stopPropagation();
          if (!selectedDecorUid || !hasPyWebView()) return;
          const inst = findPlacedDecor(selectedDecorUid);
          if (!inst) return;
          const nextScale = Math.min(1.65, Number((Number(inst.scale || 1.0) + 0.15).toFixed(2)));
          const res = await root.pywebview.api.transform_decor(selectedDecorUid, nextScale, null);
          if (res && res.snapshot) applySnapshot(res.snapshot);
        });
      }
      if (decorActDup) {
        decorActDup.addEventListener("click", async (ev) => {
          ev.stopPropagation();
          if (!selectedDecorUid || !hasPyWebView()) return;
          const inst = findPlacedDecor(selectedDecorUid);
          if (!inst) return;
          const res = await root.pywebview.api.place_decor(inst.decor_id);
          showToast((res && res.msg) || "");
          if (res && res.instance) {
            selectedDecorUid = res.instance.uid;
            pixiApp.selectDecor(selectedDecorUid);
          }
          if (res && res.snapshot) applySnapshot(res.snapshot);
        });
      }
      if (decorActRemove) {
        decorActRemove.addEventListener("click", async (ev) => {
          ev.stopPropagation();
          if (!selectedDecorUid || !hasPyWebView()) return;
          const uid = selectedDecorUid;
          selectedDecorUid = null;
          pixiApp.selectDecor(null);
          const res = await root.pywebview.api.remove_decor(uid);
          showToast((res && res.msg) || "");
          if (res && res.snapshot) applySnapshot(res.snapshot);
        });
      }

      if (inspReserveBtn) {
        inspReserveBtn.addEventListener("click", async (ev) => {
          ev.stopPropagation();
          if (reserveTransferBusy || !selectedFishUid || !hasPyWebView()) return;
          const uid = selectedFishUid;
          const fish = findFishRecord(uid);
          const spec = fish ? findFishSpec(fish.species_id) : null;
          const previewUrl = spec ? pixiApp.getPreviewUrl(spec.id, "fish", spec, (fish && fish.variant) || "normal") : (inspImg ? inspImg.src : "");
          const fishPos = pixiApp.getFishScreenPos ? pixiApp.getFishScreenPos(uid) : null;
          const inspRect = inspector ? inspector.getBoundingClientRect() : null;
          const startX = fishPos ? fishPos.x : (inspRect ? inspRect.left + inspRect.width * 0.5 : window.innerWidth * 0.5);
          const startY = fishPos ? fishPos.y : (inspRect ? inspRect.top + inspRect.height * 0.45 : window.innerHeight * 0.45);
          reserveTransferBusy = true;
          inspReserveBtn.disabled = true;
          try {
            const res = await root.pywebview.api.store_fish_in_reserve(uid);
            showToast((res && res.msg) || "");
            if (res && res.ok) {
              closeInspector();
              recentReserveUids.set(uid, Date.now() + 8000);
              if (pixiApp.playReserveStoreFx) pixiApp.playReserveStoreFx(uid, startX, startY);
              playFishArcToNav(previewUrl, startX, startY, '[data-tab="reserve"]', "+1");
              if (root.LuminaAudio) root.LuminaAudio.playPearlCollect(false);
            }
            if (res && res.snapshot) applySnapshot(res.snapshot);
          } finally {
            reserveTransferBusy = false;
            inspReserveBtn.disabled = false;
          }
        });
      }

      if (v51WelcomeClaim && v51WelcomeModal) {
        v51WelcomeClaim.addEventListener("click", async (ev) => {
          ev.stopPropagation();
          v51WelcomeModal.classList.add("hidden");
          if (hasPyWebView() && root.pywebview.api.claim_v51_welcome_gift) {
            const res = await root.pywebview.api.claim_v51_welcome_gift();
            showToast((res && res.msg) || "");
            if (res && res.ok && root.LuminaAudio) root.LuminaAudio.playLevelUp();
            if (res && res.snapshot) applySnapshot(res.snapshot);
          }
        });
      }

      if (inspSellBtn) {
        inspSellBtn.addEventListener("click", async (ev) => {
          ev.stopPropagation();
          if (!selectedFishUid || !hasPyWebView()) return;
          if (sellConfirmUid !== selectedFishUid) {
            sellConfirmUid = selectedFishUid;
            inspSellBtn.textContent = "確定販售？";
            if (sellConfirmTimer) clearTimeout(sellConfirmTimer);
            sellConfirmTimer = setTimeout(resetSellConfirm, 4000);
            return;
          }
          const targetUid = selectedFishUid;
          resetSellConfirm();
          const res = await root.pywebview.api.sell_fish(targetUid);
          showToast((res && res.msg) || "");
          if (res && res.ok) {
            if (root.LuminaAudio) {
              const hasPearls = Boolean(res.payout && res.payout.star_pearls > 0);
              root.LuminaAudio.playPearlCollect(hasPearls);
            }
            closeInspector();
          }
          if (res && res.snapshot) applySnapshot(res.snapshot);
        });
      }

      inspReleaseBtn.addEventListener("click", async (ev) => {
        ev.stopPropagation();
        if (!selectedFishUid || !hasPyWebView()) return;
        if (releaseConfirmUid !== selectedFishUid) {
          releaseConfirmUid = selectedFishUid;
          inspReleaseBtn.textContent = "確定放歸？";
          if (releaseConfirmTimer) clearTimeout(releaseConfirmTimer);
          releaseConfirmTimer = setTimeout(resetReleaseConfirm, 4000);
          return;
        }
        const targetUid = selectedFishUid;
        resetReleaseConfirm();
        const res = await root.pywebview.api.release_fish(targetUid);
        showToast((res && res.msg) || "");
        if (res && res.ok) closeInspector();
        if (res && res.snapshot) applySnapshot(res.snapshot);
      });

      offlineDismiss.addEventListener("click", async () => {
        offlineModal.classList.add("hidden");
        if (hasPyWebView()) {
          const res = await root.pywebview.api.dismiss_offline_summary();
          if (res && res.snapshot) applySnapshot(res.snapshot);
        }
      });

      if (offlineModal) {
        offlineModal.addEventListener("click", async (ev) => {
          if (ev.target !== offlineModal) return;
          offlineModal.classList.add("hidden");
          if (hasPyWebView()) {
            const res = await root.pywebview.api.dismiss_offline_summary();
            if (res && res.snapshot) applySnapshot(res.snapshot);
          }
        });
      }

      if (updateBgPill) {
        updateBgPill.addEventListener("click", (ev) => {
          ev.stopPropagation();
          if (root.LuminaAudio) root.LuminaAudio.playClick();
          if (bgUpdateState.status === "ready") {
            pendingReadyModal = false;
            openUpdateModal(bgUpdateState, "ready");
          } else if (bgUpdateState.status === "downloading") {
            openUpdateModal(bgUpdateState, "downloading");
          } else if (bgUpdateState.status === "error") {
            openUpdateModal(bgUpdateState, "error");
          }
        });
      }

      if (btnUpdateSkip) {
        btnUpdateSkip.addEventListener("click", (ev) => {
          ev.stopPropagation();
          if (root.LuminaAudio) root.LuminaAudio.playClick();
          const keepBg = bgUpdateState.status === "downloading" || bgUpdateState.status === "ready";
          closeUpdateModal(!keepBg);
          if (bgUpdateState.status === "downloading") {
            showToast("已收合至左上角背景下載，可繼續安心遊玩！");
          }
        });
      }

      if (btnUpdateNow) {
        btnUpdateNow.addEventListener("click", async (ev) => {
          ev.stopPropagation();
          if (!hasPyWebView()) return;
          if (root.LuminaAudio) root.LuminaAudio.playClick();

          if (bgUpdateState.status === "ready") {
            btnUpdateNow.disabled = true;
            btnUpdateNow.textContent = "正在存檔並重啟...";
            if (btnUpdateSkip) btnUpdateSkip.disabled = true;
            try {
              const res = await root.pywebview.api.install_staged_update();
              if (res && res.ok) {
                if (updateProgressText) updateProgressText.textContent = res.message || "正在安全存檔並重新啟動...";
                showToast(res.message || "正在重新啟動進入新版本...");
              } else {
                btnUpdateNow.disabled = false;
                btnUpdateNow.textContent = "立即重新啟動遊戲";
                if (btnUpdateSkip) btnUpdateSkip.disabled = false;
                showToast((res && res.message) || "啟動更新失敗，請稍後重試");
              }
            } catch (_err) {
              btnUpdateNow.disabled = false;
              btnUpdateNow.textContent = "立即重新啟動遊戲";
              if (btnUpdateSkip) btnUpdateSkip.disabled = false;
              showToast("啟動更新失敗，請稍後重試");
            }
            return;
          }

          if (bgUpdateState.status === "downloading") return;

          btnUpdateNow.disabled = true;
          btnUpdateNow.textContent = "啟動背景下載...";
          try {
            const res = await root.pywebview.api.start_background_update();
            if (res && res.ok && res.status === "ready") {
              syncBgUpdateState({
                status: "ready",
                progress: 100,
                remote_version: res.remote_version || bgUpdateState.remote_version,
                message: res.message || ""
              });
              openUpdateModal(bgUpdateState, "ready");
            } else if (res && res.ok) {
              syncBgUpdateState({
                status: "downloading",
                progress: res.progress || 4,
                remote_version: res.remote_version || bgUpdateState.remote_version,
                message: res.message || "正在背景下載更新中，您可以繼續遊玩！"
              });
              closeUpdateModal(false);
              showToast(res.message || "已開始背景下載，您可以繼續輕鬆遊玩！完成後會通知您重啟");
            } else {
              syncBgUpdateState({ status: "error", progress: 0, message: (res && res.message) || "無法啟動背景下載" });
              openUpdateModal(bgUpdateState, "error");
            }
          } catch (_err) {
            syncBgUpdateState({ status: "error", progress: 0, message: "更新連線中斷，可稍後重試或跳過更新" });
            openUpdateModal(bgUpdateState, "error");
          }
        });
      }

      btnSnapshot.addEventListener("click", async (ev) => {
        ev.stopPropagation();
        if (!hasPyWebView()) return;
        const dataUrl = pixiApp.captureCleanCanvasPng();
        if (!dataUrl) {
          showToast("截圖擷取失敗");
          return;
        }
        const res = await root.pywebview.api.save_tank_snapshot(dataUrl);
        if (res && res.ok && root.LuminaAudio) root.LuminaAudio.playClick();
        showToast((res && res.msg) || "截圖處理完成");
      });

      btnClean.addEventListener("click", async (ev) => {
        ev.stopPropagation();
        if (!hasPyWebView()) return;
        const res = await root.pywebview.api.clean_algae_step();
        if (res && res.snapshot) applySnapshot(res.snapshot);
        pixiApp.handleEngineEvents({ events: [{ type: "purify" }] });
        showToast("已淨化缸壁水質！");
      });

      btnLock.addEventListener("click", (ev) => {
        ev.stopPropagation();
        if (hasPyWebView()) {
          root.pywebview.api.set_mode(false);
        } else {
          setInteractionMode(false, true);
        }
      });

      window.addEventListener("resize", () => {
        pixiApp.resize();
        if (lastEnv) applyScreenLayout(lastEnv);
      });

      window.addEventListener("keydown", (ev) => {
        if (hasPyWebView()) return;
        if (ev.altKey && (ev.code === "KeyH" || (ev.key && ev.key.toLowerCase() === "h"))) {
          ev.preventDefault();
          setInteractionMode(!interactive, true);
        }
      });
    }

    function applyScreenLayout(env) {
      if (!env) return;
      lastEnv = env;
      if (typeof env.safeBottom === "number" && Number.isFinite(env.safeBottom)) {
        const sb = Math.max(24, Math.round(env.safeBottom * (window.innerHeight / Math.max(1, env.screenHeight || window.innerHeight))));
        document.documentElement.style.setProperty("--safe-bottom", `${sb}px`);
      }
      if (typeof env.safeRight === "number" && Number.isFinite(env.safeRight)) {
        const sr = Math.max(26, Math.round(env.safeRight * (window.innerWidth / Math.max(1, env.screenWidth || window.innerWidth))));
        document.documentElement.style.setProperty("--safe-right", `${sr}px`);
      }
      if (env.primary && env.screenWidth && env.screenHeight) {
        const sx = window.innerWidth / Math.max(1, env.screenWidth);
        const sy = window.innerHeight / Math.max(1, env.screenHeight);
        const pmCssW = (env.primary.width || env.screenWidth) * sx;
        document.documentElement.style.setProperty("--pm-left", `${Math.round((env.primary.left || 0) * sx)}px`);
        document.documentElement.style.setProperty("--pm-top", `${Math.round((env.primary.top || 0) * sy)}px`);
        document.documentElement.style.setProperty("--pm-width", `${Math.round(pmCssW)}px`);
        document.documentElement.style.setProperty("--pm-height", `${Math.round((env.primary.height || env.screenHeight) * sy)}px`);
        document.documentElement.style.setProperty("--topbar-top", pmCssW < 2280 ? "68px" : "12px");
      }
      pixiApp.setScreenLayout(env);
    }

    let pywebviewBooted = false;
    let bootPollTimer = null;
    let bootPollTries = 0;

    async function bootFromPyWebView() {
      if (pywebviewBooted || !hasPyWebView()) return;
      pywebviewBooted = true;
      if (bootPollTimer) {
        clearInterval(bootPollTimer);
        bootPollTimer = null;
      }
      try {
        const boot = await root.pywebview.api.get_bootstrap();
        if (boot.env) applyScreenLayout(boot.env);
        setInteractionMode(Boolean(boot.env && boot.env.interactive), false);
        if (boot.snapshot && boot.snapshot.catalogs) {
          mergeCatalogs(boot.snapshot.catalogs);
          pixiApp.syncCatalogs(boot.snapshot.catalogs);
        }
        if (root.pywebview.api.get_app_info) {
          try {
            const info = await root.pywebview.api.get_app_info();
            if (info) {
              appInfoCache = Object.assign(appInfoCache, info);
              if (info.update_state && info.update_state.status) {
                syncBgUpdateState(info.update_state);
                if (info.update_state.status === "ready") {
                  if (interactive) {
                    openUpdateModal(bgUpdateState, "ready");
                  } else {
                    pendingReadyModal = true;
                  }
                }
              }
              if (info.pending_update && info.pending_update.available && bgUpdateState.status !== "downloading" && bgUpdateState.status !== "ready") {
                syncBgUpdateState({
                  status: "available",
                  progress: 0,
                  remote_version: info.pending_update.remote_version || "",
                  local_version: info.pending_update.local_version || "",
                  changelog: info.pending_update.changelog || "",
                  download_url: info.pending_update.download_url || "",
                  sha256: info.pending_update.sha256 || "",
                  message: info.pending_update.message || ""
                });
                openUpdateModal(info.pending_update, "available");
              }
            }
          } catch (_e) {}
        }
        const prioritySet = new Set();
        if (boot.snapshot && boot.snapshot.state) {
          const st = boot.snapshot.state;
          prioritySet.add(`${st.active_tank || "tank01_reef"}_bg`);
          for (const f of st.fish || []) prioritySet.add(f.species_id);
          for (const pid of st.equipped_pets || []) prioritySet.add(pid);
          for (const did of st.equipped_decor || []) prioritySet.add(did);
          for (const iid of Object.keys(st.inventory || {})) prioritySet.add(iid);
        }
        if (boot.snapshot && boot.snapshot.catalogs && boot.snapshot.catalogs.recipes) {
          for (const rec of boot.snapshot.catalogs.recipes) {
            for (const iid of rec.ingredients || []) prioritySet.add(iid);
          }
        }
        for (const evId of ["mischievous_octopus", "pirate_crab", "drifting_chest", "lucky_merchant_bottle"]) {
          prioritySet.add(evId);
        }
        for (const crownId of ["crown_normal", "crown_jade", "crown_azure", "crown_astral", "crown_prism"]) {
          prioritySet.add(crownId);
        }
        if (boot.assets) {
          applyUiAssetOverrides(boot.assets);
          await pixiApp.reloadAssets(boot.assets, Array.from(prioritySet));
        }
        if (pixiApp.markBootstrapped) pixiApp.markBootstrapped();
        if (boot.snapshot) applySnapshot(boot.snapshot);
        if (pixiApp.renderNow) pixiApp.renderNow();
        if (root.pywebview.api.notify_first_frame_ready) {
          setTimeout(() => {
            try { root.pywebview.api.notify_first_frame_ready(); } catch (_e) {}
            setTimeout(() => {
              if (root.LuminaBridge && root.LuminaBridge.kickRender) {
                root.LuminaBridge.kickRender();
              }
            }, 200);
          }, 40);
        }
      } catch (_err) {
        pywebviewBooted = false;
        setInteractionMode(false, false);
        try {
          if (root.pywebview && root.pywebview.api && root.pywebview.api.notify_first_frame_ready) {
            root.pywebview.api.notify_first_frame_ready();
          }
        } catch (_e) {}
      }
    }

    function wireBridge() {
      root.LuminaBridge = {
        setInteractionMode(nextInteractive, shouldToast) {
          setInteractionMode(nextInteractive, shouldToast !== false);
        },
        onUpdateAvailable(info) {
          if (!info || !info.available) return;
          if (bgUpdateState.status === "downloading" || bgUpdateState.status === "ready") return;
          updatePromptDismissed = false;
          syncBgUpdateState({
            status: "available",
            progress: 0,
            remote_version: info.remote_version || "",
            local_version: info.local_version || "",
            changelog: info.changelog || "",
            download_url: info.download_url || "",
            sha256: info.sha256 || "",
            message: info.message || ""
          });
          openUpdateModal(info, "available");
        },
        onUpdateProgress(pct, text) {
          setUpdateProgress(pct, text);
        },
        onUpdateReady(state) {
          const ver = (state && state.remote_version) || bgUpdateState.remote_version || "";
          syncBgUpdateState(Object.assign({}, state || {}, {
            status: "ready",
            progress: 100,
            remote_version: ver,
            message: (state && state.message) || `新版本 v${ver} 下載與校驗完成！請重新啟動遊戲套用更新`
          }));
          if (root.LuminaAudio) root.LuminaAudio.playClick();
          if (interactive) {
            pendingReadyModal = false;
            openUpdateModal(bgUpdateState, "ready");
          } else {
            pendingReadyModal = true;
          }
        },
        onUpdateError(state) {
          const msg = (state && state.message) || "下載更新檔失敗，請稍後再試";
          syncBgUpdateState(Object.assign({}, state || {}, {
            status: "error",
            progress: 0,
            message: msg
          }));
          if (updateModal && !updateModal.classList.contains("hidden")) {
            openUpdateModal(bgUpdateState, "error");
          }
          showToast(msg);
        },
        onPointerHover(rx, ry) {
          if (pixiApp && pixiApp.setGlobalPointer) {
            const cx = Math.max(0, Math.min(window.innerWidth - 1, Number(rx || 0) * window.innerWidth));
            const cy = Math.max(0, Math.min(window.innerHeight - 1, Number(ry || 0) * window.innerHeight));
            pixiApp.setGlobalPointer(cx, cy);
          }
        },
        onNativeEscape() {
          if (!interactive) return;
          if (performance.now() - lastNativeDomEscTs < 200) return;
          handleEscapeAction();
        },
        onNativeTab() {
          if (!interactive) return;
          if (performance.now() - lastNativeDomTabTs < 250) return;
          handleTabTankSwitch(1);
        },
        onNativeMouse(kind, rx, ry, wheelDelta) {
          if (!interactive) return;
          const cx = Math.max(0, Math.min(window.innerWidth - 1, Number(rx || 0) * window.innerWidth));
          const cy = Math.max(0, Math.min(window.innerHeight - 1, Number(ry || 0) * window.innerHeight));
          const nowMs = performance.now();

          if (kind === "move") {
            if (nowMs - lastNativeDomMoveTs < 120) return;
            if (inspectorDragging) {
              moveInspectorDrag(cx, cy);
              return;
            }
            pixiApp.handlePointerMove(cx, cy);
            updateNavHoverAt(cx, cy);
            updatePetUpgradeTooltipAt(cx, cy);
            updateItemSourceTooltipAt(cx, cy);
            return;
          }

          if (kind === "wheel") {
            if (nowMs - lastNativeDomWheelTs < 120) return;
            let node = document.elementFromPoint(cx, cy);
            if (node && node.closest && node.closest(".starchart-viewport")) {
              const scvp = node.closest(".starchart-viewport");
              scvp.dispatchEvent(new WheelEvent("wheel", { deltaY: -Number(wheelDelta || 0) * 100, bubbles: true, cancelable: true }));
              return;
            }
            while (node && node !== document.body && node !== document.documentElement) {
              const cs = window.getComputedStyle(node);
              if ((cs.overflowY === "auto" || cs.overflowY === "scroll") && node.scrollHeight > node.clientHeight + 4) {
                node.scrollTop -= Number(wheelDelta || 0) * 56;
                break;
              }
              node = node.parentElement;
            }
            return;
          }

          if (kind === "down") {
            if (nowMs - lastNativeDomDownTs < 220) return;
            if (beginInspectorDrag(cx, cy)) return;
            if (!decorMode) return;
            const el = document.elementFromPoint(cx, cy);
            if (el === canvas) {
              pixiApp.handleDecorPointerDown(cx, cy);
            }
            return;
          }

          if (kind === "click") {
            if (nowMs - lastNativeDomClickTs < 220) return;
            if (endInspectorDrag()) return;
            if (decorMode && pixiApp.handleDecorPointerUp && pixiApp.handleDecorPointerUp()) {
              return;
            }
            const el = document.elementFromPoint(cx, cy);
            if (!el) return;

            if (el === canvas) {
              if (decorMode) return;
              if (pixiApp.tryCollectDropAt && pixiApp.tryCollectDropAt(cx, cy)) return;
              if (activeTab) {
                activeTab = null;
                stopFusionTicker();
                drawerPanel.classList.add("hidden");
                navBtns.forEach((b) => b.classList.remove("active"));
                return;
              }
              pixiApp.handleCanvasClick(cx, cy);
              return;
            }

            if (el.tagName === "INPUT" && el.type === "range") {
              const rect = el.getBoundingClientRect();
              const frac = Math.max(0, Math.min(1, (cx - rect.left) / Math.max(1, rect.width)));
              const minV = Number(el.min || 0);
              const maxV = Number(el.max || 100);
              el.value = String(Math.round(minV + frac * (maxV - minV)));
              el.dispatchEvent(new Event("input", { bubbles: true }));
              el.dispatchEvent(new Event("change", { bubbles: true }));
              return;
            }

            if (el.tagName === "SELECT") {
              if (el.options && el.options.length > 0) {
                el.selectedIndex = (el.selectedIndex + 1) % el.options.length;
                el.dispatchEvent(new Event("change", { bubbles: true }));
              }
              if (el.focus) el.focus();
              return;
            }

            if (el.tagName === "INPUT" || el.tagName === "TEXTAREA") {
              if (el.focus) el.focus();
              return;
            }

            const clickable = el.closest("button, a, label, [data-tab], [data-roster-uid], [data-preset], [data-val], [data-evo-id], [data-talent-id], #offline-modal, #update-bg-pill");
            if (clickable && !clickable.disabled) {
              if (clickable === offlineModal) {
                offlineModal.classList.add("hidden");
                if (hasPyWebView()) {
                  root.pywebview.api.dismiss_offline_summary().then((res) => {
                    if (res && res.snapshot) applySnapshot(res.snapshot);
                  }).catch(() => {});
                }
                return;
              }
              if (clickable.hasAttribute && clickable.hasAttribute("data-talent-id")) {
                starChartSelectedId = clickable.getAttribute("data-talent-id");
                renderTalents();
                return;
              }
              clickable.click();
            }
          }
        },
        setSafeBottom(px) {
          if (typeof px === "number" && Number.isFinite(px)) {
            document.documentElement.style.setProperty("--safe-bottom", `${Math.max(24, Math.round(px))}px`);
          }
        },
        setScreenLayout(env) {
          applyScreenLayout(env);
        },
        setTargetFps(fps) {
          pixiApp.setTargetFps(fps);
        },
        kickRender() {
          pixiApp.resize();
          if (lastEnv) applyScreenLayout(lastEnv);
          if (pixiApp.renderNow) pixiApp.renderNow();
          requestAnimationFrame(() => {
            pixiApp.resize();
            if (pixiApp.renderNow) pixiApp.renderNow();
          });
        },
        showToast(msg) {
          showToast(msg);
        },
        reloadAssets(manifest) {
          applyUiAssetOverrides(manifest);
          pixiApp.reloadAssets(manifest, ["crown_normal", "crown_jade", "crown_azure", "crown_astral", "crown_prism"]);
          showToast("已重新掃描 assets 素材！");
        },
        syncFullState(snap) {
          applySnapshot(snap);
        },
        onEngineEvents(payload) {
          pixiApp.handleEngineEvents(payload);
          if (payload && typeof payload.water_quality === "number" && hudQuality) {
            hudQuality.textContent = `${Math.round(payload.water_quality)}%`;
          }
          if (payload && hudCombo) {
            const fever = Number(payload.fever_remaining || 0) > 0;
            const combo = Number(payload.combo || 0);
            if (fever) {
              hudCombo.textContent = `FEVER ${Math.ceil(payload.fever_remaining)}s`;
              hudCombo.className = "hud-combo fever";
            } else if (combo >= 5) {
              hudCombo.textContent = `${combo}x`;
              hudCombo.className = "hud-combo";
            }
          }
          if (payload) {
            const hasComboOrFever = (typeof payload.combo === "number") || (typeof payload.fever_remaining === "number");
            if (hasComboOrFever) {
              updateDesktopCombo(
                typeof payload.combo === "number" ? payload.combo : 0,
                Number(payload.fever_remaining || 0),
                Boolean(payload.delta && payload.delta.accepted)
              );
            }
          }
          const refreshTypes = new Set([
            "drop_spawned",
            "auto_collect",
            "enter_finisher",
            "volt_lightning",
            "random_event_cleared",
            "sneezy_burst",
            "dolphin_chest",
            "oyster_giant_pearl",
            "magnet_pull",
            "fusion_ready",
            "order_auto_claimed",
            "daily_milestone",
            "tank_auto_rotated",
            "sakura_petal_shells",
            "transcendence_up"
          ]);
          if (payload && payload.events && payload.events.some((e) => e.type === "fever")) {
            if (root.LuminaAudio) root.LuminaAudio.playFever();
          }
          if (payload && payload.events && payload.events.some((e) => refreshTypes.has(e.type))) {
            for (const ev of payload.events) {
              if (ev.type === "fusion_ready") {
                if (root.LuminaAudio) root.LuminaAudio.playFusionReady();
                showToast(`融合完成：${ev.result_name || ""} 可收成！`);
              } else if (ev.type === "dolphin_chest") showToast(`海豚領航員空投寶箱！+${ev.shells} 海貝 / +${ev.star_pearls} 珍珠`);
              else if (ev.type === "oyster_giant_pearl") showToast(`珍珠蚌媽媽孕育巨珠！+${ev.shells} 海貝`);
              else if (ev.type === "order_auto_claimed") showToast("章魚郵差已自動交付訂單！");
              else if (ev.type === "daily_milestone") showToast(`達成今日陪伴里程碑！+${ev.shells || 0} 海貝`);
              else if (ev.type === "tank_auto_rotated") showToast(`已自動切換至：${ev.tank_name || ""}`);
              else if (ev.type === "transcendence_up") showToast(`深海超越 +${ev.transcendence_level}！+${ev.reward_essence} 晶粹`);
            }
            scheduleThrottledSnapshot();
          }
        }
      };
      wireEvents();
    }

    const WEEKDAYS = ["日", "一", "二", "三", "四", "五", "六"];
    function updateDesktopClock() {
      if (liveFeverRemain > 0) {
        liveFeverRemain = Math.max(0, liveFeverRemain - 1);
        if (desktopCombo && comboHudEnabled && dcomboValue) {
          if (liveFeverRemain > 0) {
            const nextStr = String(Math.ceil(liveFeverRemain));
            renderBubbleDigits(dcomboValue, nextStr, lastBubbleDigitStr);
            lastBubbleDigitStr = nextStr;
            if (dcomboSuffix) dcomboSuffix.textContent = "s";
          } else {
            hideDesktopComboImmediate();
          }
        }
      }
      if (!clockTime || !clockDate) return;
      const now = new Date();
      clockTime.textContent = `${String(now.getHours()).padStart(2, "0")}:${String(now.getMinutes()).padStart(2, "0")}`;
      clockDate.textContent = `${now.getFullYear()}/${String(now.getMonth() + 1).padStart(2, "0")}/${String(now.getDate()).padStart(2, "0")} 週${WEEKDAYS[now.getDay()]}`;
    }
    updateDesktopClock();
    setInterval(updateDesktopClock, 1000);

    wireBridge();
    if (hasPyWebView()) {
      bootFromPyWebView();
    } else {
      window.addEventListener("pywebviewready", bootFromPyWebView);
      bootPollTimer = setInterval(() => {
        bootPollTries += 1;
        if (hasPyWebView()) {
          bootFromPyWebView();
        } else if (bootPollTries >= 40) {
          clearInterval(bootPollTimer);
          bootPollTimer = null;
        }
      }, 120);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", bootstrap);
  } else {
    bootstrap();
  }
})(typeof globalThis !== "undefined" ? globalThis : this);
