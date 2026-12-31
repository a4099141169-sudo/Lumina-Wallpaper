# 《微光深海桌布》簡約輪廓繪本風 UI & 28 節點星盤圖示 — ChatGPT 3×3 兩階段生圖包（v5.1.1）

> 參考 Steam《珊瑚島 (Coral Island)》簡約俐落的 UI 圖示美學：  
> **先用「純黑粗線稿 3×3」確立一眼能辨識的剪影差異化，再丟給 ChatGPT 進行「極簡暖色上色 3×3」。**  
> 每張 3×3 完成上色後，執行一句指令即可自動去背、置中裁切並熱替換進遊戲！

```powershell
# 單張切片（範例：U1 上色圖）
python tools/slice_ui_grid.py --sheet U1 你的下載路徑\U1_colored.png

# 批次切片（把 U1..T4 放同一個資料夾）
python tools/slice_ui_grid.py --all 你的下載路徑\colored_sheets
```

---

## 🎯 階段二：ChatGPT 上色總 Prompt（推薦！搭配 `assets/ui_blueprints/*_lineart.png` 直接使用）

上傳任一張 `assets/ui_blueprints/<代碼>_lineart.png` 線稿圖給 ChatGPT，並貼上以下 Prompt（再附上該張的建議色盤）：

```text
Please colorize this exact 3x3 game icon lineart sheet while keeping EVERY icon's exact position, silhouette, scale, and generous blank margins completely unchanged (strict 3x3 grid alignment, NO grid lines, NO borders, NO text, NO numbers, NO shadows outside the shapes, solid pure white background).

Art Style (Coral Island Steam Cozy Icon):
- Modern Coral Island & cozy indie farming-sim UI icon style.
- Replace black outlines with smooth, warm colored outlines (deep driftwood brown #6E4B2F, deep sea teal #1E5D6B, or deep plum #4A3566 — NO pure black outlines).
- Use AT MOST 2–3 harmonious flat-gouache colors per icon with ONE crisp subtle upper-left highlight and minimal soft shading.
- Keep it super CLEAN, BOLD, and uncluttered so every icon reads unmistakably at 28x28 px thumbnail size.
- Leave any empty cells completely pure white.
```

### 各張建議色盤（貼在上面總 Prompt 後面）

- **U1（頂部導覽 01–09）**：暖珊瑚紅、蜜桃橙、奶油象牙白、薄荷青、暖漂流木棕（`nav_shop / nav_pets / nav_orders / nav_decor / nav_tanks / nav_reserve / nav_fusion / nav_upgrade / nav_codex`）。
- **U2（頂部導覽 10–17 + 海貝幣）**：海沫青、暖金黃、柔和薰衣草紫、珊瑚粉、溫潤象牙白（`nav_talents / nav_stats / nav_settings / nav_aquascape / nav_harvest / nav_photo / nav_clean / nav_passthrough / currency_shell`）。
- **U3（2 貨幣 + 5 色皇冠）**：珍珠虹彩奶油白、深海寶石藍晶粹，五色皇冠依序：象牙白銀／翠海綠／晴海藍／星夜紫／珊瑚暖橙金（`currency_pearl / currency_crystal / crown_normal / crown_jade / crown_azure / crown_astral / crown_prism`）。
- **T1（微光海心 + 北支・星鍵洋流線）**：珊瑚暖橘金（核心）＋晴海藍／海沫青／晨金（北支 7 顆）（`talent_core_node / talent_n1..n6 / talent_keystone_north`）。
- **T2（東支・豐饒潮汐線）**：暖琥珀金、蜂蜜黃、珍珠奶油白、海藍點綴（`talent_e1..e6 / talent_keystone_east`）。
- **T3（南支・琉璃星蘊線）**：星夜薰衣草紫、淡粉晶、天青、虹彩暖橙金（大天賦）（`talent_s1..s6 / talent_keystone_south`）。
- **T4（西支・百寵共生線）**：翠海薄荷綠、嫩芽青、奶油暖黃、珊瑚粉點綴（`talent_w1..w5 / talent_keystone_west`）。

---

## 🧩 7 張 3×3 切片對照總表（共 53 張透明 PNG）

| 表號 | Row 1 (左/中/右) | Row 2 (左/中/右) | Row 3 (左/中/右) |
| :--- | :--- | :--- | :--- |
| **U1** | `nav_shop` / `nav_pets` / `nav_orders` | `nav_decor` / `nav_tanks` / `nav_reserve` | `nav_fusion` / `nav_upgrade` / `nav_codex` |
| **U2** | `nav_talents` / `nav_stats` / `nav_settings` | `nav_aquascape` / `nav_harvest` / `nav_photo` | `nav_clean` / `nav_passthrough` / `currency_shell` |
| **U3** | `currency_pearl` / `currency_crystal` / `crown_normal` | `crown_jade` / `crown_azure` / `crown_astral` | `crown_prism` / (留空) / (留空) |
| **T1** | `talent_core_node` / `talent_n1_breeze_key` / `talent_n2_combo_flow` | `talent_n3_scroll_wave` / `talent_n4_enter_bloom` / `talent_n5_fever_extend` | `talent_n6_starlight_trail` / `talent_keystone_north` / (留空) |
| **T2** | `talent_e1_shell_tide` / `talent_e2_pearl_luster` / `talent_e3_merchant_favor` | `talent_e4_offline_harbor` / `talent_e5_feed_digest` / `talent_e6_crown_glory` | `talent_keystone_east` / (留空) / (留空) |
| **T3** | `talent_s1_prism_sense` / `talent_s2_star_blessing` / `talent_s3_pity_warmth` | `talent_s4_fusion_swift` / `talent_s5_upgrade_grace` / `talent_s6_pity_surge` | `talent_keystone_south` / (留空) / (留空) |
| **T4** | `talent_w1_pet_haste` / `talent_w2_pet_bond` / `talent_w3_decor_aura` | `talent_w4_auto_scout` / `talent_w5_reserve_harmony` / `talent_keystone_west` | (留空) / (留空) / (留空) |

---

## ✏️ 階段一備用 Prompts（若你想重抽某張純黑線稿）

通用開頭：
```text
Generate a single square 1:1 clean minimalist bold BLACK-AND-WHITE game icon LINEART sheet in an exact 3x3 grid (NO grid lines, NO borders, NO text, NO numbers, NO shading, NO gray fills). Coral Island Steam icon simplicity, thick smooth rounded black outlines on solid pure white, generous white margins, unmistakable silhouette at 28px size.
```

- **U1**：R1 商店小棚掛貝殼／側面呆萌小蝸牛／火漆印捲軸；R2 盆栽珊瑚與雙葉／圓形玻璃魚缸含波紋與小魚／月光貝殼休眠水窪；R3 圓肚煉金瓶冒雙泡／木鎚與星星鍛造台／精裝書籤圖鑑書。
- **U2**：R1 八角航海星盤／三條長條圖日誌與羽毛筆／船舵造型齒輪；R2 貝殼調色盤與畫筆／藤編撈珍珠小漁網／復古拍立得相機；R3 大泡泡包覆小掃帚／長小翅膀的圓鎖頭／螺旋扇貝海貝幣。
- **U3**：R1 雙星芒大珍珠／八面體水滴晶粹／三峰白銀珍珠皇冠；R2 葉紋碧玉皇冠／海浪捲峰琉璃皇冠／新月星輝紫晶皇冠；R3 五峰日芒虹霓皇冠／(留空)／(留空)。
- **T1**：R1 羅盤環內暖心（微光海心）／單顆鍵帽與微風（微風敲擊）／三道流線連擊弧（連擊洋流）；R2 滾輪騎海浪（滑輪湧浪）／Enter 鍵箭頭爆花（煙花共鳴）／溢出金滴沙漏（潮湧狂歡）；R3 彗尾流星（微光彗尾）／雙層浪花與音符（潮汐雙重奏）／(留空)。
- **T2**：R1 浪峰上扇貝（海貝漲潮）／開蚌吐大珠（星輝凝珠）／貝殼錢袋（海商厚禮）；R2 新月與港錨（靜謐港灣）／三顆飼料小碗與愛心（美味消化）／三芒小皇冠（冠冕輝光）；R3 滿溢珍珠的號角貝（豐收潮神）／(留空)／(留空)。
- **T3**：R1 閃亮魚鱗（靈鱗感應）／雙手托星（星輝祝禱）／漂浮愛心燈籠（溫柔保底）；R2 含閃電的煉金瓶（珊瑚催化）／鍛鎚與寶石（工坊巧手）／裝滿星珠的許願罐（祈願滿盈）；R3 噴彩虹的雙翼煉金瓶（虹霓造物主）／(留空)／(留空)。
- **T4**：R1 海洋腳蹼與加速箭頭（夥伴默契）／蝴蝶結雙愛心（流派共鳴）／花朵珊瑚拱門（箱庭祝福）；R2 戴指針的海星（勤勞海巡）／月池眠魚（星池連結）／四迷你寵剪影環繞星環（群星領航）；R3 全留空。
