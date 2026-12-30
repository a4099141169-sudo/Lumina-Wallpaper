/* Lumina Wallpaper Tank v3.1 - Modular Fish DNA Watercolor Composer
 * 12 body silhouettes x 8 fin styles x 10 gouache patterns x 8 head ornaments x 20 warm palettes.
 * Strictly yields to real ChatGPT PNG overrides whenever present.
 * Zero pure-black hard outlines, zero shadowBlur, zero emojis.
 */
(function (root) {
  "use strict";

  const PALETTES = [
    ["#FF9A56", "#F26E48", "#FFD49B", "#6C321E"],
    ["#56B6CC", "#2E789E", "#9CE8F0", "#1E465E"],
    ["#F69EC4", "#D8628E", "#FFD6E8", "#6C2E4A"],
    ["#FAD85E", "#D89A32", "#FFF0A2", "#68481A"],
    ["#74C498", "#36866A", "#B8F2D0", "#1E4E3E"],
    ["#9C78DC", "#5E449E", "#D4C2F8", "#382664"],
    ["#6E98D8", "#3A5EA4", "#B8D6FA", "#223664"],
    ["#F2846E", "#BA4E42", "#FFC4B4", "#5E2622"],
    ["#DCECF6", "#7AA4C8", "#F4FAFF", "#344E6A"],
    ["#E8C678", "#A87E38", "#FFF0C2", "#5C401E"],
    ["#5EC4B8", "#2E7E7C", "#B0F6EC", "#1A4C4E"],
    ["#E896B8", "#A44E78", "#FFD2E6", "#5E2A44"],
    ["#FF7F6E", "#CC4B4B", "#FFC2B2", "#5A2424"],
    ["#84B8E8", "#4A78B8", "#CBE6FF", "#223A5C"],
    ["#A8D882", "#5C9A4C", "#DCF4C0", "#2A4C24"],
    ["#F4B880", "#C47240", "#FFE2C0", "#5C321A"],
    ["#C698E2", "#7E56A8", "#EEDBFF", "#3E2656"],
    ["#68D4C2", "#2C8A88", "#C0FAF0", "#184648"],
    ["#F8C8DC", "#C87898", "#FFF0F6", "#5E3248"],
    ["#E8B256", "#AA6A28", "#FFE8A8", "#543414"]
  ];

  function hashId(str) {
    let h = 2166136261;
    const s = String(str || "fish");
    for (let i = 0; i < s.length; i++) {
      h ^= s.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return Math.abs(h);
  }

  function drawTailAndFins(ctx, finMode, finCol, secondaryCol, lineCol, isCrystal) {
    ctx.save();
    ctx.globalAlpha = isCrystal ? 0.68 : 0.88;
    const tg = ctx.createLinearGradient(16, 96, 102, 96);
    tg.addColorStop(0, finCol);
    tg.addColorStop(1, secondaryCol);
    ctx.fillStyle = tg;
    ctx.strokeStyle = isCrystal ? "#9EEFFF" : lineCol;
    ctx.lineWidth = 3.5;

    ctx.beginPath();
    switch (finMode % 8) {
      case 0: // Fan veil
        ctx.moveTo(92, 92);
        ctx.bezierCurveTo(44, 30, 12, 22, 16, 62);
        ctx.quadraticCurveTo(34, 96, 16, 130);
        ctx.bezierCurveTo(12, 170, 44, 162, 92, 100);
        break;
      case 1: // Forked swallow
        ctx.moveTo(88, 92);
        ctx.lineTo(22, 48);
        ctx.lineTo(52, 96);
        ctx.lineTo(22, 144);
        ctx.lineTo(88, 100);
        break;
      case 2: // Rounded paddle
        ctx.moveTo(94, 90);
        ctx.bezierCurveTo(54, 46, 20, 52, 26, 96);
        ctx.bezierCurveTo(20, 140, 54, 146, 94, 102);
        break;
      case 3: // Ribbon crescent
        ctx.moveTo(90, 92);
        ctx.bezierCurveTo(42, 24, 10, 18, 14, 54);
        ctx.quadraticCurveTo(44, 96, 14, 138);
        ctx.bezierCurveTo(10, 174, 42, 168, 90, 100);
        break;
      case 4: // Double butterfly tail
        ctx.moveTo(92, 92);
        ctx.bezierCurveTo(58, 36, 18, 42, 28, 78);
        ctx.quadraticCurveTo(48, 96, 28, 114);
        ctx.bezierCurveTo(18, 150, 58, 156, 92, 100);
        break;
      case 5: // Short stubby puff
        ctx.moveTo(96, 90);
        ctx.bezierCurveTo(64, 68, 42, 66, 46, 96);
        ctx.bezierCurveTo(42, 126, 64, 124, 96, 102);
        break;
      case 6: // Twin spear
        ctx.moveTo(90, 90);
        ctx.quadraticCurveTo(36, 36, 12, 60);
        ctx.lineTo(44, 96);
        ctx.lineTo(12, 132);
        ctx.quadraticCurveTo(36, 156, 90, 102);
        break;
      default: // Broad royal fan
        ctx.moveTo(94, 88);
        ctx.bezierCurveTo(50, 26, 18, 36, 20, 96);
        ctx.bezierCurveTo(18, 156, 50, 166, 94, 104);
        break;
    }
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    // Dorsal fin
    ctx.fillStyle = finCol;
    ctx.beginPath();
    if (finMode === 3 || finMode === 6) {
      ctx.moveTo(106, 62);
      ctx.bezierCurveTo(96, 12, 134, 8, 174, 52);
    } else if (finMode === 1 || finMode === 4) {
      ctx.moveTo(116, 56);
      ctx.quadraticCurveTo(148, 16, 184, 58);
    } else {
      ctx.moveTo(104, 58);
      ctx.bezierCurveTo(124, 18, 166, 20, 182, 58);
    }
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    // Pectoral fin
    ctx.beginPath();
    ctx.moveTo(154, 108);
    ctx.bezierCurveTo(132, 104, 116, 122, 126, 134);
    ctx.bezierCurveTo(142, 136, 154, 122, 154, 108);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();
    ctx.restore();
  }

  function defineBodySilhouette(ctx, bodyMode) {
    ctx.beginPath();
    switch (bodyMode % 12) {
      case 0: // Guppy round
        ctx.moveTo(220, 96);
        ctx.bezierCurveTo(200, 46, 118, 42, 86, 92);
        ctx.bezierCurveTo(86, 144, 188, 154, 220, 96);
        break;
      case 1: // Sleek tetra
        ctx.moveTo(228, 96);
        ctx.bezierCurveTo(206, 54, 118, 52, 74, 88);
        ctx.lineTo(74, 104);
        ctx.bezierCurveTo(118, 140, 206, 138, 228, 96);
        break;
      case 2: // Tall angelfish
        ctx.moveTo(222, 96);
        ctx.bezierCurveTo(192, 22, 104, 28, 84, 96);
        ctx.bezierCurveTo(104, 164, 192, 170, 222, 96);
        break;
      case 3: // Butterfly disc
        ctx.ellipse(154, 96, 66, 54, 0, 0, Math.PI * 2);
        break;
      case 4: // Chubby puffer
        ctx.ellipse(152, 98, 68, 50, 0, 0, Math.PI * 2);
        break;
      case 5: // Koi torpedo
        ctx.moveTo(226, 98);
        ctx.bezierCurveTo(206, 52, 126, 48, 80, 90);
        ctx.bezierCurveTo(78, 124, 142, 148, 226, 98);
        break;
      case 6: // Ryukin arch
        ctx.moveTo(220, 104);
        ctx.bezierCurveTo(200, 36, 116, 26, 86, 86);
        ctx.bezierCurveTo(78, 124, 118, 164, 178, 150);
        ctx.bezierCurveTo(204, 144, 218, 122, 220, 104);
        break;
      case 7: // Crescent moonfish
        ctx.moveTo(214, 96);
        ctx.bezierCurveTo(186, 26, 118, 26, 90, 96);
        ctx.bezierCurveTo(118, 166, 186, 166, 214, 96);
        break;
      case 8: // Ribbon dragonfish
        ctx.moveTo(228, 92);
        ctx.bezierCurveTo(192, 56, 118, 58, 72, 86);
        ctx.quadraticCurveTo(66, 98, 72, 108);
        ctx.bezierCurveTo(120, 134, 196, 132, 228, 92);
        break;
      case 9: // Whale-shark gentle giant
        ctx.moveTo(232, 98);
        ctx.bezierCurveTo(216, 52, 140, 44, 78, 88);
        ctx.lineTo(78, 106);
        ctx.bezierCurveTo(138, 146, 216, 142, 232, 98);
        break;
      case 10: // Manta diamond
        ctx.moveTo(222, 96);
        ctx.quadraticCurveTo(158, 36, 86, 96);
        ctx.quadraticCurveTo(158, 156, 222, 96);
        break;
      default: // Lantern teardrop
        ctx.moveTo(218, 98);
        ctx.bezierCurveTo(198, 40, 112, 42, 86, 92);
        ctx.bezierCurveTo(86, 148, 186, 160, 218, 98);
        break;
    }
    ctx.closePath();
  }

  function drawPattern(ctx, patternMode, pal, isCrystal, isShiny) {
    ctx.save();
    ctx.globalAlpha = isCrystal ? 0.45 : 0.46;
    const hi = isCrystal ? "#E6FBFF" : (pal.highlight || "#FFFDF4");
    const acc = pal.secondary || "#F26E48";

    switch (patternMode % 10) {
      case 0: // Vertical bars
        ctx.fillStyle = hi;
        for (const sx of [112, 146, 180]) ctx.fillRect(sx, 20, 12, 152);
        break;
      case 1: // Watercolor spots
        ctx.fillStyle = hi;
        for (const [cx, cy, r] of [[124, 76, 11], [156, 112, 9], [140, 62, 7], [176, 124, 8], [166, 78, 6]]) {
          ctx.beginPath();
          ctx.arc(cx, cy, r, 0, Math.PI * 2);
          ctx.fill();
        }
        break;
      case 2: // Soft belly wash
        ctx.fillStyle = hi;
        ctx.beginPath();
        ctx.ellipse(158, 134, 54, 22, -0.08, 0, Math.PI * 2);
        ctx.fill();
        break;
      case 3: // Koi marble patches
        ctx.fillStyle = acc;
        ctx.beginPath();
        ctx.ellipse(134, 76, 26, 18, 0.25, 0, Math.PI * 2);
        ctx.ellipse(180, 92, 20, 15, -0.2, 0, Math.PI * 2);
        ctx.fill();
        break;
      case 4: // Iridescent flank stripe
        ctx.strokeStyle = isShiny ? "#FFEFA6" : "#A4FAF4";
        ctx.lineWidth = 10;
        ctx.beginPath();
        ctx.moveTo(204, 88);
        ctx.quadraticCurveTo(148, 82, 86, 94);
        ctx.stroke();
        break;
      case 5: // Diagonal ribbons
        ctx.strokeStyle = hi;
        ctx.lineWidth = 7;
        for (const ox of [106, 138, 170]) {
          ctx.beginPath();
          ctx.moveTo(ox, 42);
          ctx.lineTo(ox + 22, 150);
          ctx.stroke();
        }
        break;
      case 6: // Crescent arcs
        ctx.strokeStyle = hi;
        ctx.lineWidth = 5;
        for (const ox of [118, 146, 174]) {
          ctx.beginPath();
          ctx.arc(ox, 96, 16, -0.8, 0.8);
          ctx.stroke();
        }
        break;
      case 7: // Galaxy speckles
        ctx.fillStyle = "#FFF8CC";
        for (let i = 0; i < 12; i++) {
          ctx.beginPath();
          ctx.arc(102 + (i * 19) % 104, 58 + (i * 29) % 76, 2.5 + (i % 3), 0, Math.PI * 2);
          ctx.fill();
        }
        break;
      case 8: // Floral petal blotches
        ctx.fillStyle = hi;
        for (let i = 0; i < 5; i++) {
          ctx.beginPath();
          ctx.ellipse(130 + i * 16, 86 + (i % 2) * 18, 10, 5.5, i * 0.6, 0, Math.PI * 2);
          ctx.fill();
        }
        break;
      default: // Dappled scales
        ctx.fillStyle = hi;
        for (let r = 0; r < 3; r++) {
          for (let c = 0; c < 4; c++) {
            ctx.beginPath();
            ctx.arc(108 + c * 22 + (r % 2) * 10, 68 + r * 22, 6, 0, Math.PI * 2);
            ctx.fill();
          }
        }
        break;
    }

    if (isCrystal) {
      ctx.globalAlpha = 0.34;
      ctx.fillStyle = "#FFFFFF";
      ctx.beginPath();
      ctx.moveTo(148, 42);
      ctx.lineTo(182, 84);
      ctx.lineTo(132, 118);
      ctx.closePath();
      ctx.fill();
    } else if (isShiny) {
      ctx.globalAlpha = 0.55;
      ctx.fillStyle = "#FFF7C4";
      for (const [sx, sy, sr] of [[126, 68, 4], [164, 108, 3.5], [148, 56, 3]]) {
        ctx.beginPath();
        ctx.arc(sx, sy, sr, 0, Math.PI * 2);
        ctx.fill();
      }
    }
    ctx.restore();
  }

  function drawOrnament(ctx, accMode, lineCol) {
    ctx.save();
    ctx.strokeStyle = lineCol;
    ctx.lineWidth = 2.2;
    switch (accMode % 8) {
      case 0: // Mini crown
        ctx.fillStyle = "#FFE694";
        ctx.beginPath();
        ctx.moveTo(156, 52);
        ctx.lineTo(162, 34);
        ctx.lineTo(170, 46);
        ctx.lineTo(178, 34);
        ctx.lineTo(182, 52);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
        break;
      case 1: // Coral antler
        ctx.strokeStyle = "#F29C92";
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.moveTo(172, 56);
        ctx.lineTo(178, 32);
        ctx.moveTo(176, 44);
        ctx.lineTo(188, 36);
        ctx.stroke();
        break;
      case 2: // Pearl crest
        ctx.fillStyle = "#FFF8EC";
        ctx.beginPath();
        ctx.arc(172, 48, 7, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        break;
      case 3: // Ribbon halo
        ctx.strokeStyle = "#FFF0A8";
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.ellipse(168, 36, 18, 5.5, -0.1, 0, Math.PI * 2);
        ctx.stroke();
        break;
      case 4: // Lotus leaf
        ctx.fillStyle = "#88D6A2";
        ctx.beginPath();
        ctx.ellipse(168, 46, 14, 7, -0.25, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        break;
      case 5: // Starlight gem
        ctx.fillStyle = "#A4F4FF";
        ctx.beginPath();
        ctx.moveTo(172, 30);
        ctx.lineTo(179, 44);
        ctx.lineTo(172, 54);
        ctx.lineTo(165, 44);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
        break;
      case 6: // Crystal spire
        ctx.fillStyle = "#DCF8FF";
        ctx.beginPath();
        ctx.moveTo(164, 52);
        ctx.lineTo(172, 26);
        ctx.lineTo(180, 52);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
        break;
      default: // Sakura blossom
        ctx.fillStyle = "#FFC8DE";
        for (let i = 0; i < 5; i++) {
          const a = (i * Math.PI * 2) / 5;
          ctx.beginPath();
          ctx.arc(172 + Math.cos(a) * 6, 46 + Math.sin(a) * 6, 4.2, 0, Math.PI * 2);
          ctx.fill();
        }
        ctx.fillStyle = "#FFE89A";
        ctx.beginPath();
        ctx.arc(172, 46, 3, 0, Math.PI * 2);
        ctx.fill();
        break;
    }
    ctx.restore();
  }

  function composeFishCanvas(spec, variant) {
    const seed = hashId(spec && spec.id);
    const pal = (spec && spec.palette) || {};
    const fb = PALETTES[seed % PALETTES.length];
    const primary = pal.primary || fb[0];
    const secondary = pal.secondary || fb[1];
    const fin = pal.fin || fb[2];
    const line = pal.line || fb[3];
    const bodyMode = seed % 12;
    const finMode = (seed >> 3) % 8;
    const patternMode = (seed >> 6) % 10;
    const accMode = (seed >> 9) % 8;

    const c = document.createElement("canvas");
    c.width = 256;
    c.height = 192;
    const ctx = c.getContext("2d");
    ctx.lineCap = "round";
    ctx.lineJoin = "round";

    const isCrystal = variant === "crystal";
    const isShiny = variant === "shiny";
    if (isCrystal) ctx.globalAlpha = 0.78;

    drawTailAndFins(ctx, finMode, fin, secondary, line, isCrystal);

    const grad = ctx.createRadialGradient(168, 70, 8, 148, 98, 92);
    grad.addColorStop(0, isCrystal ? "#FFFFFF" : (isShiny ? "#FFF9D8" : (pal.highlight || "#FFF8EE")));
    grad.addColorStop(0.42, primary);
    grad.addColorStop(1, secondary);
    defineBodySilhouette(ctx, bodyMode);
    ctx.fillStyle = grad;
    ctx.fill();

    ctx.save();
    defineBodySilhouette(ctx, bodyMode);
    ctx.clip();
    drawPattern(ctx, patternMode, pal, isCrystal, isShiny);
    ctx.restore();

    defineBodySilhouette(ctx, bodyMode);
    ctx.strokeStyle = isCrystal ? "#9EEFFF" : (isShiny ? "#FFE28A" : line);
    ctx.lineWidth = isShiny ? 4.4 : 3.9;
    ctx.stroke();

    // Soft top rim highlight
    ctx.fillStyle = "rgba(255, 250, 240, 0.48)";
    ctx.beginPath();
    ctx.ellipse(166, 68, 28, 8.5, -0.18, 0, Math.PI * 2);
    ctx.fill();

    // Expressive cute eye
    ctx.globalAlpha = 1.0;
    ctx.fillStyle = "#FFFDF8";
    ctx.strokeStyle = line;
    ctx.lineWidth = 2.8;
    ctx.beginPath();
    ctx.arc(188, 86, 13, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = "#3E2F2C";
    ctx.beginPath();
    ctx.arc(191, 87, 6.8, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#FFFFFF";
    ctx.beginPath();
    ctx.arc(193, 84, 2.8, 0, Math.PI * 2);
    ctx.fill();

    // Rare / themed ornament
    if (spec && (Number(spec.tier || 1) >= 4 || (spec.pavilion && spec.pavilion !== "base"))) {
      drawOrnament(ctx, accMode, isCrystal ? "#7AD6EA" : line);
    }
    return c;
  }

  root.LuminaFishDNA = {
    composeFishCanvas,
    PALETTES
  };
})(typeof globalThis !== "undefined" ? globalThis : this);
