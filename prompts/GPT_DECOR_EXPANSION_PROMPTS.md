# 微光深海桌布 — 新增 101 件裝飾品 ChatGPT 交接繪圖 Prompt 包

本文件收錄 `data/decor_catalog.json` 新增的 **101 件裝飾品**（原 72 件 → **173 件**），完全填補 **Lv.1–20 每級至少 2 件、Lv.21–150 每級至少 1 件** 的所有等級空窗。

## 交接放置與生效方式
1. 將每批 3×3 圖片下載後裁切成單張透明背景 PNG（建議 `512×512`，`substrate` 底砂建議 `1920×420` 或橫幅比例）。
2. 依表格檔名放入 `assets/decor/<id>.png`。
3. 重啟遊戲（或於遊戲內 **設定 → 重新掃描素材**），系統會自動熱載入實圖並取代色塊預覽。

## 統一畫風前綴 Prompt（每批複製時可連同整段貼給 ChatGPT）
```text
Create a clean 3x3 sprite sheet (3 columns x 3 rows, 9 isolated objects) on a pure flat white background with generous spacing between items and NO grid lines, NO borders, NO labels, NO text, NO watermarks.
Art style: Coral Island x Disney warm hand-painted storybook watercolor game asset, soft sunlit highlights, rounded cozy proportions, warm brown or deep-teal colored outlines (strictly NO pure black outlines, NO harsh neon, NO photorealism).
Perspective: gentle front-3/4 aquarium side view, flat resting bottom so each prop sits naturally on seafloor sand.
```

---

## Batch D01（Lv.2–Lv.10｜共 9 件）

| 格位 | 等級 | 檔名 (`assets/decor/`) | 名稱 | 圖層 | 套裝 |
| --- | --- | --- | --- | --- | --- |
| Top-Left | Lv.2 | `dec_reef_starfish_bed.png` | 海星柔沙小窩 | 前景（可自由拖曳） | 珊瑚和諧 (Lv.2–11) |
| Top-Center | Lv.3 | `dec_reef_shell_windchime.png` | 貝殼潮音風鈴 | 中景（可自由拖曳） | 珊瑚和諧 (Lv.2–11) |
| Top-Right | Lv.5 | `dec_reef_driftwood_bridge.png` | 漂流木小拱橋 | 中景（可自由拖曳） | 珊瑚和諧 (Lv.2–11) |
| Middle-Left | Lv.7 | `dec_reef_fan_coral.png` | 珊瑚粉柔海扇 | 中景（可自由拖曳） | 珊瑚和諧 (Lv.2–11) |
| Middle-Center | Lv.7 | `dec_reef_pearl_jar.png` | 微光珍珠許願瓶 | 前景（可自由拖曳） | 珊瑚和諧 (Lv.2–11) |
| Middle-Right | Lv.8 | `dec_reef_anchor_moss.png` | 青苔童話小錨 | 前景（可自由拖曳） | 珊瑚和諧 (Lv.2–11) |
| Bottom-Left | Lv.9 | `dec_reef_sea_urchin_pot.png` | 海膽釉彩花盆 | 前景（可自由拖曳） | 珊瑚和諧 (Lv.2–11) |
| Bottom-Center | Lv.10 | `dec_reef_lighthouse_mini.png` | 珊瑚島迷你燈塔 | 中景（可自由拖曳） | 珊瑚和諧 (Lv.2–11) |
| Bottom-Right | Lv.10 | `dec_reef_bubble_amphora.png` | 吐泡古陶小雙耳瓶 | 前景（可自由拖曳） | 珊瑚和諧 (Lv.2–11) |

```text
3x3 sprite sheet on pure white background, NO grid lines, NO text, NO pure black outlines, Coral Island x Disney warm hand-painted storybook watercolor aquarium props:
- Top-Left (海星柔沙小窩 / dec_reef_starfish_bed): cozy round pastel sand nest cradling three plump coral-pink and cream starfish with tiny shells.
- Top-Center (貝殼潮音風鈴 / dec_reef_shell_windchime): curved driftwood arch hung with delicate pastel scallop shells and glowing pearl droplets like a wind chime.
- Top-Right (漂流木小拱橋 / dec_reef_driftwood_bridge): cute arched sunlit driftwood bridge tufted with soft emerald moss and miniature orange barnacles.
- Middle-Left (珊瑚粉柔海扇 / dec_reef_fan_coral): graceful lacy coral-pink sea fan curving upward from a rounded sandy pebble base.
- Middle-Center (微光珍珠許願瓶 / dec_reef_pearl_jar): plump corked glass bottle half-buried in sand holding luminous pearl orbs and a tiny ribbon tag.
- Middle-Right (青苔童話小錨 / dec_reef_anchor_moss): friendly weathered bronze mini ship anchor draped in soft sea moss, daisy anemones, and tiny starfish.
- Bottom-Left (海膽釉彩花盆 / dec_reef_sea_urchin_pot): pastel turquoise ceramic planter shaped like a smooth sea urchin blooming with bright golden coral buds.
- Bottom-Center (珊瑚島迷你燈塔 / dec_reef_lighthouse_mini): charming miniature coral-red and cream striped island lighthouse on a rounded rocky reef islet with warm glowing lantern.
- Bottom-Right (吐泡古陶小雙耳瓶 / dec_reef_bubble_amphora): tilted cozy terracotta amphora jar sprouting tiny lime kelp leaves and pearlescent floating bubbles.
```

## Batch D02（Lv.11–Lv.19｜共 9 件）

| 格位 | 等級 | 檔名 (`assets/decor/`) | 名稱 | 圖層 | 套裝 |
| --- | --- | --- | --- | --- | --- |
| Top-Left | Lv.11 | `dec_reef_sand_coral.png` | 碎貝珊瑚細沙床 | 底砂（橫幅寬景） | 珊瑚和諧 (Lv.2–11) |
| Top-Center | Lv.11 | `dec_reef_mermaid_bench.png` | 珍珠貝殼休憩椅 | 中景（可自由拖曳） | 珊瑚和諧 (Lv.2–11) |
| Top-Right | Lv.12 | `dec_abyss_glow_mushrooms.png` | 螢光深海蕈叢 | 前景（可自由拖曳） | 深淵微光 (Lv.12–26) |
| Middle-Left | Lv.13 | `dec_abyss_lantern_reed.png` | 星燈搖曳海葦 | 前景（可自由拖曳） | 深淵微光 (Lv.12–26) |
| Middle-Center | Lv.15 | `dec_abyss_moon_shell.png` | 弦月夜光螺殼 | 中景（可自由拖曳） | 深淵微光 (Lv.12–26) |
| Middle-Right | Lv.17 | `dec_abyss_jelly_bell.png` | 幽藍水母玻璃鐘 | 中景（可自由拖曳） | 深淵微光 (Lv.12–26) |
| Bottom-Left | Lv.18 | `dec_abyss_obsidian_sand.png` | 星塵玄武柔沙床 | 底砂（橫幅寬景） | 深淵微光 (Lv.12–26) |
| Bottom-Center | Lv.18 | `dec_abyss_prism_geode.png` | 極光紫晶晶洞 | 前景（可自由拖曳） | 深淵微光 (Lv.12–26) |
| Bottom-Right | Lv.19 | `dec_abyss_pearl_brazier.png` | 月光珍珠燈台 | 前景（可自由拖曳） | 深淵微光 (Lv.12–26) |

```text
3x3 sprite sheet on pure white background, NO grid lines, NO text, NO pure black outlines, Coral Island x Disney warm hand-painted storybook watercolor aquarium props:
- Top-Left (碎貝珊瑚細沙床 / dec_reef_sand_coral): wide panoramic seabed ground strip of warm sunlit cream sand speckled with pastel pink coral pebbles and tiny spiral shells.
- Top-Center (珍珠貝殼休憩椅 / dec_reef_mermaid_bench): storybook seashell garden bench carved from a giant creamy scalloped clam on mossy driftwood legs.
- Top-Right (螢光深海蕈叢 / dec_abyss_glow_mushrooms): cluster of plump translucent cyan and lavender bioluminescent underwater mushrooms on a dark mossy stone.
- Middle-Left (星燈搖曳海葦 / dec_abyss_lantern_reed): slender curving teal reeds topped with glowing warm-gold paper-lantern seed pods drifting softly.
- Middle-Center (弦月夜光螺殼 / dec_abyss_moon_shell): cradling crescent-shaped pearlescent violet conch resting on a slate pillow holding a soft glowing moon pearl.
- Middle-Right (幽藍水母玻璃鐘 / dec_abyss_jelly_bell): ornate glowing bell stand shaped like a delicate cyan jellyfish dome casting gentle aqua light.
- Bottom-Left (星塵玄武柔沙床 / dec_abyss_obsidian_sand): wide panoramic deep-sea seabed ground strip of velvety twilight indigo sand twinkling with cyan crystal grains.
- Bottom-Center (極光紫晶晶洞 / dec_abyss_prism_geode): smooth rounded slate rock split open to reveal glowing pastel amethyst and aqua crystal points.
- Bottom-Right (月光珍珠燈台 / dec_abyss_pearl_brazier): low carved stone tripod basin cradling a warm luminous golden pearl orb with gentle rising sparkles.
```

## Batch D03（Lv.20–Lv.44｜共 9 件）

| 格位 | 等級 | 檔名 (`assets/decor/`) | 名稱 | 圖層 | 套裝 |
| --- | --- | --- | --- | --- | --- |
| Top-Left | Lv.20 | `dec_abyss_sunken_bell.png` | 深淵回音小銅鐘 | 中景（可自由拖曳） | 深淵微光 (Lv.12–26) |
| Top-Center | Lv.20 | `dec_abyss_star_arch.png` | 星光珊瑚拱廊 | 中景（可自由拖曳） | 深淵微光 (Lv.12–26) |
| Top-Right | Lv.22 | `dec_abyss_coral_candelabra.png` | 藍焰珊瑚燭台 | 中景（可自由拖曳） | 深淵微光 (Lv.12–26) |
| Middle-Left | Lv.24 | `dec_abyss_compass_stone.png` | 航海星盤界碑 | 前景（可自由拖曳） | 深淵微光 (Lv.12–26) |
| Middle-Center | Lv.25 | `dec_abyss_bubble_fountain.png` | 螢泉湧泡石盆 | 中景（可自由拖曳） | 深淵微光 (Lv.12–26) |
| Middle-Right | Lv.26 | `dec_abyss_veil_anemone.png` | 星紗長觸海葵 | 前景（可自由拖曳） | 深淵微光 (Lv.12–26) |
| Bottom-Left | Lv.42 | `dec_atlantis_sundial.png` | 日晷海潮石臺 | 中景（可自由拖曳） | 亞特蘭提斯 (Lv.42–47) |
| Bottom-Center | Lv.43 | `dec_atlantis_harp.png` | 失落珊瑚豎琴 | 前景（可自由拖曳） | 亞特蘭提斯 (Lv.42–47) |
| Bottom-Right | Lv.44 | `dec_atlantis_amphora_row.png` | 彩繪海浪古甕 | 前景（可自由拖曳） | 亞特蘭提斯 (Lv.42–47) |

```text
3x3 sprite sheet on pure white background, NO grid lines, NO text, NO pure black outlines, Coral Island x Disney warm hand-painted storybook watercolor aquarium props:
- Top-Left (深淵回音小銅鐘 / dec_abyss_sunken_bell): mossy antique brass diving bell resting upright on glowing coral with a soft warm window light inside.
- Top-Center (星光珊瑚拱廊 / dec_abyss_star_arch): graceful curved indigo coral arch inlaid with glowing star-shaped teal sea crystals and tiny hanging pearls.
- Top-Right (藍焰珊瑚燭台 / dec_abyss_coral_candelabra): branching midnight-teal coral candelabra holding five warm glowing floating pearl flames.
- Middle-Left (航海星盤界碑 / dec_abyss_compass_stone): round mossy stone stele engraved with a luminous brass compass rose and pale cyan runes.
- Middle-Center (螢泉湧泡石盆 / dec_abyss_bubble_fountain): tiered smooth deep-sea stone basin bubbling upward with shimmering aqua light pearls.
- Middle-Right (星紗長觸海葵 / dec_abyss_veil_anemone): lush pastel-violet sea anemone with flowing translucent starry tips swaying gently on dark pebbles.
- Bottom-Left (日晷海潮石臺 / dec_atlantis_sundial): sunken marble pedestal topped with an ornate golden marine sundial wrapped in delicate teal vines.
- Bottom-Center (失落珊瑚豎琴 / dec_atlantis_harp): graceful ancient gilded sea-harp strung with glowing aqua light cords resting on white marble.
- Bottom-Right (彩繪海浪古甕 / dec_atlantis_amphora_row): trio of rounded ancient blue-and-gold wave-patterned pottery urns nestled together on mossy tiles.
```

## Batch D04（Lv.45–Lv.59｜共 9 件）

| 格位 | 等級 | 檔名 (`assets/decor/`) | 名稱 | 圖層 | 套裝 |
| --- | --- | --- | --- | --- | --- |
| Top-Left | Lv.45 | `dec_atlantis_mosaic_arch.png` | 海馬馬賽克拱窗 | 中景（可自由拖曳） | 亞特蘭提斯 (Lv.42–47) |
| Top-Center | Lv.46 | `dec_atlantis_trident_plinth.png` | 金戟潮汐石座 | 中景（可自由拖曳） | 亞特蘭提斯 (Lv.42–47) |
| Top-Right | Lv.47 | `dec_atlantis_lantern_post.png` | 亞特蘭提斯海燈柱 | 前景（可自由拖曳） | 亞特蘭提斯 (Lv.42–47) |
| Middle-Left | Lv.49 | `dec_sakura_stone_lantern.png` | 粉櫻苔石燈籠 | 前景（可自由拖曳） | 櫻花庭園 (Lv.49–77) |
| Middle-Center | Lv.51 | `dec_sakura_torii_mini.png` | 水岸朱紅小鳥居 | 中景（可自由拖曳） | 櫻花庭園 (Lv.49–77) |
| Middle-Right | Lv.53 | `dec_sakura_tea_table.png` | 賞櫻原木茶几 | 前景（可自由拖曳） | 櫻花庭園 (Lv.49–77) |
| Bottom-Left | Lv.55 | `dec_sakura_bonsai_rock.png` | 粉霞垂枝櫻盆景 | 中景（可自由拖曳） | 櫻花庭園 (Lv.49–77) |
| Bottom-Center | Lv.57 | `dec_sakura_stepping_stones.png` | 踏瓣青石小徑 | 前景（可自由拖曳） | 櫻花庭園 (Lv.49–77) |
| Bottom-Right | Lv.59 | `dec_sakura_bamboo_spout.png` | 竹節清泉驚鹿 | 中景（可自由拖曳） | 櫻花庭園 (Lv.49–77) |

```text
3x3 sprite sheet on pure white background, NO grid lines, NO text, NO pure black outlines, Coral Island x Disney warm hand-painted storybook watercolor aquarium props:
- Top-Left (海馬馬賽克拱窗 / dec_atlantis_mosaic_arch): storybook weathered cream marble archway inlaid with shimmering turquoise and gold seahorse mosaic tiles.
- Top-Center (金戟潮汐石座 / dec_atlantis_trident_plinth): sculpted fluted stone plinth cradling a decorative rounded golden sea-trident emblem glowing softly.
- Top-Right (亞特蘭提斯海燈柱 / dec_atlantis_lantern_post): ornate sea-marble garden lamp post crowned with a glowing faceted turquoise crystal orb.
- Middle-Left (粉櫻苔石燈籠 / dec_sakura_stone_lantern): cute carved Japanese moss-covered stone garden lantern softly glowing warm amber with fallen sakura petals.
- Middle-Center (水岸朱紅小鳥居 / dec_sakura_torii_mini): charming miniature vermilion-red wooden torii gate dusted with drifting pastel pink cherry blossoms.
- Middle-Right (賞櫻原木茶几 / dec_sakura_tea_table): cozy low wooden tea tray set with two tiny celadon teacups, a plump teapot, and pink sakura petals.
- Bottom-Left (粉霞垂枝櫻盆景 / dec_sakura_bonsai_rock): gnarled warm-brown miniature cherry blossom bonsai blooming in lush clouds of soft pink petals on mossy rock.
- Bottom-Center (踏瓣青石小徑 / dec_sakura_stepping_stones): cluster of smooth rounded river stepping stones dusted with soft pink cherry petals and lush moss.
- Bottom-Right (竹節清泉驚鹿 / dec_sakura_bamboo_spout): cute mossy bamboo shishi-odoshi garden water spout pouring shimmering aqua droplets into a stone bowl.
```

## Batch D05（Lv.61–Lv.77｜共 9 件）

| 格位 | 等級 | 檔名 (`assets/decor/`) | 名稱 | 圖層 | 套裝 |
| --- | --- | --- | --- | --- | --- |
| Top-Left | Lv.61 | `dec_sakura_parasol.png` | 和紙櫻花晴傘 | 中景（可自由拖曳） | 櫻花庭園 (Lv.49–77) |
| Top-Center | Lv.63 | `dec_sakura_folding_screen.png` | 金箔花雲小屏風 | 中景（可自由拖曳） | 櫻花庭園 (Lv.49–77) |
| Top-Right | Lv.65 | `dec_sakura_koi_statue.png` | 祈願錦鯉石雕 | 前景（可自由拖曳） | 櫻花庭園 (Lv.49–77) |
| Middle-Left | Lv.67 | `dec_sakura_bridge_rail.png` | 朱欄花溪小橋 | 中景（可自由拖曳） | 櫻花庭園 (Lv.49–77) |
| Middle-Center | Lv.69 | `dec_sakura_paper_boat.png` | 花瓣祈福紙船 | 前景（可自由拖曳） | 櫻花庭園 (Lv.49–77) |
| Middle-Right | Lv.71 | `dec_sakura_wind_bell.png` | 玻璃櫻花風鈴架 | 前景（可自由拖曳） | 櫻花庭園 (Lv.49–77) |
| Bottom-Left | Lv.73 | `dec_sakura_petal_cushion.png` | 絲綢落櫻坐墊 | 前景（可自由拖曳） | 櫻花庭園 (Lv.49–77) |
| Bottom-Center | Lv.76 | `dec_sakura_moon_gate.png` | 櫻影圓月石門 | 中景（可自由拖曳） | 櫻花庭園 (Lv.49–77) |
| Bottom-Right | Lv.77 | `dec_sakura_lotus_basin.png` | 白蓮映櫻水鉢 | 前景（可自由拖曳） | 櫻花庭園 (Lv.49–77) |

```text
3x3 sprite sheet on pure white background, NO grid lines, NO text, NO pure black outlines, Coral Island x Disney warm hand-painted storybook watercolor aquarium props:
- Top-Left (和紙櫻花晴傘 / dec_sakura_parasol): delicate open pastel-pink Japanese oil-paper parasol decorated with golden blossom motifs tilted gently.
- Top-Center (金箔花雲小屏風 / dec_sakura_folding_screen): miniature three-panel gilded cream folding screen painted with soft rolling clouds and cherry branches.
- Top-Right (祈願錦鯉石雕 / dec_sakura_koi_statue): cute plump sculpted pale-stone koi fish figurine draped in soft pink blossoms on a lotus plinth.
- Middle-Left (朱欄花溪小橋 / dec_sakura_bridge_rail): curved storybook vermilion wooden garden bridge railing adorned with tiny brass giboshi caps and petals.
- Middle-Center (花瓣祈福紙船 / dec_sakura_paper_boat): delicate folded cream-and-pink paper wish boat holding a tiny glowing amber candle and sakura petal.
- Middle-Right (玻璃櫻花風鈴架 / dec_sakura_wind_bell): bent bamboo stand hanging a translucent hand-painted cherry blossom glass wind bell with silk tassel.
- Bottom-Left (絲綢落櫻坐墊 / dec_sakura_petal_cushion): plump quilted pastel-rose silk garden cushion with tiny golden corner tassels resting on mossy stone.
- Bottom-Center (櫻影圓月石門 / dec_sakura_moon_gate): graceful circular pale-stone garden moon gate framed by arching pink cherry blossom twigs.
- Bottom-Right (白蓮映櫻水鉢 / dec_sakura_lotus_basin): carved mossy granite water basin floating two pastel pink lotus blossoms and drifting cherry petals.
```

## Batch D06（Lv.79–Lv.90｜共 9 件）

| 格位 | 等級 | 檔名 (`assets/decor/`) | 名稱 | 圖層 | 套裝 |
| --- | --- | --- | --- | --- | --- |
| Top-Left | Lv.79 | `dec_nebula_star_lantern.png` | 星紗提燈架 | 前景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Top-Center | Lv.80 | `dec_nebula_moon_cradle.png` | 彎月絨星搖床 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Top-Right | Lv.83 | `dec_nebula_prism_pylon.png` | 虹光棱晶塔 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Middle-Left | Lv.84 | `dec_nebula_comet_vase.png` | 彗尾琉璃瓶 | 前景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Middle-Center | Lv.85 | `dec_nebula_astro_globe.png` | 星穹渾天儀 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Middle-Right | Lv.87 | `dec_nebula_cloud_tuft.png` | 暮紫星雲軟墊 | 前景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Bottom-Left | Lv.88 | `dec_nebula_sundial_ring.png` | 銀河刻度石環 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Bottom-Center | Lv.89 | `dec_nebula_meteor_bowl.png` | 流星碎片祈碗 | 前景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Bottom-Right | Lv.90 | `dec_nebula_celestial_arch.png` | 紫霞星輝拱門 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |

```text
3x3 sprite sheet on pure white background, NO grid lines, NO text, NO pure black outlines, Coral Island x Disney warm hand-painted storybook watercolor aquarium props:
- Top-Left (星紗提燈架 / dec_nebula_star_lantern): delicate gilded curved stand holding a glowing star-shaped glass lantern filled with pale nebula dust.
- Top-Center (彎月絨星搖床 / dec_nebula_moon_cradle): plump sculpted pearl-gold crescent moon cradle nested with tiny glowing indigo star pillows.
- Top-Right (虹光棱晶塔 / dec_nebula_prism_pylon): sleek floating pastel-teal crystal obelisk encircled by delicate golden orbital rings.
- Middle-Left (彗尾琉璃瓶 / dec_nebula_comet_vase): swirling translucent lavender-and-gold glass vase cradling luminous miniature comet sparks.
- Middle-Center (星穹渾天儀 / dec_nebula_astro_globe): ornate storybook brass armillary sphere rotating delicately around a glowing pale aqua planet pearl.
- Middle-Right (暮紫星雲軟墊 / dec_nebula_cloud_tuft): fluffy sculpted pastel-magenta and indigo nebula cloud cushion speckled with tiny golden stars.
- Bottom-Left (銀河刻度石環 / dec_nebula_sundial_ring): weathered sapphire stone ring engraved with dainty golden constellation dots on a mossy base.
- Bottom-Center (流星碎片祈碗 / dec_nebula_meteor_bowl): ceramic indigo pedestal bowl holding glowing rounded amber and aqua meteorite pebbles.
- Bottom-Right (紫霞星輝拱門 / dec_nebula_celestial_arch): tall curved astral archway woven from luminous violet coral vines and dangling golden star charms.
```

## Batch D07（Lv.92–Lv.102｜共 9 件）

| 格位 | 等級 | 檔名 (`assets/decor/`) | 名稱 | 圖層 | 套裝 |
| --- | --- | --- | --- | --- | --- |
| Top-Left | Lv.92 | `dec_nebula_nebula_hourglass.png` | 星砂時光沙漏 | 前景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Top-Center | Lv.93 | `dec_nebula_aurora_ribbon.png` | 極光絲帶花拱 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Top-Right | Lv.94 | `dec_nebula_star_fountain.png` | 星瀑微光泉 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Middle-Left | Lv.95 | `dec_nebula_constellation_scroll.png` | 星座繪卷石匣 | 前景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Middle-Center | Lv.97 | `dec_nebula_saturn_orb.png` | 環星水晶浮球 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Middle-Right | Lv.98 | `dec_nebula_void_tulip.png` | 夜光琉璃鬱金香 | 前景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Bottom-Left | Lv.99 | `dec_nebula_telescope_mini.png` | 珊瑚島迷你星鏡 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Bottom-Center | Lv.100 | `dec_nebula_galaxy_gate.png` | 百級星門慶典碑 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Bottom-Right | Lv.102 | `dec_nebula_quasar_lamp.png` | 類星暖金燭盞 | 前景（可自由拖曳） | 星雲虛空 (Lv.79–149) |

```text
3x3 sprite sheet on pure white background, NO grid lines, NO text, NO pure black outlines, Coral Island x Disney warm hand-painted storybook watercolor aquarium props:
- Top-Left (星砂時光沙漏 / dec_nebula_nebula_hourglass): gilded miniature hourglass filled with shimmering lavender and gold stardust sand.
- Top-Center (極光絲帶花拱 / dec_nebula_aurora_ribbon): graceful twisting glass ribbon sculpture shimmering in soft mint-teal and orchid aurora gradients.
- Top-Right (星瀑微光泉 / dec_nebula_star_fountain): tiered indigo porcelain fountain spilling glowing liquid starlight into a tranquil circular pool.
- Middle-Left (星座繪卷石匣 / dec_nebula_constellation_scroll): unrolled gilded parchment scroll resting on a carved slate lectern depicting tiny connected gold stars.
- Middle-Center (環星水晶浮球 / dec_nebula_saturn_orb): pastel aqua ringed miniature planet sculpture hovering above a neat brass crescent base.
- Middle-Right (夜光琉璃鬱金香 / dec_nebula_void_tulip): trio of delicate translucent magenta crystal tulip blooms with warm golden glowing stamens.
- Bottom-Left (珊瑚島迷你星鏡 / dec_nebula_telescope_mini): cute storybook brass astronomical telescope on a tiny wooden tripod pointed gently upward.
- Bottom-Center (百級星門慶典碑 / dec_nebula_galaxy_gate): grand celebratory storybook celestial doorway framed in gilded stars, violet ribbons, and glowing pearls.
- Bottom-Right (類星暖金燭盞 / dec_nebula_quasar_lamp): ornate star-base oil lamp emitting a cozy golden nebula flame with tiny orbiting sparkles.
```

## Batch D08（Lv.103–Lv.113｜共 9 件）

| 格位 | 等級 | 檔名 (`assets/decor/`) | 名稱 | 圖層 | 套裝 |
| --- | --- | --- | --- | --- | --- |
| Top-Left | Lv.103 | `dec_nebula_crystal_lyre.png` | 星弦晶石七絃琴 | 前景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Top-Center | Lv.104 | `dec_nebula_lunar_pond.png` | 倒影月華石池 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Top-Right | Lv.105 | `dec_nebula_zodiac_pillar.png` | 十二宮星紋方柱 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Middle-Left | Lv.107 | `dec_nebula_star_jar.png` | 銀河螢火許願罐 | 前景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Middle-Center | Lv.108 | `dec_nebula_eclipse_arch.png` | 日蝕金環石拱 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Middle-Right | Lv.109 | `dec_nebula_opal_coral.png` | 蛋白石銀河珊瑚 | 前景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Bottom-Left | Lv.110 | `dec_nebula_astro_compass.png` | 星海領航羅盤台 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Bottom-Center | Lv.112 | `dec_nebula_cosmos_bonsai.png` | 星雲水晶盆栽 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Bottom-Right | Lv.113 | `dec_nebula_comet_chime.png` | 慧星垂珠風鈴 | 前景（可自由拖曳） | 星雲虛空 (Lv.79–149) |

```text
3x3 sprite sheet on pure white background, NO grid lines, NO text, NO pure black outlines, Coral Island x Disney warm hand-painted storybook watercolor aquarium props:
- Top-Left (星弦晶石七絃琴 / dec_nebula_crystal_lyre): compact translucent sapphire crystal lyre strung with glowing pale-gold stardust chords.
- Top-Center (倒影月華石池 / dec_nebula_lunar_pond): shallow sculpted obsidian-teal mirror basin reflecting a miniature glowing crescent moon.
- Top-Right (十二宮星紋方柱 / dec_nebula_zodiac_pillar): slender chamfered indigo marble pillar adorned with cute embossed gold zodiac sparkles.
- Middle-Left (銀河螢火許願罐 / dec_nebula_star_jar): round glass mason jar with golden lid containing swirling lavender mist and luminous star fireflies.
- Middle-Center (日蝕金環石拱 / dec_nebula_eclipse_arch): smooth circular dark-indigo arch rimmed with a warm glowing solar-eclipse gold halo.
- Middle-Right (蛋白石銀河珊瑚 / dec_nebula_opal_coral): iridescent pastel opal-pink and cyan branching coral sparkling softly like crushed stardust.
- Bottom-Left (星海領航羅盤台 / dec_nebula_astro_compass): ornate circular brass and sapphire compass table inlaid with tiny glowing star needles.
- Bottom-Center (星雲水晶盆栽 / dec_nebula_cosmos_bonsai): whimsical miniature crystal tree whose fluffy canopy glows in soft lavender, peach, and teal nebula hues.
- Bottom-Right (慧星垂珠風鈴 / dec_nebula_comet_chime): tiny crescent brass rack dangling shimmering crystal comet drops and golden star discs.
```

## Batch D09（Lv.114–Lv.124｜共 9 件）

| 格位 | 等級 | 檔名 (`assets/decor/`) | 名稱 | 圖層 | 套裝 |
| --- | --- | --- | --- | --- | --- |
| Top-Left | Lv.114 | `dec_nebula_void_shell.png` | 虛空幻彩硨磲 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Top-Center | Lv.115 | `dec_nebula_starlight_rug.png` | 織星絨花石毯 | 前景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Top-Right | Lv.117 | `dec_nebula_aurora_vase.png` | 極光旋紋雙耳瓶 | 前景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Middle-Left | Lv.118 | `dec_nebula_planet_mobile.png` | 行星微光吊飾架 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Middle-Center | Lv.119 | `dec_nebula_nova_crystal.png` | 新星綻放簇晶 | 前景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Middle-Right | Lv.120 | `dec_nebula_celestial_pavilion.png` | 星穹琉璃小涼亭 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Bottom-Left | Lv.122 | `dec_nebula_moon_mirror.png` | 朔望月影梳妝鏡 | 前景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Bottom-Center | Lv.123 | `dec_nebula_drift_starboat.png` | 星航彎月小帆船 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Bottom-Right | Lv.124 | `dec_nebula_ether_anemone.png` | 乙太星芒海葵 | 前景（可自由拖曳） | 星雲虛空 (Lv.79–149) |

```text
3x3 sprite sheet on pure white background, NO grid lines, NO text, NO pure black outlines, Coral Island x Disney warm hand-painted storybook watercolor aquarium props:
- Top-Left (虛空幻彩硨磲 / dec_nebula_void_shell): open giant cosmic scalloped clam shell shimmering violet and cradling a glowing nebula galaxy orb.
- Top-Center (織星絨花石毯 / dec_nebula_starlight_rug): plump scalloped indigo woven seafloor mat embroidered with delicate golden constellation lines.
- Top-Right (極光旋紋雙耳瓶 / dec_nebula_aurora_vase): graceful pale-aqua ceramic vase painted with swirling pastel aurora waves and tiny golden stars.
- Middle-Left (行星微光吊飾架 / dec_nebula_planet_mobile): curving brass stand suspending five cute colorful miniature glass planets and golden moons.
- Middle-Center (新星綻放簇晶 / dec_nebula_nova_crystal): bursting bouquet of pastel rose, amber, and violet starlight crystal spires on a rounded dark stone.
- Middle-Right (星穹琉璃小涼亭 / dec_nebula_celestial_pavilion): tiny ornate domed storybook gazebo with sapphire-glass roof and glowing golden eaves lanterns.
- Bottom-Left (朔望月影梳妝鏡 / dec_nebula_moon_mirror): compact gilded crescent-framed vanity mirror reflecting soft shimmering pastel aqua sky light.
- Bottom-Center (星航彎月小帆船 / dec_nebula_drift_starboat): dreamy miniature crescent-shaped wooden boat with a glowing pastel-teal starlit silk sail.
- Bottom-Right (乙太星芒海葵 / dec_nebula_ether_anemone): soft plump glowing violet-pink anemone whose rounded tips twinkle with miniature gold starlight.
```

## Batch D10（Lv.125–Lv.135｜共 9 件）

| 格位 | 等級 | 檔名 (`assets/decor/`) | 名稱 | 圖層 | 套裝 |
| --- | --- | --- | --- | --- | --- |
| Top-Left | Lv.125 | `dec_nebula_chronos_ring.png` | 星軌永恆時鐘環 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Top-Center | Lv.127 | `dec_nebula_stardust_cushion.png` | 流光星屑臥枕 | 前景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Top-Right | Lv.128 | `dec_nebula_galactic_arch.png` | 雙星纏繞拱廊 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Middle-Left | Lv.129 | `dec_nebula_halo_clam.png` | 聖環星珠貝座 | 前景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Middle-Center | Lv.130 | `dec_nebula_prism_gazebo.png` | 虹影星幕圓頂 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Middle-Right | Lv.132 | `dec_nebula_star_bookstand.png` | 星語古書立架 | 前景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Bottom-Left | Lv.133 | `dec_nebula_pulsar_tower.png` | 脈衝微光燈塔 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Bottom-Center | Lv.134 | `dec_nebula_dawn_lotus.png` | 曙光星雲蓮燈 | 前景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Bottom-Right | Lv.135 | `dec_nebula_void_bridge.png` | 星河浮石拱橋 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |

```text
3x3 sprite sheet on pure white background, NO grid lines, NO text, NO pure black outlines, Coral Island x Disney warm hand-painted storybook watercolor aquarium props:
- Top-Left (星軌永恆時鐘環 / dec_nebula_chronos_ring): storybook floating gilded clock dial ring framed in teal nebula swirls with delicate crescent hands.
- Top-Center (流光星屑臥枕 / dec_nebula_stardust_cushion): cozy plush indigo-velvet seafloor pillow stitched with pearl borders and dangling golden star tassels.
- Top-Right (雙星纏繞拱廊 / dec_nebula_galactic_arch): intertwined golden and pastel-teal coral twin-helix arch crowned with a glowing twin star emblem.
- Middle-Left (聖環星珠貝座 / dec_nebula_halo_clam): small ornate golden scallop pedestal displaying a luminous white pearl encircled by a tiny gold halo.
- Middle-Center (虹影星幕圓頂 / dec_nebula_prism_gazebo): delicate open dome trellis draped in iridescent pastel pink-cyan star curtains and hanging pearls.
- Middle-Right (星語古書立架 / dec_nebula_star_bookstand): cute carved brass lectern displaying an open glowing celestial storybook with sparkling pages.
- Bottom-Left (脈衝微光燈塔 / dec_nebula_pulsar_tower): graceful spiral crystalline teal spire topped with a cozy warm-gold rotating starlight beacon.
- Bottom-Center (曙光星雲蓮燈 / dec_nebula_dawn_lotus): blooming translucent peach-and-lavender lotus lamp glowing softly from a luminous golden heart.
- Bottom-Right (星河浮石拱橋 / dec_nebula_void_bridge): charming arched bridge of smooth iridescent sapphire stepping stones linked by delicate gold star rails.
```

## Batch D11（Lv.137–Lv.147｜共 9 件）

| 格位 | 等級 | 檔名 (`assets/decor/`) | 名稱 | 圖層 | 套裝 |
| --- | --- | --- | --- | --- | --- |
| Top-Left | Lv.137 | `dec_nebula_comet_cage.png` | 捕星琉璃花籠 | 前景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Top-Center | Lv.138 | `dec_nebula_nebula_well.png` | 星穹許願古井 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Top-Right | Lv.139 | `dec_nebula_orbit_stones.png` | 星軌懸浮卵石 | 前景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Middle-Left | Lv.140 | `dec_nebula_astral_fountain.png` | 星海雙魚噴泉 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Middle-Center | Lv.142 | `dec_nebula_crown_pedestal.png` | 星冠寶光石台 | 前景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Middle-Right | Lv.143 | `dec_nebula_aurora_gate.png` | 極光幻彩雙門 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Bottom-Left | Lv.144 | `dec_nebula_star_cradle.png` | 夢星織網吊床 | 前景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Bottom-Center | Lv.145 | `dec_nebula_zenith_spire.png` | 天頂星芒方尖碑 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Bottom-Right | Lv.147 | `dec_nebula_galaxy_lantern.png` | 星海蓮舟長燈 | 前景（可自由拖曳） | 星雲虛空 (Lv.79–149) |

```text
3x3 sprite sheet on pure white background, NO grid lines, NO text, NO pure black outlines, Coral Island x Disney warm hand-painted storybook watercolor aquarium props:
- Top-Left (捕星琉璃花籠 / dec_nebula_comet_cage): decorative rounded gold filigree lantern cage enclosing a smiling floating pale-gold star wisp.
- Top-Center (星穹許願古井 / dec_nebula_nebula_well): storybook rounded marble wishing well filled with swirling violet-aqua starry water and brass roof.
- Top-Right (星軌懸浮卵石 / dec_nebula_orbit_stones): trio of smooth rounded indigo pebbles floating gently above a carved base wrapped in glowing gold rings.
- Middle-Left (星海雙魚噴泉 / dec_nebula_astral_fountain): ornate tiered sea-marble fountain featuring twin playful golden koi arches pouring aqua starlight.
- Middle-Center (星冠寶光石台 / dec_nebula_crown_pedestal): velvet-topped carved ivory pedestal showcasing a delicate decorative miniature golden starlight crown.
- Middle-Right (極光幻彩雙門 / dec_nebula_aurora_gate): twin curving pale-jade and gold celestial garden doors opening onto a softly glowing aurora curtain.
- Bottom-Left (夢星織網吊床 / dec_nebula_star_cradle): cozy miniature woven pearlescent star-net hammock hung between two cute glowing violet coral posts.
- Bottom-Center (天頂星芒方尖碑 / dec_nebula_zenith_spire): tall rounded-edge astral obelisk etched with twinkling golden constellations and a floating prism cap.
- Bottom-Right (星海蓮舟長燈 / dec_nebula_galaxy_lantern): graceful curved gilded lantern boat holding three warm glowing pastel nebula pearl spheres.
```

## Batch D12（Lv.148–Lv.149｜共 2 件）

| 格位 | 等級 | 檔名 (`assets/decor/`) | 名稱 | 圖層 | 套裝 |
| --- | --- | --- | --- | --- | --- |
| Top-Left | Lv.148 | `dec_nebula_supernova_arch.png` | 璨星繁花凱旋門 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |
| Top-Center | Lv.149 | `dec_nebula_eternal_prism.png` | 永恆星潮寶冠碑 | 中景（可自由拖曳） | 星雲虛空 (Lv.79–149) |

```text
Horizontal strip (2 isolated items, generous spacing) on pure white background, NO grid lines, NO text, NO pure black outlines, Coral Island x Disney warm hand-painted storybook watercolor aquarium props:
- Top-Left (璨星繁花凱旋門 / dec_nebula_supernova_arch): lush celebratory floral coral archway studded with pastel crystals, gold stars, and silky aqua drapes.
- Top-Center (永恆星潮寶冠碑 / dec_nebula_eternal_prism): grand luminous pearlescent prism monument framed by orbiting golden moons and shimmering reef blossoms.
```

