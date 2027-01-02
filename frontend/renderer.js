/* Lumina Wallpaper Tank - PixiJS WebGL Controller & Watercolor Fallback Generator
 * Aesthetic: Warm cozy 2D hand-painted gouache.
 * STRICTLY ZERO pure-black hard outlines, ZERO shadowBlur, ZERO emojis.
 */
(function (root) {
  "use strict";

  function clamp(v, lo, hi) {
    return Math.max(lo, Math.min(hi, v));
  }

  function applyGouacheWash(ctx, w, h, color, count) {
    ctx.save();
    ctx.globalAlpha = 0.09;
    ctx.fillStyle = color;
    for (let i = 0; i < count; i++) {
      const rx = ((i * 73 + 17) % 100) * 0.01 * w;
      const ry = ((i * 41 + 23) % 100) * 0.01 * h;
      const rad = 6 + (i % 5) * 4;
      ctx.beginPath();
      ctx.ellipse(rx, ry, rad, rad * 0.6, (i * 0.7) % Math.PI, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  }

  function buildMarineFaunaFallbackCanvas(spec) {
    const tpl = (spec && spec.body_template) || "fauna_shrimp";
    const pal = (spec && spec.palette) || {};
    const primary = pal.primary || "#EC6E54";
    const secondary = pal.secondary || "#FBE8DC";
    const finCol = pal.fin || "#FFD2C0";
    const lineCol = pal.line || "#5C2E26";
    const hiCol = pal.highlight || "#FFFDF8";
    const glowCol = pal.glow || "#FFE4C8";

    const W = 256;
    const H = 192;
    const c = document.createElement("canvas");
    c.width = W;
    c.height = H;
    const ctx = c.getContext("2d");
    ctx.lineCap = "round";
    ctx.lineJoin = "round";

    const drawCuteEye = (ex, ey, r) => {
      ctx.fillStyle = "#FFFDF8";
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 2.6;
      ctx.beginPath();
      ctx.arc(ex, ey, r, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = "#3E2F2C";
      ctx.beginPath();
      ctx.arc(ex + r * 0.2, ey + r * 0.05, r * 0.56, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#FFFDF6";
      ctx.beginPath();
      ctx.arc(ex + r * 0.36, ey - r * 0.24, r * 0.26, 0, Math.PI * 2);
      ctx.fill();
    };

    if (tpl === "fauna_shrimp" || tpl === "fauna_lobster") {
      // Swept graceful antennae
      ctx.strokeStyle = finCol;
      ctx.lineWidth = 3.2;
      ctx.beginPath();
      ctx.moveTo(186, 86);
      ctx.bezierCurveTo(222, 48, 240, 34, 248, 42);
      ctx.moveTo(190, 96);
      ctx.bezierCurveTo(226, 78, 244, 72, 246, 88);
      ctx.stroke();
      // Tail fan
      ctx.fillStyle = finCol;
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 3.4;
      ctx.beginPath();
      ctx.moveTo(56, 114);
      ctx.lineTo(22, 92);
      ctx.lineTo(20, 118);
      ctx.lineTo(36, 134);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      // Walking legs
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 3.2;
      for (let i = 0; i < 4; i++) {
        const lx = 104 + i * 20;
        ctx.beginPath();
        ctx.moveTo(lx, 126);
        ctx.lineTo(lx + 4, 148);
        ctx.lineTo(lx - 4, 158);
        ctx.stroke();
      }
      // Segmented arched body
      const sg = ctx.createLinearGradient(56, 76, 200, 128);
      sg.addColorStop(0, primary);
      sg.addColorStop(0.55, secondary);
      sg.addColorStop(1, primary);
      ctx.fillStyle = sg;
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 3.8;
      ctx.beginPath();
      ctx.moveTo(52, 118);
      ctx.bezierCurveTo(84, 62, 162, 60, 202, 98);
      ctx.bezierCurveTo(188, 128, 114, 138, 52, 118);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      // Gentle shell band highlights
      ctx.strokeStyle = hiCol;
      ctx.globalAlpha = 0.65;
      ctx.lineWidth = 3.0;
      for (const bx of [98, 126, 154]) {
        ctx.beginPath();
        ctx.moveTo(bx, 78);
        ctx.quadraticCurveTo(bx - 6, 102, bx + 4, 124);
        ctx.stroke();
      }
      ctx.globalAlpha = 1.0;
      if (tpl === "fauna_lobster") {
        ctx.fillStyle = secondary;
        ctx.strokeStyle = lineCol;
        ctx.lineWidth = 3.2;
        ctx.beginPath();
        ctx.ellipse(214, 118, 18, 10, 0.25, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      }
      drawCuteEye(184, 92, 9);
    } else if (tpl === "fauna_crab") {
      // Legs
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 5.0;
      for (const side of [-1, 1]) {
        for (let i = 0; i < 3; i++) {
          ctx.beginPath();
          ctx.moveTo(128 + side * 42, 112 + i * 8);
          ctx.lineTo(128 + side * (72 + i * 6), 124 + i * 10);
          ctx.lineTo(128 + side * (80 + i * 4), 152 + i * 4);
          ctx.stroke();
        }
      }
      // Expressive waving pincers
      ctx.fillStyle = finCol;
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 3.6;
      ctx.beginPath();
      ctx.ellipse(62, 82, 22, 16, -0.45, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.beginPath();
      ctx.ellipse(196, 76, 26, 18, 0.42, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      // Round cozy carapace
      const cg = ctx.createRadialGradient(118, 86, 10, 128, 108, 64);
      cg.addColorStop(0, hiCol);
      cg.addColorStop(0.45, primary);
      cg.addColorStop(1, secondary);
      ctx.fillStyle = cg;
      ctx.beginPath();
      ctx.ellipse(128, 110, 56, 38, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      // Cute eye stalks
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.moveTo(106, 78);
      ctx.lineTo(102, 58);
      ctx.moveTo(150, 78);
      ctx.lineTo(154, 58);
      ctx.stroke();
      drawCuteEye(102, 54, 10);
      drawCuteEye(154, 54, 10);
      // Warm blush
      ctx.fillStyle = "rgba(248, 148, 148, 0.36)";
      ctx.beginPath();
      ctx.ellipse(98, 118, 9, 5, 0, 0, Math.PI * 2);
      ctx.ellipse(158, 118, 9, 5, 0, 0, Math.PI * 2);
      ctx.fill();
    } else if (tpl === "fauna_garden_eel") {
      // Vertical shy garden eel rising cleanly from bottom edge
      const eg = ctx.createLinearGradient(104, 24, 152, 190);
      eg.addColorStop(0, hiCol);
      eg.addColorStop(0.35, primary);
      eg.addColorStop(1, secondary);
      ctx.fillStyle = eg;
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 3.6;
      ctx.beginPath();
      ctx.moveTo(114, 190);
      ctx.bezierCurveTo(108, 134, 128, 92, 118, 44);
      ctx.bezierCurveTo(118, 20, 148, 18, 154, 42);
      ctx.bezierCurveTo(158, 62, 144, 108, 144, 190);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      // Signature spots
      ctx.fillStyle = secondary;
      ctx.globalAlpha = 0.7;
      for (const [sx, sy, sr] of [[126, 72, 4.5], [138, 98, 5], [124, 128, 4.8], [134, 156, 4.2]]) {
        ctx.beginPath();
        ctx.arc(sx, sy, sr, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.globalAlpha = 1.0;
      drawCuteEye(140, 38, 7.5);
    } else if (tpl === "fauna_turtle") {
      // Front & rear graceful flippers
      ctx.fillStyle = finCol;
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 3.6;
      ctx.beginPath();
      ctx.ellipse(158, 132, 34, 13, 0.42, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.beginPath();
      ctx.ellipse(72, 128, 22, 10, -0.35, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      // Head
      ctx.fillStyle = finCol;
      ctx.beginPath();
      ctx.ellipse(204, 102, 26, 17, -0.06, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      // Domed gouache carapace
      const tg = ctx.createRadialGradient(116, 72, 12, 126, 98, 76);
      tg.addColorStop(0, hiCol);
      tg.addColorStop(0.45, primary);
      tg.addColorStop(1, secondary);
      ctx.fillStyle = tg;
      ctx.beginPath();
      ctx.moveTo(58, 118);
      ctx.bezierCurveTo(66, 42, 174, 42, 188, 116);
      ctx.quadraticCurveTo(124, 132, 58, 118);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      // Scute arcs
      ctx.strokeStyle = hiCol;
      ctx.globalAlpha = 0.46;
      ctx.lineWidth = 2.6;
      ctx.beginPath();
      ctx.arc(124, 92, 26, Math.PI * 1.1, Math.PI * 1.9);
      ctx.stroke();
      ctx.globalAlpha = 1.0;
      drawCuteEye(212, 96, 8.5);
    } else if (tpl === "fauna_manta") {
      // Flowing tail whip
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 5;
      ctx.beginPath();
      ctx.moveTo(78, 98);
      ctx.quadraticCurveTo(42, 104, 18, 122);
      ctx.stroke();
      // Wide sweeping diamond wings
      const mg = ctx.createLinearGradient(68, 42, 212, 146);
      mg.addColorStop(0, primary);
      mg.addColorStop(0.6, finCol);
      mg.addColorStop(1, secondary);
      ctx.fillStyle = mg;
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 3.8;
      ctx.beginPath();
      ctx.moveTo(222, 94);
      ctx.bezierCurveTo(176, 56, 138, 16, 86, 46);
      ctx.quadraticCurveTo(116, 94, 72, 102);
      ctx.quadraticCurveTo(114, 110, 88, 152);
      ctx.bezierCurveTo(138, 176, 176, 134, 222, 94);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = hiCol;
      ctx.globalAlpha = 0.45;
      for (const [sx, sy, r] of [[126, 78, 5], [148, 64, 4.5], [156, 98, 4], [134, 122, 4.8]]) {
        ctx.beginPath();
        ctx.arc(sx, sy, r, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.globalAlpha = 1.0;
      drawCuteEye(198, 86, 7.2);
    } else if (tpl === "fauna_dumbo_octo") {
      // Cute ear flaps
      ctx.fillStyle = finCol;
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 3.4;
      ctx.beginPath();
      ctx.ellipse(82, 72, 22, 12, -0.45, 0, Math.PI * 2);
      ctx.ellipse(174, 72, 22, 12, 0.45, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      // Plump bell dome
      const dg = ctx.createRadialGradient(118, 68, 10, 128, 98, 60);
      dg.addColorStop(0, hiCol);
      dg.addColorStop(0.5, primary);
      dg.addColorStop(1, secondary);
      ctx.fillStyle = dg;
      ctx.beginPath();
      ctx.moveTo(74, 132);
      ctx.bezierCurveTo(72, 48, 184, 48, 182, 132);
      ctx.quadraticCurveTo(156, 152, 140, 138);
      ctx.quadraticCurveTo(128, 154, 114, 138);
      ctx.quadraticCurveTo(96, 152, 74, 132);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      drawCuteEye(110, 96, 9);
      drawCuteEye(146, 96, 9);
    } else if (tpl === "fauna_sea_angel") {
      // Translucent fluttering wings
      ctx.save();
      ctx.globalAlpha = 0.78;
      ctx.fillStyle = finCol;
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 3.0;
      ctx.beginPath();
      ctx.ellipse(90, 92, 34, 16, -0.25, 0, Math.PI * 2);
      ctx.ellipse(166, 92, 34, 16, 0.25, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      const ag = ctx.createLinearGradient(128, 36, 128, 164);
      ag.addColorStop(0, hiCol);
      ag.addColorStop(0.55, primary);
      ag.addColorStop(1, finCol);
      ctx.fillStyle = ag;
      ctx.beginPath();
      ctx.moveTo(128, 38);
      ctx.bezierCurveTo(156, 52, 158, 124, 128, 164);
      ctx.bezierCurveTo(98, 124, 100, 52, 128, 38);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      // Glowing warm heart core
      ctx.fillStyle = secondary;
      ctx.beginPath();
      ctx.arc(128, 92, 12, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    } else {
      // Beluga / Dugong / Dolphin / Orca / Narwhal / Deep Whale
      const wg = ctx.createLinearGradient(44, 54, 214, 146);
      wg.addColorStop(0, primary);
      wg.addColorStop(0.68, primary);
      wg.addColorStop(1, secondary);
      ctx.fillStyle = wg;
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 3.8;
      // Tail flukes
      ctx.beginPath();
      ctx.moveTo(56, 98);
      ctx.bezierCurveTo(32, 68, 16, 62, 18, 86);
      ctx.quadraticCurveTo(32, 98, 18, 110);
      ctx.bezierCurveTo(16, 134, 32, 128, 56, 100);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      if (tpl === "fauna_dolphin" || tpl === "fauna_orca") {
        ctx.beginPath();
        ctx.moveTo(116, 66);
        ctx.quadraticCurveTo(106, 30, 142, 62);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
      }
      // Body contour
      ctx.beginPath();
      if (tpl === "fauna_dolphin") {
        ctx.moveTo(234, 104);
        ctx.bezierCurveTo(214, 96, 204, 58, 132, 58);
        ctx.bezierCurveTo(78, 58, 50, 88, 48, 98);
        ctx.bezierCurveTo(78, 130, 186, 140, 234, 104);
      } else {
        ctx.moveTo(222, 102);
        ctx.bezierCurveTo(220, 56, 152, 46, 92, 66);
        ctx.bezierCurveTo(64, 76, 48, 90, 48, 98);
        ctx.bezierCurveTo(64, 124, 162, 144, 222, 102);
      }
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      // Soft belly wash
      ctx.fillStyle = secondary;
      ctx.globalAlpha = 0.72;
      ctx.beginPath();
      ctx.ellipse(154, 116, 56, 14, -0.06, 0, Math.PI * 2);
      ctx.fill();
      ctx.globalAlpha = 1.0;
      // Narwhal spiral horn
      if (tpl === "fauna_narwhal") {
        ctx.strokeStyle = "#F6E2AC";
        ctx.lineWidth = 6;
        ctx.beginPath();
        ctx.moveTo(218, 90);
        ctx.lineTo(250, 80);
        ctx.stroke();
      }
      // Gentle pectoral flipper
      ctx.fillStyle = finCol;
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 3.2;
      ctx.beginPath();
      ctx.ellipse(152, 124, 24, 10, 0.35, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      // Orca cheek patch
      if (tpl === "fauna_orca") {
        ctx.fillStyle = "#F4F8FC";
        ctx.beginPath();
        ctx.ellipse(186, 84, 14, 7, -0.2, 0, Math.PI * 2);
        ctx.fill();
      }
      // Friendly smile & eye
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 2.6;
      ctx.beginPath();
      ctx.arc(204, 104, 10, 0.3, 1.5);
      ctx.stroke();
      drawCuteEye(192, 92, 6.8);
    }

    // Soft gouache top sheen
    ctx.fillStyle = glowCol;
    ctx.globalAlpha = 0.16;
    ctx.beginPath();
    ctx.ellipse(134, 68, 42, 14, -0.1, 0, Math.PI * 2);
    ctx.fill();
    ctx.globalAlpha = 1.0;
    return c;
  }

  function buildFishFallbackCanvas(spec) {
    if (spec && String(spec.body_template || "").startsWith("fauna_")) {
      return buildMarineFaunaFallbackCanvas(spec);
    }
    const pal = (spec && spec.palette) || {};
    const tpl = (spec && spec.body_template) || "guppy_fan";
    const primary = pal.primary || "#FFA55A";
    const secondary = pal.secondary || "#FF7552";
    const finCol = pal.fin || "#FFD49B";
    const lineCol = pal.line || "#6E3524";
    const hiCol = pal.highlight || "#FFF6EA";

    const W = 256;
    const H = 192;
    const c = document.createElement("canvas");
    c.width = W;
    c.height = H;
    const ctx = c.getContext("2d");

    ctx.lineCap = "round";
    ctx.lineJoin = "round";

    const drawEye = (ex, ey, er) => {
      ctx.fillStyle = "#FFFDF8";
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 3.2;
      ctx.beginPath();
      ctx.arc(ex, ey, er, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = "#3E2F2C";
      ctx.beginPath();
      ctx.arc(ex + er * 0.22, ey + er * 0.04, er * 0.56, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = "#FFFDF6";
      ctx.beginPath();
      ctx.arc(ex + er * 0.38, ey - er * 0.24, er * 0.26, 0, Math.PI * 2);
      ctx.fill();
    };

    // Tail fin differentiated per body template
    ctx.save();
    const tailGrad = ctx.createLinearGradient(18, 96, 108, 96);
    tailGrad.addColorStop(0, finCol);
    tailGrad.addColorStop(1, secondary);
    ctx.fillStyle = tailGrad;
    ctx.strokeStyle = lineCol;
    ctx.lineWidth = 4;
    ctx.globalAlpha = 0.88;
    ctx.beginPath();
    if (tpl === "guppy_fan" || tpl === "goldfish_veil" || tpl === "ryukin_arch") {
      ctx.moveTo(96, 94);
      ctx.bezierCurveTo(54, 42, 18, 22, 14, 58);
      ctx.bezierCurveTo(22, 82, 26, 96, 18, 134);
      ctx.bezierCurveTo(24, 168, 60, 148, 96, 98);
    } else if (tpl === "angel_ribbon") {
      ctx.moveTo(94, 92);
      ctx.bezierCurveTo(46, 36, 10, 16, 14, 58);
      ctx.quadraticCurveTo(40, 96, 14, 134);
      ctx.bezierCurveTo(10, 176, 46, 156, 94, 100);
    } else if (tpl === "tetra_sleek" || tpl === "danio_stripe") {
      ctx.moveTo(82, 92);
      ctx.lineTo(26, 56);
      ctx.lineTo(48, 96);
      ctx.lineTo(26, 136);
      ctx.lineTo(82, 100);
    } else if (tpl === "puffer_chubby") {
      ctx.moveTo(92, 90);
      ctx.bezierCurveTo(60, 68, 42, 66, 46, 96);
      ctx.bezierCurveTo(42, 126, 60, 124, 92, 102);
    } else {
      ctx.moveTo(94, 90);
      ctx.bezierCurveTo(56, 54, 24, 48, 30, 82);
      ctx.quadraticCurveTo(44, 96, 30, 110);
      ctx.bezierCurveTo(24, 144, 56, 138, 94, 102);
    }
    ctx.closePath();
    ctx.fill();
    ctx.stroke();
    ctx.restore();

    // Dorsal & ventral fins
    ctx.save();
    ctx.fillStyle = finCol;
    ctx.strokeStyle = lineCol;
    ctx.lineWidth = 3.5;
    ctx.globalAlpha = 0.84;
    ctx.beginPath();
    if (tpl === "angel_ribbon") {
      ctx.moveTo(108, 62);
      ctx.bezierCurveTo(96, 8, 128, 4, 166, 46);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(114, 130);
      ctx.bezierCurveTo(102, 184, 132, 188, 164, 146);
      ctx.closePath();
    } else if (tpl === "butterfly_tall") {
      ctx.moveTo(98, 70);
      ctx.bezierCurveTo(116, 14, 174, 18, 188, 68);
      ctx.closePath();
    } else if (tpl === "ryukin_arch" || tpl === "goldfish_veil") {
      ctx.moveTo(118, 48);
      ctx.bezierCurveTo(132, 16, 168, 20, 178, 52);
      ctx.closePath();
    } else if (tpl === "tetra_sleek") {
      ctx.moveTo(122, 68);
      ctx.quadraticCurveTo(148, 34, 166, 68);
      ctx.closePath();
    } else {
      ctx.moveTo(106, 56);
      ctx.bezierCurveTo(126, 18, 166, 22, 180, 58);
      ctx.closePath();
    }
    ctx.fill();
    ctx.stroke();
    ctx.restore();

    // Main body contour
    const defineBody = () => {
      ctx.beginPath();
      if (tpl === "tetra_sleek" || tpl === "danio_stripe") {
        ctx.moveTo(226, 96);
        ctx.bezierCurveTo(206, 54, 120, 52, 74, 88);
        ctx.lineTo(74, 104);
        ctx.bezierCurveTo(120, 140, 206, 138, 226, 96);
      } else if (tpl === "angel_ribbon" || tpl === "butterfly_tall") {
        ctx.moveTo(222, 96);
        ctx.bezierCurveTo(192, 26, 106, 30, 86, 96);
        ctx.bezierCurveTo(106, 162, 192, 166, 222, 96);
      } else if (tpl === "puffer_chubby") {
        ctx.ellipse(152, 98, 68, 54, 0, 0, Math.PI * 2);
      } else if (tpl === "ryukin_arch") {
        ctx.moveTo(220, 104);
        ctx.bezierCurveTo(200, 38, 118, 28, 86, 86);
        ctx.bezierCurveTo(78, 122, 118, 164, 178, 150);
        ctx.bezierCurveTo(204, 144, 218, 122, 220, 104);
      } else if (tpl === "damselfish_oval" || tpl === "clown_round") {
        ctx.moveTo(218, 96);
        ctx.bezierCurveTo(196, 40, 110, 38, 86, 96);
        ctx.bezierCurveTo(110, 154, 196, 152, 218, 96);
      } else {
        ctx.moveTo(220, 96);
        ctx.bezierCurveTo(202, 46, 118, 42, 86, 92);
        ctx.bezierCurveTo(86, 144, 188, 154, 220, 96);
      }
      ctx.closePath();
    };

    const bodyGrad = ctx.createRadialGradient(168, 72, 10, 146, 98, 92);
    bodyGrad.addColorStop(0, hiCol);
    bodyGrad.addColorStop(0.36, primary);
    bodyGrad.addColorStop(0.86, secondary);
    bodyGrad.addColorStop(1, secondary);
    defineBody();
    ctx.fillStyle = bodyGrad;
    ctx.fill();

    ctx.save();
    defineBody();
    ctx.clip();
    applyGouacheWash(ctx, W, H, hiCol, 14);
    if (tpl === "tetra_sleek") {
      ctx.strokeStyle = "#7CF7F0";
      ctx.lineWidth = 10;
      ctx.beginPath();
      ctx.moveTo(202, 88);
      ctx.quadraticCurveTo(148, 80, 88, 94);
      ctx.stroke();
    } else if (tpl === "clown_round" || tpl === "butterfly_tall" || tpl === "angel_ribbon") {
      ctx.fillStyle = "#FFF8EE";
      ctx.globalAlpha = 0.85;
      ctx.fillRect(114, 20, 18, 152);
      ctx.fillRect(156, 20, 20, 152);
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 2.6;
      ctx.globalAlpha = 0.45;
      ctx.strokeRect(114, 20, 18, 152);
      ctx.strokeRect(156, 20, 20, 152);
    } else if (tpl === "danio_stripe") {
      ctx.strokeStyle = secondary;
      ctx.lineWidth = 6.5;
      ctx.globalAlpha = 0.72;
      for (const oy of [-16, -2, 12]) {
        ctx.beginPath();
        ctx.moveTo(194, 96 + oy);
        ctx.quadraticCurveTo(138, 92 + oy, 82, 98 + oy);
        ctx.stroke();
      }
    } else if (tpl === "puffer_chubby") {
      ctx.fillStyle = hiCol;
      ctx.globalAlpha = 0.55;
      for (const [sx, sy, sr] of [[124, 72, 10], [154, 64, 8], [134, 118, 12], [176, 122, 9]]) {
        ctx.beginPath();
        ctx.arc(sx, sy, sr, 0, Math.PI * 2);
        ctx.fill();
      }
    } else {
      ctx.fillStyle = hiCol;
      ctx.globalAlpha = 0.42;
      ctx.beginPath();
      ctx.ellipse(158, 134, 52, 22, -0.1, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();

    defineBody();
    ctx.strokeStyle = lineCol;
    ctx.lineWidth = 4.2;
    ctx.stroke();

    ctx.fillStyle = "rgba(255, 250, 240, 0.56)";
    ctx.beginPath();
    ctx.ellipse(166, 68, 30, 10, -0.18, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = "rgba(248, 142, 138, 0.34)";
    ctx.beginPath();
    ctx.ellipse(182, 109, 10, 6, 0, 0, Math.PI * 2);
    ctx.fill();
    drawEye(188, 88, tpl === "tetra_sleek" ? 13 : 16);

    ctx.strokeStyle = lineCol;
    ctx.lineWidth = 3.2;
    ctx.beginPath();
    ctx.arc(212, 102, 8.5, 0.45, 1.65);
    ctx.stroke();

    ctx.fillStyle = finCol;
    ctx.globalAlpha = 0.78;
    ctx.strokeStyle = lineCol;
    ctx.lineWidth = 2.8;
    ctx.beginPath();
    ctx.moveTo(154, 106);
    ctx.bezierCurveTo(132, 102, 114, 118, 122, 132);
    ctx.bezierCurveTo(138, 138, 152, 122, 154, 106);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    return c;
  }

  function buildPetFallbackCanvas(spec) {
    const id = (spec && spec.id) || "pet_snail_stinky";
    const pal = (spec && spec.palette) || {};
    const lineCol = pal.line || "#6C3B22";
    const shell = pal.shell || "#E0844A";
    const shellLight = pal.shell_light || "#F8D0A2";
    const body = pal.body || "#F6E2BE";
    const glow = pal.glow || "#FFE88A";

    const c = document.createElement("canvas");
    c.width = 192;
    c.height = 192;
    const ctx = c.getContext("2d");
    ctx.lineCap = "round";
    ctx.lineJoin = "round";

    if (id.includes("jelly")) {
      for (let i = -2; i <= 2; i++) {
        ctx.strokeStyle = i % 2 === 0 ? glow : shellLight;
        ctx.lineWidth = 6;
        ctx.beginPath();
        ctx.moveTo(96 + i * 18, 104);
        ctx.bezierCurveTo(96 + i * 24, 134, 88 + i * 14, 156, 96 + i * 20, 176);
        ctx.stroke();
      }
      const bg = ctx.createRadialGradient(84, 62, 10, 96, 86, 62);
      bg.addColorStop(0, "#FFFDF4");
      bg.addColorStop(0.45, shell);
      bg.addColorStop(1, body);
      ctx.fillStyle = bg;
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.moveTo(42, 104);
      ctx.bezierCurveTo(38, 36, 154, 36, 150, 104);
      ctx.quadraticCurveTo(96, 118, 42, 104);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = "#3E2F2C";
      ctx.beginPath();
      ctx.arc(80, 82, 6, 0, Math.PI * 2);
      ctx.arc(112, 82, 6, 0, Math.PI * 2);
      ctx.fill();
    } else if (id.includes("crab") || id.includes("lobster")) {
      ctx.fillStyle = body;
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.ellipse(116, 130, 38, 22, 0.08, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      const sg = ctx.createRadialGradient(78, 82, 8, 88, 96, 48);
      sg.addColorStop(0, shellLight);
      sg.addColorStop(1, shell);
      ctx.fillStyle = sg;
      ctx.beginPath();
      ctx.arc(86, 102, 42, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.strokeStyle = glow;
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.moveTo(132, 108);
      ctx.lineTo(154, 62);
      ctx.stroke();
      ctx.fillStyle = "#D8FFF8";
      ctx.beginPath();
      ctx.arc(154, 60, 8, 0, Math.PI * 2);
      ctx.fill();
    } else if (id.includes("star")) {
      ctx.fillStyle = shell;
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 4;
      ctx.translate(96, 98);
      ctx.beginPath();
      for (let i = 0; i < 10; i++) {
        const r = i % 2 === 0 ? 64 : 28;
        const a = (i * Math.PI) / 5 - Math.PI / 2;
        if (i === 0) ctx.moveTo(Math.cos(a) * r, Math.sin(a) * r);
        else ctx.lineTo(Math.cos(a) * r, Math.sin(a) * r);
      }
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = glow;
      ctx.beginPath();
      ctx.arc(0, 0, 14, 0, Math.PI * 2);
      ctx.fill();
      ctx.setTransform(1, 0, 0, 1, 0, 0);
    } else if (id.includes("clam") || id.includes("oyster")) {
      const hg = ctx.createRadialGradient(96, 114, 8, 96, 114, 62);
      hg.addColorStop(0, glow);
      hg.addColorStop(1, "rgba(255,244,210,0)");
      ctx.fillStyle = hg;
      ctx.fillRect(28, 46, 136, 126);
      ctx.fillStyle = shell;
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.ellipse(96, 112, 62, 46, 0, Math.PI, 0);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = "#FFFDF4";
      ctx.beginPath();
      ctx.arc(96, 118, 22, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = body;
      ctx.beginPath();
      ctx.ellipse(96, 132, 66, 26, 0, 0, Math.PI);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
    } else if (id.includes("turtle") || id.includes("nautilus")) {
      ctx.fillStyle = body;
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.ellipse(144, 116, 22, 14, -0.2, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      const sg = ctx.createRadialGradient(84, 84, 10, 92, 104, 58);
      sg.addColorStop(0, shellLight);
      sg.addColorStop(1, shell);
      ctx.fillStyle = sg;
      ctx.beginPath();
      ctx.ellipse(92, 108, 52, 36, 0, Math.PI, 0);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = "#3E2F2C";
      ctx.beginPath();
      ctx.arc(150, 112, 4.5, 0, Math.PI * 2);
      ctx.fill();
    } else if (id.includes("seahorse")) {
      ctx.fillStyle = shell;
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.ellipse(106, 62, 22, 18, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(106, 80);
      ctx.bezierCurveTo(132, 102, 128, 142, 92, 156);
      ctx.bezierCurveTo(68, 158, 72, 130, 88, 130);
      ctx.stroke();
      ctx.fillStyle = "#3E2F2C";
      ctx.beginPath();
      ctx.arc(114, 58, 4.2, 0, Math.PI * 2);
      ctx.fill();
    } else if (id.includes("octo")) {
      for (let i = -3; i <= 3; i++) {
        ctx.strokeStyle = shell;
        ctx.lineWidth = 9;
        ctx.beginPath();
        ctx.moveTo(96 + i * 11, 108);
        ctx.quadraticCurveTo(96 + i * 19, 138, 96 + i * 13, 162);
        ctx.stroke();
      }
      ctx.fillStyle = shell;
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.arc(96, 84, 40, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = "#3E2F2C";
      ctx.beginPath();
      ctx.arc(82, 86, 5.5, 0, Math.PI * 2);
      ctx.arc(110, 86, 5.5, 0, Math.PI * 2);
      ctx.fill();
    } else if (id.includes("whale") || id.includes("dolphin") || id.includes("swordfish") || id.includes("angler") || id.includes("narwhal") || id.includes("seal")) {
      const g = ctx.createRadialGradient(110, 82, 8, 96, 98, 66);
      g.addColorStop(0, shellLight);
      g.addColorStop(0.55, shell);
      g.addColorStop(1, body);
      ctx.fillStyle = g;
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.moveTo(164, 96);
      ctx.bezierCurveTo(142, 44, 58, 48, 32, 98);
      ctx.bezierCurveTo(60, 140, 138, 146, 164, 96);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      if (id.includes("swordfish") || id.includes("narwhal")) {
        ctx.strokeStyle = id.includes("narwhal") ? "#FFF4C8" : lineCol;
        ctx.beginPath();
        ctx.moveTo(162, 94);
        ctx.lineTo(188, 86);
        ctx.stroke();
      } else if (id.includes("angler")) {
        ctx.strokeStyle = glow;
        ctx.beginPath();
        ctx.moveTo(132, 62);
        ctx.quadraticCurveTo(156, 30, 174, 58);
        ctx.stroke();
        ctx.fillStyle = glow;
        ctx.beginPath();
        ctx.arc(174, 60, 11, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.fillStyle = "#3E2F2C";
      ctx.beginPath();
      ctx.arc(132, 88, 6, 0, Math.PI * 2);
      ctx.fill();
    } else if (id.includes("shrimp") || id.includes("mantis")) {
      ctx.strokeStyle = shellLight;
      ctx.lineWidth = 3.5;
      ctx.beginPath();
      ctx.moveTo(140, 82);
      ctx.quadraticCurveTo(168, 52, 182, 44);
      ctx.moveTo(142, 92);
      ctx.quadraticCurveTo(176, 86, 186, 78);
      ctx.stroke();
      const sg = ctx.createLinearGradient(36, 96, 152, 96);
      sg.addColorStop(0, shell);
      sg.addColorStop(0.35, shellLight);
      sg.addColorStop(0.65, shell);
      sg.addColorStop(1, body);
      ctx.fillStyle = sg;
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.moveTo(36, 118);
      ctx.bezierCurveTo(60, 72, 128, 72, 152, 102);
      ctx.bezierCurveTo(126, 124, 64, 134, 36, 118);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
    } else if (id.includes("snail") || id.includes("anemone")) {
      ctx.fillStyle = body;
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.moveTo(36, 146);
      ctx.bezierCurveTo(44, 118, 124, 118, 156, 104);
      ctx.bezierCurveTo(170, 110, 168, 148, 142, 150);
      ctx.lineTo(44, 150);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(144, 108);
      ctx.lineTo(158, 72);
      ctx.moveTo(132, 110);
      ctx.lineTo(142, 76);
      ctx.stroke();
      ctx.fillStyle = "#FFFDF8";
      ctx.beginPath();
      ctx.arc(158, 70, 10, 0, Math.PI * 2);
      ctx.arc(142, 74, 9, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = "#3E2F2C";
      ctx.beginPath();
      ctx.arc(160, 70, 4.5, 0, Math.PI * 2);
      ctx.arc(144, 74, 4, 0, Math.PI * 2);
      ctx.fill();

      const sg = ctx.createRadialGradient(74, 88, 8, 86, 104, 46);
      sg.addColorStop(0, shellLight);
      sg.addColorStop(1, shell);
      ctx.fillStyle = sg;
      ctx.beginPath();
      ctx.arc(86, 106, 44, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(88, 106, 24, 0.4, Math.PI * 2.1);
      ctx.stroke();
    } else if (id.includes("ray") || id.includes("butterfly") || id.includes("wyrm") || id.includes("phoenix")) {
      const hg = ctx.createRadialGradient(96, 96, 8, 96, 96, 74);
      hg.addColorStop(0, glow);
      hg.addColorStop(1, "rgba(255,244,210,0)");
      ctx.fillStyle = hg;
      ctx.fillRect(16, 16, 160, 160);
      ctx.fillStyle = shell;
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.moveTo(166, 96);
      ctx.quadraticCurveTo(96, 26, 28, 96);
      ctx.quadraticCurveTo(96, 166, 166, 96);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = "#3E2F2C";
      ctx.beginPath();
      ctx.arc(132, 92, 5, 0, Math.PI * 2);
      ctx.fill();
    } else {
      // Cute rounded spirit companion fallback for mythic / sakura / economy pets
      const hg = ctx.createRadialGradient(96, 96, 10, 96, 96, 68);
      hg.addColorStop(0, glow);
      hg.addColorStop(1, "rgba(255,244,210,0)");
      ctx.fillStyle = hg;
      ctx.fillRect(20, 20, 152, 152);
      const sg = ctx.createRadialGradient(84, 78, 8, 96, 98, 48);
      sg.addColorStop(0, shellLight);
      sg.addColorStop(1, shell);
      ctx.fillStyle = sg;
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.ellipse(96, 102, 46, 40, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = "#3E2F2C";
      ctx.beginPath();
      ctx.arc(82, 96, 5.5, 0, Math.PI * 2);
      ctx.arc(110, 96, 5.5, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#FFFFFF";
      ctx.beginPath();
      ctx.arc(84, 93.5, 2.2, 0, Math.PI * 2);
      ctx.arc(112, 93.5, 2.2, 0, Math.PI * 2);
      ctx.fill();
    }

    return c;
  }

  function buildDecorFallbackCanvas(spec) {
    const id = (spec && spec.id) || "dec_coral_staghorn";
    const pal = (spec && spec.palette) || {};
    const lineCol = pal.line || "#5E3C32";

    if (id.includes("backdrop_")) {
      const c = document.createElement("canvas");
      c.width = 512;
      c.height = 288;
      const ctx = c.getContext("2d");
      ctx.fillStyle = pal.mid || "#2E5674";
      ctx.strokeStyle = pal.line || "#1C3852";
      ctx.lineWidth = 3;
      if (id.includes("wreck")) {
        ctx.beginPath();
        ctx.moveTo(86, 250);
        ctx.lineTo(132, 180);
        ctx.lineTo(372, 198);
        ctx.lineTo(426, 250);
        ctx.closePath();
        ctx.fill();
        ctx.fillRect(216, 108, 12, 88);
        ctx.fillRect(298, 132, 10, 72);
      } else if (id.includes("temple")) {
        for (let i = 0; i < 6; i++) {
          const cx = 64 + i * 74;
          ctx.fillRect(cx, 118 + (i % 2) * 18, 22, 150);
        }
        ctx.fillRect(52, 106, 408, 16);
      } else if (id.includes("rings")) {
        ctx.strokeStyle = pal.light || "#DEC8FF";
        ctx.lineWidth = 8;
        ctx.beginPath();
        ctx.ellipse(256, 134, 178, 42, -0.18, 0, Math.PI * 2);
        ctx.stroke();
        ctx.fillStyle = pal.mid || "#7C64C8";
        ctx.beginPath();
        ctx.arc(256, 134, 54, 0, Math.PI * 2);
        ctx.fill();
      } else {
        ctx.beginPath();
        ctx.moveTo(0, 288);
        ctx.lineTo(0, 148);
        ctx.bezierCurveTo(96, 122, 146, 212, 224, 228);
        ctx.bezierCurveTo(316, 240, 386, 116, 512, 138);
        ctx.lineTo(512, 288);
        ctx.closePath();
        ctx.fill();
      }
      return c;
    }

    if (id.includes("filter_")) {
      const c = document.createElement("canvas");
      c.width = 512;
      c.height = 288;
      const ctx = c.getContext("2d");
      const g = ctx.createLinearGradient(0, 0, 512, 288);
      g.addColorStop(0, pal.light || "#9EF8EC");
      g.addColorStop(0.5, pal.mid || "#68C4E8");
      g.addColorStop(1, pal.dark || "#4E78C8");
      ctx.globalAlpha = 0.52;
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, 512, 288);
      ctx.globalAlpha = 0.36;
      ctx.fillStyle = "#FFFFFF";
      for (let i = 0; i < 6; i++) {
        ctx.beginPath();
        ctx.ellipse(60 + i * 78, 70 + (i % 2) * 34, 92, 28, -0.25, 0, Math.PI * 2);
        ctx.fill();
      }
      return c;
    }

    if (id.includes("sand")) {
      const c = document.createElement("canvas");
      c.width = 512;
      c.height = 160;
      const ctx = c.getContext("2d");
      const g = ctx.createLinearGradient(0, 12, 0, 160);
      g.addColorStop(0, pal.light || "#F2E2BE");
      g.addColorStop(0.45, pal.mid || "#D8C094");
      g.addColorStop(1, pal.dark || "#9E8460");
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.moveTo(0, 160);
      ctx.lineTo(0, 52);
      ctx.bezierCurveTo(140, 22, 270, 72, 390, 38);
      ctx.bezierCurveTo(455, 22, 488, 42, 512, 48);
      ctx.lineTo(512, 160);
      ctx.closePath();
      ctx.fill();
      applyGouacheWash(ctx, 512, 160, "#FFF7E2", 18);
      return c;
    }

    const c = document.createElement("canvas");
    c.width = 256;
    c.height = 256;
    const ctx = c.getContext("2d");
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    ctx.strokeStyle = lineCol;
    ctx.lineWidth = 4;

    if (id.includes("kelp") || id.includes("seaweed")) {
      const blades = [
        { x: 90, h: 190, bend: -28 },
        { x: 128, h: 215, bend: 16 },
        { x: 166, h: 175, bend: 32 }
      ];
      for (const b of blades) {
        const g = ctx.createLinearGradient(b.x, 240, b.x + b.bend, 240 - b.h);
        g.addColorStop(0, pal.dark || "#266D5E");
        g.addColorStop(0.6, pal.mid || "#4AB688");
        g.addColorStop(1, pal.light || "#9EE6A8");
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.moveTo(b.x - 14, 244);
        ctx.bezierCurveTo(b.x - 24, 244 - b.h * 0.4, b.x + b.bend - 14, 244 - b.h * 0.8, b.x + b.bend, 244 - b.h);
        ctx.bezierCurveTo(b.x + b.bend + 20, 244 - b.h * 0.72, b.x + 22, 244 - b.h * 0.35, b.x + 14, 244);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
      }
    } else if (id.includes("brain") || id.includes("rock") || id.includes("pebble")) {
      const g = ctx.createRadialGradient(110, 128, 12, 128, 168, 96);
      g.addColorStop(0, pal.light || "#FFE2A6");
      g.addColorStop(0.6, pal.mid || "#EA9A4B");
      g.addColorStop(1, pal.dark || "#A85E28");
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.ellipse(128, 178, 86, 62, 0, Math.PI, 0, false);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
    } else if (id.includes("anemone")) {
      for (let i = -4; i <= 4; i++) {
        const tx = 128 + i * 18;
        const ty = 112 + Math.abs(i) * 8;
        ctx.strokeStyle = pal.mid || "#AE78D8";
        ctx.lineWidth = 14;
        ctx.beginPath();
        ctx.moveTo(128 + i * 8, 224);
        ctx.quadraticCurveTo(128 + i * 12, 168, tx, ty);
        ctx.stroke();
        ctx.fillStyle = pal.light || "#F6C8EE";
        ctx.beginPath();
        ctx.arc(tx, ty, 8.5, 0, Math.PI * 2);
        ctx.fill();
      }
    } else if (id.includes("clam") || id.includes("shell")) {
      ctx.fillStyle = pal.mid || "#E8B8C0";
      ctx.beginPath();
      ctx.ellipse(128, 166, 86, 56, 0, Math.PI, 0);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = "#FFF9EC";
      ctx.beginPath();
      ctx.arc(128, 178, 26, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = pal.dark || "#A87C86";
      ctx.beginPath();
      ctx.ellipse(128, 198, 92, 34, 0, 0, Math.PI);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
    } else if (id.includes("chest")) {
      const glow = ctx.createRadialGradient(128, 132, 6, 128, 132, 72);
      glow.addColorStop(0, "rgba(255, 232, 146, 0.72)");
      glow.addColorStop(1, "rgba(255, 232, 146, 0)");
      ctx.fillStyle = glow;
      ctx.fillRect(40, 48, 176, 160);
      ctx.fillStyle = pal.mid || "#A86C3E";
      ctx.fillRect(58, 132, 140, 86);
      ctx.strokeRect(58, 132, 140, 86);
      ctx.fillStyle = pal.dark || "#6E4224";
      ctx.fillRect(52, 96, 152, 42);
      ctx.strokeRect(52, 96, 152, 42);
      ctx.fillStyle = pal.light || "#FFE28A";
      ctx.fillRect(114, 124, 28, 22);
    } else if (id.includes("lamp") || id.includes("lantern") || id.includes("orb")) {
      const glow = ctx.createRadialGradient(128, 136, 8, 128, 136, 86);
      glow.addColorStop(0, "rgba(255, 240, 170, 0.85)");
      glow.addColorStop(1, "rgba(255, 240, 170, 0)");
      ctx.fillStyle = glow;
      ctx.fillRect(36, 46, 184, 184);
      ctx.fillStyle = pal.mid || "#E8D2B4";
      ctx.beginPath();
      ctx.arc(128, 142, 46, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
    } else if (id.includes("arch") || id.includes("pillar") || id.includes("ruin")) {
      ctx.strokeStyle = pal.mid || "#8FA69A";
      ctx.lineWidth = 42;
      ctx.beginPath();
      ctx.arc(128, 214, 78, Math.PI, 0);
      ctx.stroke();
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.arc(128, 214, 98, Math.PI, 0);
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(128, 214, 58, Math.PI, 0);
      ctx.stroke();
    } else {
      const branches = [
        [128, 232, 96, 176, 72, 112, 62, 62],
        [128, 232, 128, 168, 124, 96, 134, 46],
        [128, 232, 162, 180, 184, 122, 194, 72]
      ];
      for (const b of branches) {
        ctx.strokeStyle = lineCol;
        ctx.lineWidth = 30;
        ctx.beginPath();
        ctx.moveTo(b[0], b[1]);
        ctx.bezierCurveTo(b[2], b[3], b[4], b[5], b[6], b[7]);
        ctx.stroke();
        const g = ctx.createLinearGradient(b[0], b[1], b[6], b[7]);
        g.addColorStop(0, pal.dark || "#B6535E");
        g.addColorStop(0.55, pal.mid || "#F28B82");
        g.addColorStop(1, pal.light || "#FFD4C6");
        ctx.strokeStyle = g;
        ctx.lineWidth = 22;
        ctx.stroke();
      }
    }

    return c;
  }

  function buildItemFallbackCanvas(itemId, sourceFishSpec) {
    const id = String(itemId || "pearl").toLowerCase();
    const pal = (sourceFishSpec && sourceFishSpec.palette) || {};
    const primary = pal.primary || "#7EE8DF";
    const secondary = pal.secondary || "#46A8B8";
    const hiCol = pal.highlight || "#FFF6E2";
    const lineCol = pal.line || "#5B4A68";

    const c = document.createElement("canvas");
    c.width = 128;
    c.height = 128;
    const ctx = c.getContext("2d");
    ctx.lineCap = "round";
    ctx.lineJoin = "round";

    const halo = ctx.createRadialGradient(64, 62, 6, 64, 64, 52);
    halo.addColorStop(0, "rgba(255, 248, 224, 0.42)");
    halo.addColorStop(1, "rgba(255, 248, 224, 0)");
    ctx.fillStyle = halo;
    ctx.fillRect(8, 8, 112, 112);

    ctx.strokeStyle = lineCol;
    ctx.lineWidth = 4.0;

    if (id.includes("sand") || (id.includes("ribbon") && !id.includes("veil"))) {
      // Corked glass phial filled with shimmering ribbon sea sand
      ctx.fillStyle = "#C9935B";
      ctx.strokeStyle = "#6C4524";
      ctx.beginPath();
      ctx.roundRect(50, 18, 28, 14, 5);
      ctx.fill();
      ctx.stroke();

      ctx.strokeStyle = "#5B748A";
      const bg = ctx.createLinearGradient(36, 36, 92, 102);
      bg.addColorStop(0, "rgba(232, 250, 255, 0.92)");
      bg.addColorStop(0.55, primary);
      bg.addColorStop(1, secondary);
      ctx.fillStyle = bg;
      ctx.beginPath();
      ctx.moveTo(50, 32);
      ctx.lineTo(78, 32);
      ctx.bezierCurveTo(96, 52, 98, 92, 74, 104);
      ctx.lineTo(54, 104);
      ctx.bezierCurveTo(30, 92, 32, 52, 50, 32);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      ctx.save();
      ctx.clip();
      ctx.strokeStyle = hiCol;
      ctx.lineWidth = 6.5;
      ctx.globalAlpha = 0.72;
      ctx.beginPath();
      ctx.moveTo(30, 74);
      ctx.bezierCurveTo(50, 62, 76, 86, 100, 70);
      ctx.moveTo(30, 90);
      ctx.bezierCurveTo(52, 78, 78, 98, 100, 86);
      ctx.stroke();
      ctx.restore();

      ctx.fillStyle = "rgba(255, 254, 248, 0.8)";
      ctx.beginPath();
      ctx.ellipse(49, 58, 6, 15, 0.25, 0, Math.PI * 2);
      ctx.fill();
    } else if (id.includes("pebble") || id.includes("stone")) {
      // Smooth veined sapphire/ocean sea pebble
      const g = ctx.createRadialGradient(48, 48, 6, 64, 66, 46);
      g.addColorStop(0, hiCol);
      g.addColorStop(0.45, primary);
      g.addColorStop(1, secondary);
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.ellipse(64, 66, 42, 31, -0.18, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      ctx.strokeStyle = "rgba(208, 252, 255, 0.76)";
      ctx.lineWidth = 3.0;
      ctx.beginPath();
      ctx.moveTo(34, 64);
      ctx.bezierCurveTo(50, 52, 68, 78, 94, 58);
      ctx.moveTo(46, 82);
      ctx.quadraticCurveTo(66, 70, 84, 80);
      ctx.stroke();

      ctx.fillStyle = "rgba(255, 254, 248, 0.72)";
      ctx.beginPath();
      ctx.ellipse(48, 52, 13, 6.5, -0.35, 0, Math.PI * 2);
      ctx.fill();
    } else if (id.includes("crown")) {
      // Crowned tourmaline pearl with warm antique gold coronet
      const g = ctx.createRadialGradient(50, 58, 6, 64, 72, 38);
      g.addColorStop(0, "#FFFDF8");
      g.addColorStop(0.36, hiCol);
      g.addColorStop(0.75, primary);
      g.addColorStop(1, secondary);
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(64, 72, 31, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = "#FFD666";
      ctx.strokeStyle = "#8E5C18";
      ctx.lineWidth = 3.2;
      ctx.beginPath();
      ctx.moveTo(42, 46);
      ctx.lineTo(44, 24);
      ctx.lineTo(56, 36);
      ctx.lineTo(64, 19);
      ctx.lineTo(72, 36);
      ctx.lineTo(84, 24);
      ctx.lineTo(86, 46);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = "rgba(255, 254, 248, 0.85)";
      ctx.beginPath();
      ctx.ellipse(52, 58, 10, 6, -0.45, 0, Math.PI * 2);
      ctx.fill();
    } else if (id.includes("prism")) {
      // Faceted tropical painted prism gem
      const g = ctx.createLinearGradient(28, 22, 98, 104);
      g.addColorStop(0, "#6CE8DE");
      g.addColorStop(0.5, hiCol);
      g.addColorStop(1, "#FF9A84");
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.moveTo(64, 18);
      ctx.lineTo(98, 52);
      ctx.lineTo(82, 100);
      ctx.lineTo(46, 100);
      ctx.lineTo(30, 52);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      ctx.strokeStyle = "rgba(255, 252, 244, 0.78)";
      ctx.lineWidth = 2.6;
      ctx.beginPath();
      ctx.moveTo(64, 18);
      ctx.lineTo(64, 62);
      ctx.lineTo(98, 52);
      ctx.moveTo(64, 62);
      ctx.lineTo(30, 52);
      ctx.moveTo(64, 62);
      ctx.lineTo(82, 100);
      ctx.moveTo(64, 62);
      ctx.lineTo(46, 100);
      ctx.stroke();
    } else if (id.includes("box") || id.includes("bead")) {
      // Playful rounded cube-bead with tiny cream polka spots
      const g = ctx.createLinearGradient(34, 30, 96, 98);
      g.addColorStop(0, hiCol);
      g.addColorStop(0.45, primary);
      g.addColorStop(1, secondary);
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.roundRect(30, 32, 68, 66, 20);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = "rgba(255, 252, 238, 0.78)";
      for (const [dx, dy, r] of [[48, 50, 7], [76, 54, 5.5], [58, 78, 6], [80, 78, 4.5]]) {
        ctx.beginPath();
        ctx.arc(dx, dy, r, 0, Math.PI * 2);
        ctx.fill();
      }
    } else if (id.includes("orb") || id.includes("urchin")) {
      // Soft buttery sea-orb with cute rounded nubs
      const nubColor = hiCol;
      ctx.fillStyle = nubColor;
      ctx.strokeStyle = lineCol;
      ctx.lineWidth = 3.0;
      for (let i = 0; i < 8; i++) {
        const ang = (i / 8) * Math.PI * 2;
        const nx = 64 + Math.cos(ang) * 35;
        const ny = 64 + Math.sin(ang) * 35;
        ctx.beginPath();
        ctx.arc(nx, ny, 8.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      }
      const g = ctx.createRadialGradient(50, 48, 6, 64, 66, 36);
      g.addColorStop(0, "#FFFDF6");
      g.addColorStop(0.42, hiCol);
      g.addColorStop(0.8, primary);
      g.addColorStop(1, secondary);
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(64, 64, 30, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
    } else if (id.includes("shell") || id.includes("conch")) {
      const g = ctx.createRadialGradient(54, 48, 6, 64, 68, 48);
      g.addColorStop(0, hiCol);
      g.addColorStop(0.55, primary);
      g.addColorStop(1, secondary);
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.moveTo(64, 102);
      ctx.bezierCurveTo(32, 92, 20, 62, 30, 38);
      ctx.quadraticCurveTo(46, 22, 64, 24);
      ctx.quadraticCurveTo(82, 22, 98, 38);
      ctx.bezierCurveTo(108, 62, 96, 92, 64, 102);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      ctx.strokeStyle = "rgba(255, 250, 238, 0.65)";
      ctx.lineWidth = 2.6;
      for (const ox of [-22, -11, 0, 11, 22]) {
        ctx.beginPath();
        ctx.moveTo(64, 94);
        ctx.quadraticCurveTo(64 + ox * 0.7, 64, 64 + ox * 1.15, 34 + Math.abs(ox) * 0.25);
        ctx.stroke();
      }
    } else if (id.includes("scale") || id.includes("fin")) {
      const g = ctx.createLinearGradient(34, 24, 94, 102);
      g.addColorStop(0, hiCol);
      g.addColorStop(0.45, primary);
      g.addColorStop(1, secondary);
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.moveTo(64, 22);
      ctx.bezierCurveTo(96, 36, 102, 74, 82, 96);
      ctx.quadraticCurveTo(64, 108, 46, 96);
      ctx.bezierCurveTo(26, 74, 32, 36, 64, 22);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      ctx.strokeStyle = "rgba(255, 252, 244, 0.72)";
      ctx.lineWidth = 2.8;
      ctx.beginPath();
      ctx.moveTo(46, 46);
      ctx.quadraticCurveTo(64, 36, 80, 48);
      ctx.moveTo(44, 64);
      ctx.quadraticCurveTo(64, 52, 84, 66);
      ctx.stroke();
    } else if (id.includes("dew") && !id.includes("silk")) {
      const g = ctx.createRadialGradient(54, 58, 6, 64, 72, 46);
      g.addColorStop(0, "#FFFDF6");
      g.addColorStop(0.4, hiCol);
      g.addColorStop(0.75, primary);
      g.addColorStop(1, secondary);
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.moveTo(64, 18);
      ctx.bezierCurveTo(92, 50, 98, 76, 84, 96);
      ctx.quadraticCurveTo(64, 110, 44, 96);
      ctx.bezierCurveTo(30, 76, 36, 50, 64, 18);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = "rgba(255, 252, 246, 0.78)";
      ctx.beginPath();
      ctx.ellipse(52, 64, 7, 15, 0.25, 0, Math.PI * 2);
      ctx.fill();
    } else if (id.includes("feather") || id.includes("coral") || id.includes("heart")) {
      const g = ctx.createLinearGradient(32, 28, 96, 100);
      g.addColorStop(0, hiCol);
      g.addColorStop(0.5, primary);
      g.addColorStop(1, secondary);
      ctx.fillStyle = g;
      if (id.includes("feather")) {
        ctx.beginPath();
        ctx.moveTo(32, 100);
        ctx.bezierCurveTo(34, 52, 66, 22, 98, 22);
        ctx.bezierCurveTo(98, 56, 72, 90, 32, 100);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
        ctx.strokeStyle = "rgba(255, 250, 232, 0.85)";
        ctx.lineWidth = 3.0;
        ctx.beginPath();
        ctx.moveTo(32, 100);
        ctx.quadraticCurveTo(62, 64, 92, 28);
        ctx.stroke();
      } else {
        ctx.beginPath();
        ctx.moveTo(64, 100);
        ctx.bezierCurveTo(28, 80, 22, 42, 46, 32);
        ctx.bezierCurveTo(56, 28, 62, 38, 64, 46);
        ctx.bezierCurveTo(66, 38, 72, 28, 82, 32);
        ctx.bezierCurveTo(106, 42, 100, 80, 64, 100);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = "rgba(255, 252, 244, 0.68)";
        ctx.beginPath();
        ctx.ellipse(48, 48, 8, 5, -0.45, 0, Math.PI * 2);
        ctx.fill();
      }
    } else {
      // Luminous pearl with optional starry, polka, or silk-veil detail
      const g = ctx.createRadialGradient(48, 46, 6, 64, 66, 42);
      g.addColorStop(0, "#FFFDF8");
      g.addColorStop(0.32, hiCol);
      g.addColorStop(0.76, primary);
      g.addColorStop(1, secondary);
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(64, 64, 34, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      if (id.includes("midnight") || id.includes("star")) {
        ctx.fillStyle = "#FFE88A";
        for (const [sx, sy, sr] of [[52, 54, 3.2], [74, 48, 2.5], [78, 72, 3.0], [56, 78, 2.2]]) {
          ctx.beginPath();
          ctx.arc(sx, sy, sr, 0, Math.PI * 2);
          ctx.fill();
        }
      } else if (id.includes("polka")) {
        ctx.fillStyle = "rgba(255, 248, 212, 0.85)";
        for (const [sx, sy, sr] of [[50, 56, 5.5], [74, 52, 4.5], [68, 76, 5.8], [48, 76, 3.8]]) {
          ctx.beginPath();
          ctx.arc(sx, sy, sr, 0, Math.PI * 2);
          ctx.fill();
        }
      } else if (id.includes("veil") || id.includes("silk")) {
        ctx.strokeStyle = "rgba(244, 248, 255, 0.78)";
        ctx.lineWidth = 7;
        ctx.beginPath();
        ctx.moveTo(24, 72);
        ctx.bezierCurveTo(46, 42, 82, 88, 106, 52);
        ctx.stroke();
      }

      ctx.fillStyle = "rgba(255, 254, 248, 0.86)";
      ctx.beginPath();
      ctx.ellipse(50, 48, 12, 7.5, -0.48, 0, Math.PI * 2);
      ctx.fill();
      ctx.beginPath();
      ctx.arc(44, 64, 3.2, 0, Math.PI * 2);
      ctx.fill();
    }

    return c;
  }

  function buildTankBgFallbackCanvas(tankSpec, w, h) {
    const pal = (tankSpec && tankSpec.water_palette) || {};
    const W = w || 640;
    const H = h || 360;
    const c = document.createElement("canvas");
    c.width = W;
    c.height = H;
    const ctx = c.getContext("2d");

    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, pal.top || "#4FD1C5");
    g.addColorStop(0.24, pal.upper || "#2398B8");
    g.addColorStop(0.62, pal.mid || "#15648A");
    g.addColorStop(1, pal.deep || "#0F294A");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);

    ctx.fillStyle = "rgba(22, 76, 108, 0.42)";
    ctx.beginPath();
    ctx.moveTo(0, H);
    ctx.lineTo(0, H * 0.62);
    ctx.bezierCurveTo(W * 0.12, H * 0.5, W * 0.22, H * 0.58, W * 0.28, H * 0.78);
    ctx.lineTo(W * 0.38, H);
    ctx.closePath();
    ctx.fill();

    ctx.beginPath();
    ctx.moveTo(W, H);
    ctx.lineTo(W, H * 0.58);
    ctx.bezierCurveTo(W * 0.88, H * 0.48, W * 0.78, H * 0.56, W * 0.72, H * 0.78);
    ctx.lineTo(W * 0.62, H);
    ctx.closePath();
    ctx.fill();

    const bloom = ctx.createRadialGradient(W * 0.5, H * 0.06, 20, W * 0.5, H * 0.18, W * 0.55);
    bloom.addColorStop(0, "rgba(224, 252, 240, 0.34)");
    bloom.addColorStop(1, "rgba(224, 252, 240, 0)");
    ctx.fillStyle = bloom;
    ctx.fillRect(0, 0, W, H * 0.7);

    applyGouacheWash(ctx, W, H, "#BCECE8", 22);
    return c;
  }

  function buildEventSpriteTexture(kind) {
    const c = document.createElement("canvas");
    c.width = 160;
    c.height = 160;
    const ctx = c.getContext("2d");
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    if (kind === "pirate_crab") {
      ctx.fillStyle = "#E46854";
      ctx.strokeStyle = "#5E2A22";
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.ellipse(80, 96, 46, 32, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = "#3A3A4E";
      ctx.beginPath();
      ctx.moveTo(46, 68);
      ctx.lineTo(80, 34);
      ctx.lineTo(116, 68);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = "#FFD666";
      ctx.beginPath();
      ctx.arc(80, 56, 7, 0, Math.PI * 2);
      ctx.fill();
    } else if (kind === "drifting_chest") {
      // Watercolor drifting sunken treasure chest (warm wood & gold trim)
      ctx.fillStyle = "#B8743E";
      ctx.strokeStyle = "#5E361E";
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.roundRect(36, 68, 88, 56, 10);
      ctx.fill();
      ctx.stroke();
      // Slightly open lid
      ctx.fillStyle = "#C88248";
      ctx.beginPath();
      ctx.moveTo(36, 68);
      ctx.quadraticCurveTo(80, 26, 124, 62);
      ctx.lineTo(124, 72);
      ctx.lineTo(36, 74);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      // Soft aqua-gold glow slit
      ctx.fillStyle = "#C8FFF2";
      ctx.beginPath();
      ctx.ellipse(80, 72, 34, 6, 0, 0, Math.PI * 2);
      ctx.fill();
      // Gold straps & clasp
      ctx.fillStyle = "#F8D27A";
      ctx.strokeStyle = "#8C5E22";
      ctx.lineWidth = 2.5;
      ctx.fillRect(50, 72, 10, 50);
      ctx.strokeRect(50, 72, 10, 50);
      ctx.fillRect(100, 72, 10, 50);
      ctx.strokeRect(100, 72, 10, 50);
      ctx.beginPath();
      ctx.roundRect(72, 82, 16, 18, 4);
      ctx.fill();
      ctx.stroke();
    } else if (kind === "lucky_merchant_bottle") {
      // Watercolor sea-glass lucky message bottle
      ctx.fillStyle = "#8CE4E0";
      ctx.strokeStyle = "#2E6A74";
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.roundRect(54, 64, 52, 68, 18);
      ctx.fill();
      ctx.stroke();
      ctx.beginPath();
      ctx.roundRect(68, 36, 24, 30, 6);
      ctx.fill();
      ctx.stroke();
      // Cork stopper
      ctx.fillStyle = "#C89868";
      ctx.strokeStyle = "#6E4A28";
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.roundRect(69, 26, 22, 14, 4);
      ctx.fill();
      ctx.stroke();
      // Rolled parchment scroll & warm starlight glint
      ctx.fillStyle = "#FFF0C8";
      ctx.strokeStyle = "#9C7444";
      ctx.lineWidth = 2;
      ctx.save();
      ctx.translate(80, 98);
      ctx.rotate(-0.24);
      ctx.beginPath();
      ctx.roundRect(-10, -22, 20, 44, 5);
      ctx.fill();
      ctx.stroke();
      ctx.restore();
      ctx.fillStyle = "#FFE892";
      ctx.beginPath();
      ctx.arc(92, 78, 5, 0, Math.PI * 2);
      ctx.fill();
      ctx.beginPath();
      ctx.arc(68, 114, 3.5, 0, Math.PI * 2);
      ctx.fill();
    } else {
      // Playful sunglasses octopus
      ctx.fillStyle = "#C686E2";
      ctx.strokeStyle = "#4E2B66";
      ctx.lineWidth = 4;
      for (let i = -2; i <= 2; i++) {
        ctx.beginPath();
        ctx.moveTo(80 + i * 16, 98);
        ctx.quadraticCurveTo(80 + i * 24, 128, 80 + i * 14, 146);
        ctx.stroke();
      }
      ctx.beginPath();
      ctx.arc(80, 74, 38, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = "#2E3A4E";
      ctx.fillRect(50, 66, 26, 16);
      ctx.fillRect(84, 66, 26, 16);
      ctx.fillStyle = "#9EE8FF";
      ctx.fillRect(54, 69, 8, 5);
      ctx.fillRect(88, 69, 8, 5);
    }
    return PIXI.Texture.from(c);
  }

  class LuminaPixiApp {
    constructor(canvas, callbacks) {
      this.canvas = canvas;
      this.cb = callbacks || {};
      this.width = window.innerWidth || 1920;
      this.height = window.innerHeight || 1080;
      this.viewportScale = 1.0;
      this.globalScale = 1.0;
      this.monitors = [];
      this.primaryRect = { left: 0, top: 0, width: this.width, height: this.height };
      this._lastEnv = null;

      const dpr = Math.min(this.width > 2400 ? 1.0 : 1.5, window.devicePixelRatio || 1);
      this.app = new PIXI.Application({
        view: canvas,
        width: this.width,
        height: this.height,
        resolution: dpr,
        autoDensity: true,
        backgroundColor: 0x0f294a,
        antialias: false,
        powerPreference: "high-performance"
      });

      this.textureCache = new Map();
      this.previewUrls = new Map();
      this.assetOverrides = {};
      this._loadingAssets = new Map();
      this._batchLoading = false;
      this.fishById = {};
      this.petById = {};
      this.decorById = {};
      this.tankSpec = null;
      this.currentTankId = "";

      this.aquascape = new root.LuminaAquascape.AquascapeController(
        this.width,
        this.height,
        (id, kind, spec) => this.getTexture(id, kind, spec),
        (id) => this.hasOverride(id)
      );
      this.effects = new root.LuminaParticles.EffectsSystem(this.width, this.height);

      this.pelagicBgLayer = new PIXI.Container();
      this.pelagicBgLayer.eventMode = "none";
      this.benthicLayer = new PIXI.Container();
      this.fishLayer = new PIXI.Container();
      this.eventLayer = new PIXI.Container();
      this.synergyGfx = new PIXI.Graphics();
      this.synergyGfx.eventMode = "none";
      this.petLayer = new PIXI.Container();
      this.dropLayer = new PIXI.Container();
      this.foodLayer = new PIXI.Container();

      this.app.stage.addChild(this.aquascape.bgLayer);
      this.app.stage.addChild(this.aquascape.backdropLayer);
      this.app.stage.addChild(this.pelagicBgLayer);
      this.app.stage.addChild(this.aquascape.causticsLayer);
      this.app.stage.addChild(this.effects.rayLayer);
      this.app.stage.addChild(this.aquascape.substrateLayer);
      this.app.stage.addChild(this.aquascape.midLayer);
      this.app.stage.addChild(this.synergyGfx);
      this.app.stage.addChild(this.benthicLayer);
      this.app.stage.addChild(this.petLayer);
      this.app.stage.addChild(this.fishLayer);
      this.app.stage.addChild(this.eventLayer);
      this.app.stage.addChild(this.dropLayer);
      this.app.stage.addChild(this.foodLayer);
      this.app.stage.addChild(this.effects.feverRainLayer);
      this.app.stage.addChild(this.aquascape.fgLayer);
      this.app.stage.addChild(this.aquascape.filterLayer);
      this.app.stage.addChild(this.effects.daylightLayer);
      this.app.stage.addChild(this.effects.seasonLayer);
      this.app.stage.addChild(this.effects.algaeLayer);
      this.app.stage.addChild(this.effects.bubbleLayer);
      this.app.stage.addChild(this.effects.fxLayer);
      this.decorOverlayGfx = new PIXI.Graphics();
      this.decorOverlayGfx.eventMode = "none";
      this.app.stage.addChild(this.decorOverlayGfx);
      this._zSortCounter = 0;

      this.fishEntities = new Map();
      this.petEntities = new Map();
      this.eventSprites = new Map();
      this.dropSprites = new Map();
      this.foodPellets = [];

      this.ownedFishRecords = [];
      this.ownedFishByUid = new Map();
      this.activeSynergies = [];
      this.petLevels = {};
      this._lastFishClickUid = null;
      this._lastFishClickTs = 0;
      this.displayFishLimit = 30;
      this.openOceanRoaming = true;
      this.parallaxEnabled = true;
      this.targetParallaxX = 0;
      this.targetParallaxY = 0;
      this.parallaxX = 0;
      this.parallaxY = 0;
      this.globalPointerX = -9999;
      this.globalPointerY = -9999;
      this.hoveredFishUid = null;
      this._decorBubbleTimer = 1.4;
      this.crowdRotateTimer = 9.0;
      this.selectedFishUid = null;
      this.decorMode = false;
      this.selectedDecorUid = null;
      this.hoveredDecorUid = null;
      this.draggingDecorUid = null;
      this._dragOffsetX = 0;
      this._dragOffsetY = 0;
      this._dragMoved = false;
      this.reloadNotifyTimer = null;
      this.hasBootstrapped = false;

      this.simTime = 0;
      this.targetFps = 60;
      this.userTargetFps = 60;
      this.isOccluded = false;
      this.lowPowerMode = false;
      this.typingFxEnabled = true;
      this._frameCounter = 0;
      this._throttleFishMesh = false;
      this.energyMotes = [];
      this.voltArcs = [];
      this.enterBeams = [];
      this._seabedShakeTimer = 0;
      this._seabedShakeDur = 0.4;
      this._seabedShakeAmp = 0;
      this.feverRemaining = 0;
      this.deepCurrentRemaining = 0;
      this.feedBar = 0;
      this.algaeLevel = 0;

      this._updateScale();
      this.app.ticker.maxFPS = 60;
      this.app.ticker.add(() => this._tick());

      if (this.canvas && typeof this.canvas.addEventListener === "function") {
        this.canvas.addEventListener("webglcontextlost", (ev) => {
          ev.preventDefault();
        }, false);
        this.canvas.addEventListener("webglcontextrestored", () => {
          try {
            if (this.aquascape && this.aquascape.rebuild) this.aquascape.rebuild();
            for (const ent of this.fishEntities.values()) {
              if (ent && ent.rope && ent.rope.geometry && typeof ent.rope.geometry.update === "function") {
                ent.rope.geometry.update();
              }
            }
            this.renderNow();
          } catch (_e) {}
        }, false);
      }
    }

    _updateScale() {
      // v5.1 Cross-DPI normalized height scaling:
      // viewportScale = clamp(logicalH / 1080, 0.55, 1.8) using CSS logical height ONLY.
      // NEVER multiply by window.devicePixelRatio (PixiJS already handles DPR backing buffer).
      // Guarantees identical visual ratios across 768p, 1080p(100%~150% DPI), 2K, and 4K.
      const logicalH = (this.primaryRect && this.primaryRect.height)
        ? this.primaryRect.height
        : ((this.app && this.app.screen && this.app.screen.height) ? this.app.screen.height : this.height);
      this.viewportScale = clamp(logicalH / 1080, 0.55, 1.8);
      this.globalScale = this.viewportScale;
      // Re-normalize all live pets on viewport resize / monitor hotplug
      if (this.petEntities && this.petEntities.size > 0) {
        for (const pent of this.petEntities.values()) {
          if (pent && pent.sprite && pent.sprite.texture) {
            this._applyPetScale(pent, pent.sprite.texture);
          }
        }
      }
    }

    _getPetTargetHeight(petId, isFloater) {
      // Cross-DPI normalized pet heights at 1080p (scaled 1.5x from initial v5.1 lock per user feedback)
      if (petId === "pet_snail_stinky") return 102;
      if (petId === "pet_crab_clank") return 108;
      if (!isFloater) return 108;
      return 126;
    }

    _applyPetScale(pent, tex) {
      if (!pent || !pent.sprite) return;
      const t = tex || pent.sprite.texture;
      const texH = Math.max(32, (t && t.height) ? t.height : 192);
      const petLv = Number((this.petLevels && this.petLevels[pent.id]) || 1);
      // Hard-cap pet level growth scaling <= 1.15x across Lv.1 -> Lv.20
      const lvScale = clamp(1.0 + Math.max(0, petLv - 1) * (0.15 / 19), 1.0, 1.15);
      const targetLogicalH = this._getPetTargetHeight(pent.id, pent.isFloater);
      const vScale = this.viewportScale || clamp((this.height || 1080) / 1080, 0.55, 1.8);
      const sc = (targetLogicalH * vScale * lvScale) / texH;
      pent.baseScale = sc;
      pent.sprite.scale.set((pent.facing || 1) * sc, sc);
    }

    triggerQualityRevealFx(fishUid, qualityKey) {
      const ent = this.fishEntities.get(fishUid);
      if (ent && typeof ent.triggerQualityReveal === "function") {
        ent.triggerQualityReveal(qualityKey);
      }
      if (ent && this.effects) {
        const pal = (root.LuminaMesh && root.LuminaMesh.CROWN_PALETTES && root.LuminaMesh.CROWN_PALETTES[qualityKey])
          ? root.LuminaMesh.CROWN_PALETTES[qualityKey]
          : { mid: "#F6C46D" };
        for (let i = 0; i < 16; i++) {
          this.effects.spawnBubble(ent.x + (Math.random() - 0.5) * 44, ent.y + (Math.random() - 0.5) * 28, true, 0.85);
        }
        if (this.effects.spawnSparkBurst) {
          this.effects.spawnSparkBurst(ent.x, ent.y, pal.mid, 18);
        }
      }
    }

    _getHScale() {
      const refH = (this.primaryRect && this.primaryRect.height) ? this.primaryRect.height : this.height;
      return clamp(refH / 1080, 0.72, 1.6);
    }

    _applyEnvToMetrics(env) {
      if (!env) return;
      const sx = this.width / Math.max(1, env.screenWidth || this.width);
      const sy = this.height / Math.max(1, env.screenHeight || this.height);
      this.monitors = (env.monitors || []).map((m) => ({
        left: (m.left || 0) * sx,
        top: (m.top || 0) * sy,
        right: (m.right || m.width || this.width) * sx,
        bottom: (m.bottom || m.height || this.height) * sy,
        width: (m.width || this.width) * sx,
        height: (m.height || this.height) * sy,
        primary: Boolean(m.primary)
      })).sort((a, b) => a.left - b.left);
      if (env.primary) {
        this.primaryRect = {
          left: (env.primary.left || 0) * sx,
          top: (env.primary.top || 0) * sy,
          width: (env.primary.width || this.width) * sx,
          height: (env.primary.height || this.height) * sy
        };
      } else {
        this.primaryRect = { left: 0, top: 0, width: this.width, height: this.height };
      }
      this._updateScale();
    }

    setScreenLayout(env) {
      if (!env) return;
      this._lastEnv = env;
      this._applyEnvToMetrics(env);
      this.aquascape.setLayout(this.monitors);
      if (this.hasBootstrapped) {
        this.aquascape.sync(this.tankSpec, Object.values(this.decorById), this.aquascape.equippedIds, true, this.aquascape.placedDecor);
      }
      this.effects.setLayout(this.monitors, this.primaryRect);
    }

    markBootstrapped() {
      this.hasBootstrapped = true;
    }

    renderNow() {
      try {
        if (this.app && this.app.renderer && this.app.stage) {
          this.app.renderer.render(this.app.stage);
        }
      } catch (_e) {}
    }

    setTargetFps(fps) {
      if (fps > 0 && fps <= 10) {
        this.isOccluded = true;
        this.targetFps = 5;
      } else {
        this.isOccluded = false;
        const norm = (fps === 24 || fps === 30 || fps === 60) ? fps : 60;
        this.userTargetFps = norm;
        this.targetFps = norm;
      }
      if (this.app.ticker) {
        this.app.ticker.maxFPS = this.targetFps;
      }
    }

    setLowPowerMode(enabled) {
      this.lowPowerMode = Boolean(enabled);
      if (this.aquascape && this.aquascape.setLowPowerMode) {
        this.aquascape.setLowPowerMode(this.lowPowerMode);
      }
      if (this.effects && this.effects.setLowPowerMode) {
        this.effects.setLowPowerMode(this.lowPowerMode);
      }
      const moteCap = this.lowPowerMode ? 12 : 24;
      while (this.energyMotes.length > moteCap) {
        const old = this.energyMotes.shift();
        if (old && old.sprite) {
          if (old.sprite.parent) this.effects.fxLayer.removeChild(old.sprite);
          if (!old.sprite.destroyed) old.sprite.destroy();
        }
      }
    }

    _formatPushSec(sec) {
      const total = Math.max(1, Math.round(Number(sec) || 0));
      const m = Math.floor(total / 60);
      const s = total % 60;
      if (m > 0 && s > 0) return `-${m}m${s}s`;
      if (m > 0) return `-${m}m`;
      return `-${s}s`;
    }

    triggerSeabedShake(amp, dur, focusX) {
      const effAmp = (this.lowPowerMode ? 0.55 : 1.0) * Number(amp || 6);
      const effDur = Math.max(0.18, Number(dur || 0.38));
      this._seabedShakeAmp = Math.max(this._seabedShakeAmp * (this._seabedShakeTimer > 0 ? (this._seabedShakeTimer / Math.max(0.01, this._seabedShakeDur)) : 0), effAmp);
      this._seabedShakeDur = Math.max(this._seabedShakeTimer, effDur);
      this._seabedShakeTimer = Math.max(this._seabedShakeTimer, effDur);
      const fx = clamp(typeof focusX === "number" ? focusX : this.width * 0.5, 80, this.width - 80);
      const bubs = this.lowPowerMode ? 3 : (effAmp >= 10 ? 7 : 4);
      for (let i = 0; i < bubs; i++) {
        const bx = clamp(fx + (Math.random() - 0.5) * 340, 48, this.width - 48);
        const by = root.LuminaAquascape.getSandY(bx, this.width, this.height, this.monitors) - 6;
        this.effects.spawnBubble(bx, by, true, 0.55 + Math.random() * 0.45);
      }
    }

    _spawnKeystrokeMote(combo) {
      if (!this.typingFxEnabled || !this.effects || !this.effects.fxLayer) return;
      const cap = this.lowPowerMode ? 12 : 24;
      if (this.energyMotes.length >= cap) return;
      const activeFish = Array.from(this.fishEntities.values()).filter((e) => !e.exiting && !e.entering);
      if (activeFish.length === 0) return;
      const producers = activeFish.filter((e) => Number(e.stage || 0) >= 1 && !e.hungry);
      const pool = producers.length > 0 ? producers : activeFish;
      const target = pool[Math.floor(Math.random() * pool.length)];
      if (!target) return;

      const pm = this.primaryRect || { left: 0, top: 0, width: this.width, height: this.height };
      const sx = pm.left + pm.width * (0.28 + Math.random() * 0.44);
      const sy = pm.top + pm.height - 12;
      const cVal = Number(combo || 0);
      const isFever = this.feverRemaining > 0;
      const isGold = Boolean(isFever || cVal >= 30);
      const tex = isGold
        ? (this.effects.texEnergyOrbGold || this.effects.texStarGold)
        : (this.effects.texEnergyOrbAqua || this.effects.texStarAqua);
      const sp = new PIXI.Sprite(tex);
      sp.anchor.set(0.5);
      sp.blendMode = PIXI.BLEND_MODES.ADD;
      const sz = (isFever ? 34 : (cVal >= 30 ? 28 : 24)) * this.globalScale;
      sp.width = sz;
      sp.height = sz;
      sp.alpha = 0.94;
      sp.position.set(sx, sy);
      this.effects.fxLayer.addChild(sp);

      const ctrlX = (sx + clamp(target.x, 40, this.width - 40)) * 0.5 + (Math.random() - 0.5) * 200;
      const ctrlY = Math.min(sy, clamp(target.y, 60, this.height - 80)) - (90 + Math.random() * 140);
      this.energyMotes.push({
        sprite: sp,
        targetUid: target.uid,
        startX: sx,
        startY: sy,
        ctrlX,
        ctrlY,
        trail: [{ x: sx, y: sy }],
        age: 0,
        dur: 0.48 + Math.random() * 0.14,
        baseSize: sz,
        gold: isGold
      });
    }

    setDisplayFishLimit(limit) {
      const next = Math.max(15, Math.min(150, Math.round(Number(limit) || 30)));
      this.displayFishLimit = next;
      this._reconcileCrowd(true);
    }

    setSelectedFish(uid) {
      this.selectedFishUid = uid || null;
      for (const [id, ent] of this.fishEntities.entries()) {
        ent.isSelected = Boolean(this.selectedFishUid && id === this.selectedFishUid);
      }
    }

    hasOverride(id) {
      return this.textureCache.has(`override:${id}`);
    }

    _getBaseSpriteStem(spec) {
      if (!spec || !spec.base_sprite) return "";
      const parts = String(spec.base_sprite).split("/");
      const fname = parts[parts.length - 1] || "";
      return fname.replace(/\.png$/i, "");
    }

    _tintCanvasFromTexture(tex, tintPalette) {
      const src = tex && tex.baseTexture && tex.baseTexture.resource && tex.baseTexture.resource.source;
      if (!src) return null;
      const w = Math.max(16, Math.min(512, tex.width || src.width || 256));
      const h = Math.max(16, Math.min(512, tex.height || src.height || 192));
      const c = document.createElement("canvas");
      c.width = w;
      c.height = h;
      const ctx = c.getContext("2d");
      const tp = tintPalette || {};
      const hue = Number(tp.hue_shift || 0);
      const sat = typeof tp.saturation === "number" ? tp.saturation : 1.0;
      const bri = typeof tp.brightness === "number" ? tp.brightness : 1.0;
      const isIdentity = Boolean(tp.identity) || (hue === 0 && sat === 1 && bri === 1 && !tp.tint_hex);
      if (isIdentity) {
        ctx.drawImage(src, 0, 0, w, h);
        return c;
      }
      if ("filter" in ctx) {
        ctx.filter = `hue-rotate(${hue}deg) saturate(${sat}) brightness(${bri})`;
      }
      ctx.drawImage(src, 0, 0, w, h);
      if ("filter" in ctx) ctx.filter = "none";
      if (tp.tint_hex) {
        ctx.globalCompositeOperation = "soft-light";
        ctx.globalAlpha = 0.52;
        ctx.fillStyle = tp.tint_hex;
        ctx.fillRect(0, 0, w, h);
        ctx.globalCompositeOperation = "destination-in";
        ctx.globalAlpha = 1.0;
        ctx.drawImage(src, 0, 0, w, h);
        ctx.globalCompositeOperation = "source-over";
      }
      return c;
    }

    _getLayerForEntity(ent) {
      if (!ent) return this.fishLayer;
      if (ent.motionProfile === "deep_whale") return this.pelagicBgLayer;
      if (ent.ecologyLayer === "benthic") return this.benthicLayer;
      return this.fishLayer;
    }

    _removeEntityContainer(ent) {
      if (!ent || !ent.container) return;
      if (ent.container.parent) ent.container.parent.removeChild(ent.container);
    }

    _getEnvWhaleTint() {
      const pal = (this.tankSpec && this.tankSpec.water_palette) || {};
      const top = String(pal.top || "#9AC8E8").replace("#", "");
      if (top.length !== 6) return 0xd4e8f8;
      const r = Math.min(255, Math.round(parseInt(top.slice(0, 2), 16) * 0.45 + 255 * 0.55));
      const g = Math.min(255, Math.round(parseInt(top.slice(2, 4), 16) * 0.45 + 255 * 0.55));
      const b = Math.min(255, Math.round(parseInt(top.slice(4, 6), 16) * 0.45 + 255 * 0.55));
      return (r << 16) | (g << 8) | b;
    }

    setGlobalPointer(x, y) {
      if (typeof x === "number" && typeof y === "number" && Number.isFinite(x) && Number.isFinite(y)) {
        this.globalPointerX = x;
        this.globalPointerY = y;
      }
    }

    getPreviewUrl(id, kind, spec, variant) {
      if (this.assetOverrides[id]) {
        return this.assetOverrides[id];
      }
      const varKey = kind === "item"
        ? `item:${id}`
        : ((kind === "fish" && variant && variant !== "normal") ? `${id}:${variant}` : id);
      if (this.previewUrls.has(varKey)) {
        return this.previewUrls.get(varKey);
      }
      let canvas;
      if (kind === "event") {
        const evTex = buildEventSpriteTexture(id);
        this.textureCache.set(texKey, evTex);
        return evTex;
      } else if (kind === "item") {
        canvas = buildItemFallbackCanvas(id, spec);
      } else if (kind === "tank") {
        canvas = buildTankBgFallbackCanvas(spec, 320, 180);
      } else if (kind === "pet") {
        canvas = buildPetFallbackCanvas(spec);
      } else if (kind === "decor") {
        canvas = buildDecorFallbackCanvas(spec);
      } else if (kind === "fish" && spec && String(spec.body_template || "").startsWith("fauna_")) {
        const baseStem = this._getBaseSpriteStem(spec);
        if (baseStem && !spec.prefer_fallback_when_base_only) {
          if (this.textureCache.has(`override:${baseStem}`)) {
            const tinted = this._tintCanvasFromTexture(this.textureCache.get(`override:${baseStem}`), spec.tint_palette);
            if (tinted) {
              const tintedUrl = tinted.toDataURL("image/png");
              this.previewUrls.set(varKey, tintedUrl);
              return tintedUrl;
            }
          } else if (this.assetOverrides && this.assetOverrides[baseStem]) {
            this.ensureAssetLoaded(baseStem);
          }
        }
        canvas = buildMarineFaunaFallbackCanvas(spec);
      } else if (root.LuminaFishDNA && typeof root.LuminaFishDNA.composeFishCanvas === "function" && spec && !String(spec.id || "").startsWith("t1_") && !String(spec.id || "").startsWith("t2_")) {
        canvas = root.LuminaFishDNA.composeFishCanvas(spec, variant || spec.default_variant || "normal");
      } else {
        canvas = buildFishFallbackCanvas(spec);
      }
      const url = canvas.toDataURL("image/png");
      this.previewUrls.set(varKey, url);
      return url;
    }

    _isTextureUsable(tex) {
      return Boolean(tex && tex.baseTexture && !tex.baseTexture.destroyed);
    }

    _isTextureReferenced(tex) {
      if (!tex) return false;
      for (const ent of this.fishEntities.values()) {
        if (ent && ent.rope && ent.rope.texture === tex) return true;
      }
      for (const pent of this.petEntities.values()) {
        if (pent && pent.sprite && pent.sprite.texture === tex) return true;
      }
      for (const evItem of this.eventSprites.values()) {
        if (evItem && evItem.sprite && evItem.sprite.texture === tex) return true;
      }
      return false;
    }

    getTexture(id, kind, spec, variant) {
      const overrideKey = `override:${id}`;
      if (this.textureCache.has(overrideKey)) {
        const cachedOv = this.textureCache.get(overrideKey);
        if (this._isTextureUsable(cachedOv)) return cachedOv;
        this.textureCache.delete(overrideKey);
      }
      if (this.assetOverrides && this.assetOverrides[id]) {
        this.ensureAssetLoaded(id);
      }
      // v5.2 Priority 2: 7 core base_sprite + tint_palette soft-light recolor
      if (kind === "fish" && spec && spec.base_sprite && !spec.prefer_fallback_when_base_only) {
        const baseStem = this._getBaseSpriteStem(spec);
        if (baseStem) {
          const tintKey = `tinted:${id}`;
          if (this.textureCache.has(tintKey)) {
            const ct = this.textureCache.get(tintKey);
            if (this._isTextureUsable(ct)) return ct;
            this.textureCache.delete(tintKey);
          }
          const baseOvKey = `override:${baseStem}`;
          if (this.textureCache.has(baseOvKey)) {
            const tintedCanvas = this._tintCanvasFromTexture(this.textureCache.get(baseOvKey), spec.tint_palette);
            if (tintedCanvas) {
              const tTex = PIXI.Texture.from(tintedCanvas);
              this.textureCache.set(tintKey, tTex);
              return tTex;
            }
          } else if (this.assetOverrides && this.assetOverrides[baseStem]) {
            this.ensureAssetLoaded(baseStem);
          }
        }
      }
      const texKey = (kind === "fish" && variant && variant !== "normal") ? `${id}:${variant}` : id;
      if (this.textureCache.has(texKey)) {
        const cached = this.textureCache.get(texKey);
        if (this._isTextureUsable(cached)) return cached;
        this.textureCache.delete(texKey);
      }
      let canvas;
      if (kind === "event") {
        const evTex = buildEventSpriteTexture(id);
        this.textureCache.set(texKey, evTex);
        return evTex;
      } else if (kind === "tank") {
        canvas = buildTankBgFallbackCanvas(spec, 1280, 720);
      } else if (kind === "pet") {
        canvas = buildPetFallbackCanvas(spec);
      } else if (kind === "decor") {
        canvas = buildDecorFallbackCanvas(spec);
      } else if (kind === "fish" && spec && String(spec.body_template || "").startsWith("fauna_")) {
        canvas = buildMarineFaunaFallbackCanvas(spec);
      } else if (root.LuminaFishDNA && typeof root.LuminaFishDNA.composeFishCanvas === "function" && spec && !String(spec.id || "").startsWith("t1_") && !String(spec.id || "").startsWith("t2_")) {
        canvas = root.LuminaFishDNA.composeFishCanvas(spec, variant || spec.default_variant || "normal");
      } else {
        canvas = buildFishFallbackCanvas(spec);
      }
      const tex = PIXI.Texture.from(canvas);
      this.textureCache.set(texKey, tex);
      return tex;
    }

    ensureAssetLoaded(id) {
      if (!id) return Promise.resolve();
      const uri = this.assetOverrides && this.assetOverrides[id];
      if (!uri) return Promise.resolve();
      const overrideKey = `override:${id}`;
      const existingTex = this.textureCache.get(overrideKey);
      if (this._isTextureUsable(existingTex) && existingTex.__luminaSrc === uri) {
        return Promise.resolve();
      }
      const inflight = this._loadingAssets.get(id);
      if (inflight && inflight.uri === uri) {
        return inflight.promise;
      }

      const promise = new Promise((resolve) => {
        const img = new Image();
        img.crossOrigin = "anonymous";
        const cleanup = () => {
          const cur = this._loadingAssets.get(id);
          if (cur && cur.promise === promise) {
            this._loadingAssets.delete(id);
          }
          resolve();
        };
        img.onload = () => {
          // Ignore stale load if manifest URL changed while downloading
          if (!this.assetOverrides || this.assetOverrides[id] !== uri) {
            cleanup();
            return;
          }
          const baseTex = new PIXI.BaseTexture(img);
          baseTex.setRealSize(img.naturalWidth || img.width || 256, img.naturalHeight || img.height || 256);
          const tex = new PIXI.Texture(baseTex);
          tex.__luminaSrc = uri;

          const staleCandidates = [
            this.textureCache.get(overrideKey),
            this.textureCache.get(id),
            this.textureCache.get(`${id}:shiny`),
            this.textureCache.get(`${id}:crystal`)
          ];
          this.textureCache.set(overrideKey, tex);

          if (id.startsWith("mf_base_")) {
            // Invalidate cached fallback preview URLs for every species derived from this master sprite
            for (const sp of Object.values(this.fishById)) {
              if (!sp || !sp.id || sp.prefer_fallback_when_base_only || this.hasOverride(sp.id)) continue;
              if (this._getBaseSpriteStem(sp) === id) {
                this.previewUrls.delete(sp.id);
                this.textureCache.delete(`tinted:${sp.id}`);
              }
            }
          }
          // Swap ALL live entities onto the new texture BEFORE disposing any old texture
          for (const ent of this.fishEntities.values()) {
            if (ent.spec && ent.spec.id === id) {
              try { ent.setTexture(tex); } catch (_e) {}
            } else if (
              ent.spec &&
              id.startsWith("mf_base_") &&
              !ent.spec.prefer_fallback_when_base_only &&
              !this.hasOverride(ent.spec.id) &&
              this._getBaseSpriteStem(ent.spec) === id
            ) {
              const tintedCanvas = this._tintCanvasFromTexture(tex, ent.spec.tint_palette);
              if (tintedCanvas) {
                const tTex = PIXI.Texture.from(tintedCanvas);
                this.textureCache.set(`tinted:${ent.spec.id}`, tTex);
                try { ent.setTexture(tTex); } catch (_e) {}
              }
            }
          }
          for (const pent of this.petEntities.values()) {
            if (pent.id === id) {
              pent.sprite.texture = tex;
              this._applyPetScale(pent, tex);
            }
          }
          if (id.startsWith("crown_") && root.LuminaMesh && root.LuminaMesh.setCrownOverrideTexture) {
            const qKey = id.slice("crown_".length);
            root.LuminaMesh.setCrownOverrideTexture(qKey, tex);
          }
          for (const evItem of this.eventSprites.values()) {
            if (evItem.kind === id && evItem.sprite) {
              evItem.sprite.texture = tex;
              this._applyEventSpriteScale(evItem, tex);
            }
          }
          const activeBgId = (this.tankSpec && this.tankSpec.id)
            ? `${this.tankSpec.id}_bg`
            : this.aquascape.getActiveBgId();
          const eqIds = this.aquascape.equippedIds || [];
          if (!this._batchLoading && (id === activeBgId || eqIds.includes(id))) {
            this.aquascape.sync(this.tankSpec, Object.values(this.decorById), eqIds, true);
          }

          this.textureCache.delete(id);
          this.textureCache.delete(`${id}:shiny`);
          this.textureCache.delete(`${id}:crystal`);
          for (const oldTex of staleCandidates) {
            if (oldTex && oldTex !== tex && !this._isTextureReferenced(oldTex)) {
              try { oldTex.destroy(true); } catch (_e) {}
            }
          }

          if (this.reloadNotifyTimer) clearTimeout(this.reloadNotifyTimer);
          this.reloadNotifyTimer = setTimeout(() => {
            if (this.cb.onAssetsReloaded) this.cb.onAssetsReloaded();
          }, 120);
          cleanup();
        };
        img.onerror = cleanup;
        img.src = uri;
      });
      this._loadingAssets.set(id, { uri, promise });
      return promise;
    }

    reloadAssets(manifest, priorityIds) {
      if (!manifest || typeof manifest !== "object") return Promise.resolve();
      const prevOverrides = this.assetOverrides || {};
      let aquascapeDirty = false;
      const activeBgId = (this.tankSpec && this.tankSpec.id)
        ? `${this.tankSpec.id}_bg`
        : this.aquascape.getActiveBgId();
      const eqIds = this.aquascape.equippedIds || [];

      for (const cacheKey of Array.from(this.textureCache.keys())) {
        if (!cacheKey.startsWith("override:")) continue;
        const assetId = cacheKey.slice("override:".length);
        const nextUrl = manifest[assetId];
        if (!nextUrl) {
          // Asset removed: swap live entities back to fallback FIRST, then destroy stale texture
          const stale = this.textureCache.get(cacheKey);
          this.textureCache.delete(cacheKey);
          this._loadingAssets.delete(assetId);
          this.previewUrls.delete(assetId);
          for (const ent of this.fishEntities.values()) {
            if (ent.spec && ent.spec.id === assetId && ent.rope && ent.rope.texture === stale) {
              try { ent.setTexture(this.getTexture(assetId, "fish", ent.spec, ent.variant)); } catch (_e) {}
            }
          }
          for (const pent of this.petEntities.values()) {
            if (pent.id === assetId && pent.sprite && pent.sprite.texture === stale) {
              const fbPetTex = this.getTexture(assetId, "pet", this.petById[assetId]);
              pent.sprite.texture = fbPetTex;
              this._applyPetScale(pent, fbPetTex);
            }
          }
          for (const evItem of this.eventSprites.values()) {
            if (evItem.kind === assetId && evItem.sprite && evItem.sprite.texture === stale) {
              const fbTex = this.getTexture(assetId, "event");
              evItem.sprite.texture = fbTex;
              this._applyEventSpriteScale(evItem, fbTex);
            }
          }
          if (stale && !this._isTextureReferenced(stale)) {
            try { stale.destroy(true); } catch (_e) {}
          }
          if (assetId === activeBgId || eqIds.includes(assetId) || assetId.startsWith("tank")) {
            aquascapeDirty = true;
          }
        } else if (prevOverrides[assetId] !== nextUrl) {
          // Asset URL changed: keep old texture alive until ensureAssetLoaded() swaps safely
          this._loadingAssets.delete(assetId);
          if (assetId === activeBgId || eqIds.includes(assetId) || assetId.startsWith("tank")) {
            aquascapeDirty = true;
          }
        }
      }

      this.assetOverrides = { ...manifest };
      for (const id of Object.keys(manifest)) {
        const uri = manifest[id];
        if (uri) this.previewUrls.set(id, uri);
      }

      const rawTargets = [];
      if (Array.isArray(priorityIds)) {
        for (const id of priorityIds) rawTargets.push(id);
      } else {
        rawTargets.push(activeBgId);
        for (const ent of this.fishEntities.values()) {
          if (ent.spec && ent.spec.id) {
            rawTargets.push(ent.spec.id);
            const bStem = this._getBaseSpriteStem(ent.spec);
            if (bStem && !ent.spec.prefer_fallback_when_base_only) rawTargets.push(bStem);
          }
        }
        for (const pid of this.petEntities.keys()) rawTargets.push(pid);
        for (const evItem of this.eventSprites.values()) {
          if (evItem.kind) rawTargets.push(evItem.kind);
        }
        for (const key of Object.keys(manifest)) {
          if (key.startsWith("mf_base_")) rawTargets.push(key);
        }
        for (const did of eqIds) rawTargets.push(did);
      }

      const seen = new Set();
      const targetIds = [];
      for (const id of rawTargets) {
        if (!id || seen.has(id) || !manifest[id]) continue;
        seen.add(id);
        targetIds.push(id);
      }

      this._batchLoading = true;
      const pendingPromises = targetIds.map((id) => this.ensureAssetLoaded(id));
      const finalize = () => {
        this._batchLoading = false;
        const touchesAquascape = aquascapeDirty || targetIds.some(
          (id) => id === activeBgId || eqIds.includes(id)
        );
        if (touchesAquascape && this.tankSpec) {
          this.aquascape.sync(this.tankSpec, Object.values(this.decorById), eqIds, true);
        }
      };

      if (pendingPromises.length === 0) {
        finalize();
        return Promise.resolve();
      }
      const timeout = new Promise((resolve) => setTimeout(resolve, 1800));
      return Promise.race([Promise.all(pendingPromises), timeout]).then(finalize, finalize);
    }

    syncCatalogs(catalogs) {
      if (!catalogs) return;
      if (Array.isArray(catalogs.fish)) {
        this.fishById = {};
        for (const f of catalogs.fish) this.fishById[f.id] = f;
      }
      if (Array.isArray(catalogs.pets)) {
        this.petById = {};
        for (const p of catalogs.pets) this.petById[p.id] = p;
      }
      if (Array.isArray(catalogs.decor)) {
        this.decorById = {};
        for (const d of catalogs.decor) this.decorById[d.id] = d;
      }
      if (catalogs.tank) {
        this.tankSpec = catalogs.tank;
      }
    }

    _spawnOwnedEntity(f, spawnAtEdge) {
      const spec = this.fishById[f.species_id];
      if (!spec) return null;
      const segs = (this.lowPowerMode || this.displayFishLimit > 45) ? 10 : 14;
      const variant = f.variant || "normal";
      const tex = this.getTexture(spec.id, "fish", spec, variant);
      const ent = new root.LuminaMesh.FishMeshEntity(f.uid, spec, tex, 134, segs);
      ent.stage = f.stage || 0;
      ent.variant = variant;
      ent.quality = f.quality || null;
      ent.qualityRevealed = Boolean(f.quality_revealed);
      ent.hungry = Boolean(f.hungry);
      ent.feedingCdUntil = Number(f.feeding_cd_until || 0);
      ent.isSelected = Boolean(this.selectedFishUid && f.uid === this.selectedFishUid);
      ent.envTintHex = this._getEnvWhaleTint();

      if (ent.motionProfile === "garden_eel") {
        ent.burrowX = clamp((f.x_norm || (0.18 + Math.random() * 0.64)) * this.width, 72, this.width - 72);
        ent.x = ent.burrowX;
        ent.burrowSandY = root.LuminaAquascape.getSandY(ent.x, this.width, this.height, this.monitors) + 4;
        ent.y = ent.burrowSandY;
        ent.vx = 0;
        ent.vy = 0;
        ent.entering = false;
      } else if (ent.motionProfile === "deep_whale") {
        const fromLeft = Math.random() < 0.5;
        ent.x = fromLeft ? -this.width * 0.35 : this.width * 1.35;
        ent.facing = fromLeft ? 1 : -1;
        ent.vx = ent.facing * 20;
        ent.targetX = fromLeft ? this.width * 1.65 : -this.width * 0.65;
        const tTop = root.LuminaAquascape.getLocalTop ? root.LuminaAquascape.getLocalTop(this.width * 0.5, this.monitors) : 0;
        const tBot = root.LuminaAquascape.getSandY(this.width * 0.5, this.width, this.height, this.monitors);
        ent.y = tTop + Math.max(120, (tBot - tTop) * (0.28 + Math.random() * 0.22));
        ent.targetY = ent.y;
        ent.entering = false;
      } else if (ent.ecologyLayer === "benthic") {
        ent.x = clamp((f.x_norm || (0.14 + Math.random() * 0.72)) * this.width, 64, this.width - 64);
        const floorB = root.LuminaAquascape.getSandY(ent.x, this.width, this.height, this.monitors) - 10 * this.viewportScale;
        ent.y = floorB;
        ent.targetX = this.width * (0.10 + Math.random() * 0.80);
        ent.targetY = floorB;
      } else if (spawnAtEdge) {
        const fromLeft = Math.random() < 0.5;
        ent.x = fromLeft ? -110 : this.width + 110;
        ent.facing = fromLeft ? 1 : -1;
        ent.vx = ent.facing * 90;
        ent.entering = true;
        ent.targetX = this.width * (0.12 + Math.random() * 0.76);
      } else {
        ent.x = (f.x_norm || 0.5) * this.width;
        ent.targetX = this.width * (0.08 + Math.random() * 0.84);
      }
      if (ent.ecologyLayer !== "benthic" && ent.motionProfile !== "deep_whale") {
        const floorAtX = root.LuminaAquascape.getSandY(clamp(ent.x, 40, this.width - 40), this.width, this.height, this.monitors);
        const topAtX = root.LuminaAquascape.getLocalTop ? root.LuminaAquascape.getLocalTop(clamp(ent.x, 40, this.width - 40), this.monitors) : 0;
        ent.y = spawnAtEdge
          ? topAtX + 95 + Math.random() * Math.max(120, floorAtX - topAtX - 210)
          : clamp((f.y_norm || 0.45) * this.height, topAtX + 80, floorAtX - 70);
        ent.targetY = topAtX + 95 + Math.random() * Math.max(120, floorAtX - topAtX - 210);
      }
      this._getLayerForEntity(ent).addChild(ent.container);
      this.fishEntities.set(f.uid, ent);
      return ent;
    }

    summonFishToView(uid) {
      if (!uid) return;
      let ent = this.fishEntities.get(uid);
      if (!ent) {
        const rec = this.ownedFishByUid.get(uid);
        if (!rec) return;
        ent = this._spawnOwnedEntity(rec, true);
      }
      if (!ent) return;
      ent.exiting = false;
      const centerX = this.primaryRect ? (this.primaryRect.left + this.primaryRect.width * 0.5) : this.width * 0.5;
      const centerY = this.primaryRect ? (this.primaryRect.top + this.primaryRect.height * 0.48) : this.height * 0.48;
      if (ent.x < 40) {
        ent.x = -20;
        ent.vx = 140;
      } else if (ent.x > this.width - 40) {
        ent.x = this.width + 20;
        ent.vx = -140;
      } else {
        ent.vx = (centerX >= ent.x ? 1 : -1) * Math.max(80, Math.abs(ent.vx));
      }
      ent.targetX = centerX + (Math.random() - 0.5) * 160;
      ent.targetY = clamp(centerY + (Math.random() - 0.5) * 120, 120, this.height * 0.72);
      ent.entering = ent.x < 0 || ent.x > this.width;
      ent.triggerPlayfulSpin();
      this.setSelectedFish(uid);
    }

    spawnTimeSpringBurst(fishUid) {
      const ent = fishUid ? this.fishEntities.get(fishUid) : null;
      const bx = ent ? clamp(ent.x, 80, this.width - 80) : this.width * 0.5;
      const by = ent ? clamp(ent.y, 80, this.height - 80) : this.height * 0.45;
      this.effects.spawnShockwave(bx, by, 0xffe48a, 0.9, 3.6);
      this.effects.spawnBurst(bx, by, 18, true);
      for (let i = 0; i < 6; i++) {
        this.effects.spawnBubble(bx + (Math.random() - 0.5) * 44, by + (Math.random() - 0.5) * 28, true, 0.62);
      }
      this.effects.spawnFloatingText(bx, by - 28, "發條加速!", "#FFE892");
    }

    _reconcileCrowd(initialFill) {
      const limit = this.displayFishLimit;
      const activeOwnedUids = new Set(this.ownedFishRecords.map((f) => f.uid));

      for (const [uid, ent] of this.fishEntities.entries()) {
        if (!activeOwnedUids.has(uid)) {
          this._removeEntityContainer(ent);
          ent.destroy();
          this.fishEntities.delete(uid);
        }
      }

      // Self-heal any fish entity whose texture got destroyed, container detached, or coords became NaN
      for (const ent of this.fishEntities.values()) {
        if (!ent || !ent.container || ent.container.destroyed) continue;
        const desiredLayer = this._getLayerForEntity(ent);
        if (ent.container.parent !== desiredLayer) {
          desiredLayer.addChild(ent.container);
        }
        ent.envTintHex = this._getEnvWhaleTint();
        if (ent.rope && !this._isTextureUsable(ent.rope.texture) && ent.spec) {
          try { ent.setTexture(this.getTexture(ent.spec.id, "fish", ent.spec, ent.variant)); } catch (_e) {}
        }
        if (!Number.isFinite(ent.x) || !Number.isFinite(ent.y)) {
          ent.x = this.width * 0.5;
          ent.y = this.height * 0.45;
          ent.vx = 40;
          ent.vy = 0;
        }
      }

      const isDedicatedSlot = (f) => {
        const sp = this.fishById[f.species_id];
        return Boolean(sp && (sp.ecology_layer === "benthic" || sp.ecology_layer === "pelagic_show"));
      };
      // Always display dedicated benthic & pelagic_show fauna regardless of mid-water displayFishLimit
      for (const f of this.ownedFishRecords) {
        if (!isDedicatedSlot(f)) continue;
        let ent = this.fishEntities.get(f.uid);
        if (!ent) ent = this._spawnOwnedEntity(f, false);
        if (ent) {
          ent.exiting = false;
          ent.stage = f.stage || 0;
          ent.quality = f.quality || null;
          ent.qualityRevealed = Boolean(f.quality_revealed);
          ent.hungry = Boolean(f.hungry);
          ent.feedingCdUntil = Number(f.feeding_cd_until || 0);
          ent.isSelected = Boolean(this.selectedFishUid && f.uid === this.selectedFishUid);
        }
      }

      const regularRecords = this.ownedFishRecords.filter((f) => !isDedicatedSlot(f));
      if (regularRecords.length <= limit) {
        for (const f of regularRecords) {
          let ent = this.fishEntities.get(f.uid);
          if (!ent) ent = this._spawnOwnedEntity(f, false);
          if (ent) {
            ent.exiting = false;
            ent.stage = f.stage || 0;
            ent.quality = f.quality || null;
            ent.qualityRevealed = Boolean(f.quality_revealed);
            ent.hungry = Boolean(f.hungry);
            ent.feedingCdUntil = Number(f.feeding_cd_until || 0);
            ent.isSelected = Boolean(this.selectedFishUid && f.uid === this.selectedFishUid);
          }
        }
      } else {
        let visibleCount = 0;
        for (const ent of this.fishEntities.values()) {
          const rec = this.ownedFishByUid.get(ent.uid);
          if (rec) {
            ent.stage = rec.stage || 0;
            ent.quality = rec.quality || null;
            ent.qualityRevealed = Boolean(rec.quality_revealed);
            ent.hungry = Boolean(rec.hungry);
            ent.feedingCdUntil = Number(rec.feeding_cd_until || 0);
            ent.isSelected = Boolean(this.selectedFishUid && ent.uid === this.selectedFishUid);
          }
          if (!ent.exiting && ent.ecologyLayer !== "benthic" && ent.ecologyLayer !== "pelagic_show") visibleCount++;
        }
        if (visibleCount < limit) {
          const waiting = regularRecords
            .filter((f) => !this.fishEntities.has(f.uid))
            .sort((a, b) => Number(a.cooldown_remain || 99999) - Number(b.cooldown_remain || 99999));
          for (const f of waiting) {
            if (visibleCount >= limit) break;
            this._spawnOwnedEntity(f, !initialFill);
            visibleCount++;
          }
        } else if (visibleCount > limit) {
          let toExit = visibleCount - limit;
          for (const ent of this.fishEntities.values()) {
            if (toExit <= 0) break;
            if (!ent.exiting && ent.uid !== this.selectedFishUid && ent.ecologyLayer !== "benthic" && ent.ecologyLayer !== "pelagic_show") {
              ent.exiting = true;
              ent.exitDir = ent.x < this.width * 0.5 ? -1 : 1;
              toExit--;
            }
          }
        }
      }
    }

    _ensureDropSprite(d) {
      if (!d || !d.drop_id || this.dropSprites.has(d.drop_id)) return;
      const sp = new PIXI.Sprite(d.is_star_pearl ? this.effects.texPearlStar : this.effects.texPearl);
      sp.anchor.set(0.5);
      const sz = (d.is_star_pearl ? 46 : 36) * this.globalScale;
      sp.width = sz;
      sp.height = sz;
      const ownerEnt = d.fish_uid ? this.fishEntities.get(d.fish_uid) : null;
      const rawX = ownerEnt ? ownerEnt.x : (d.x_norm || 0.5) * this.width;
      const x = clamp(rawX, 60, this.width - 60);
      const topAtX = root.LuminaAquascape.getLocalTop ? root.LuminaAquascape.getLocalTop(x, this.monitors) : 0;
      const floorY = root.LuminaAquascape.getSandY(x, this.width, this.height, this.monitors) - 16 * this.globalScale;
      const rawY = ownerEnt ? ownerEnt.y : (d.y_norm || 0.4) * this.height;
      const y = clamp(rawY, topAtX + 48, Math.max(topAtX + 64, floorY - 10));
      sp.position.set(x, y);
      this.dropLayer.addChild(sp);
      this.dropSprites.set(d.drop_id, {
        id: d.drop_id,
        sprite: sp,
        baseX: x,
        x,
        y,
        resting: false,
        collecting: false,
        phase: Math.random() * Math.PI * 2
      });
    }

    _collectDropItem(did, item) {
      if (!item || item.collecting) return false;
      item.collecting = true;
      const cx = item.x;
      const cy = item.y;
      if (item.sprite && item.sprite.parent) {
        this.dropLayer.removeChild(item.sprite);
      }
      if (item.sprite && !item.sprite.destroyed) {
        item.sprite.visible = false;
      }
      this.effects.spawnBurst(cx, cy, 14, true);
      if (this.cb.onCollectDrop) this.cb.onCollectDrop(did, cx, cy);
      return true;
    }

    tryCollectDropAt(x, y) {
      const hitR2 = (58 * this.globalScale) ** 2;
      for (const [did, item] of this.dropSprites.entries()) {
        if (item.collecting) continue;
        const dx = item.x - x;
        const dy = item.y - y;
        if (dx * dx + dy * dy <= hitR2) {
          return this._collectDropItem(did, item);
        }
      }
      return false;
    }

    spawnDropCollectFeedback(x, y, label, isStar) {
      const fx = clamp(typeof x === "number" ? x : this.width * 0.5, 80, this.width - 80);
      const fy = clamp(typeof y === "number" ? y : this.height * 0.5, 80, this.height - 80);
      this.effects.spawnFloatingText(fx, fy - 18, label, isStar ? "#FFE892" : "#FFF6DA");
    }

    getFishScreenPos(fishUid) {
      const ent = fishUid ? this.fishEntities.get(fishUid) : null;
      if (!ent) return null;
      return { x: ent.x, y: ent.y };
    }

    playReserveStoreFx(fishUid, fallbackX, fallbackY) {
      const ent = fishUid ? this.fishEntities.get(fishUid) : null;
      const rawX = ent ? ent.x : (typeof fallbackX === "number" ? fallbackX : this.width * 0.5);
      const rawY = ent ? ent.y : (typeof fallbackY === "number" ? fallbackY : this.height * 0.45);
      const fx = clamp(rawX, 50, this.width - 50);
      const fy = clamp(rawY, 50, this.height - 50);
      this.effects.spawnShockwave(fx, fy, 0x9ef8ec, 0.58, 1.85);
      this.effects.spawnShockwave(fx, fy, 0xffe68a, 0.46, 1.35);
      const bubbleCount = this.lowPowerMode ? 6 : 12;
      for (let i = 0; i < bubbleCount; i++) {
        const ang = (i / bubbleCount) * Math.PI * 2;
        const rad = (10 + (i % 3) * 12) * this.globalScale;
        const bx = clamp(fx + Math.cos(ang) * rad, 30, this.width - 30);
        const by = clamp(fy + Math.sin(ang) * rad * 0.65, 30, this.height - 30);
        this.effects.spawnBubble(bx, by, true, 0.62 + (i % 3) * 0.16);
      }
      this.effects.spawnBurst(fx, fy, this.lowPowerMode ? 6 : 10, true);
      this.effects.spawnFloatingText(fx, fy - 24, "移入水池", "#FFF6DA");
    }

    playReserveRetrieveFx(fishUid) {
      const ent = fishUid ? this.fishEntities.get(fishUid) : null;
      const rawX = ent ? ent.x : this.width * 0.5;
      const rawY = ent ? ent.y : this.height * 0.34;
      const fx = clamp(rawX, 60, this.width - 60);
      const fy = clamp(rawY, 60, this.height - 60);
      this.effects.spawnShockwave(fx, fy, 0x9ef8ec, 0.52, 1.65);
      this.effects.spawnShockwave(fx, fy, 0xffe68a, 0.42, 1.25);
      const bubbleCount = this.lowPowerMode ? 5 : 10;
      for (let i = 0; i < bubbleCount; i++) {
        const bx = clamp(fx + (Math.random() - 0.5) * 56 * this.globalScale, 30, this.width - 30);
        const by = clamp(fy + (Math.random() - 0.5) * 32 * this.globalScale, 30, this.height - 30);
        this.effects.spawnBubble(bx, by, true, 0.6 + Math.random() * 0.25);
      }
      this.effects.spawnBurst(fx, fy, this.lowPowerMode ? 5 : 9, true);
      this.effects.spawnFloatingText(fx, fy - 22, "歸隊！", "#FFE892");
    }

    _applyEventSpriteScale(evItem, tex) {
      if (!evItem || !evItem.sprite) return;
      const maxEdge = 112 * this.globalScale;
      const tw = Math.max(16, (tex && tex.width) || 128);
      const th = Math.max(16, (tex && tex.height) || 128);
      const sc = maxEdge / Math.max(tw, th);
      const isDirectional = evItem.kind === "mischievous_octopus" || evItem.kind === "pirate_crab";
      const flip = isDirectional ? (evItem.dir >= 0 ? 1 : -1) : 1;
      evItem.baseScale = sc;
      evItem.sprite.scale.set(sc * flip, sc);
    }

    _syncEvents(events) {
      const activeIds = new Set();
      for (const ev of events || []) {
        activeIds.add(ev.uid);
        if (this.eventSprites.has(ev.uid)) continue;
        const tex = this.getTexture(ev.kind, "event");
        const sp = new PIXI.Sprite(tex);
        sp.anchor.set(0.5);
        const dir = ev.dir || 1;
        const x = dir > 0 ? 120 : this.width - 120;
        const y = clamp((ev.y_norm || 0.45) * this.height, 120, this.height * 0.82);
        sp.position.set(x, y);
        this.eventLayer.addChild(sp);
        const evItem = {
          uid: ev.uid,
          kind: ev.kind,
          sprite: sp,
          x,
          y,
          dir,
          baseScale: 1,
          phase: Math.random() * Math.PI * 2
        };
        this._applyEventSpriteScale(evItem, tex);
        this.eventSprites.set(ev.uid, evItem);
      }
      for (const [uid, item] of this.eventSprites.entries()) {
        if (!activeIds.has(uid)) {
          this.eventLayer.removeChild(item.sprite);
          item.sprite.destroy();
          this.eventSprites.delete(uid);
        }
      }
    }

    syncState(state) {
      if (!state) return;
      this.feverRemaining = Number(state.fever_remaining || 0);
      this.deepCurrentRemaining = Number(state.deep_current_remaining || 0);
      this.feedBar = Number(state.feed_bar || 0);
      this.algaeLevel = Number(state.algae_level || 0);

      if (state.settings && typeof state.settings.display_fish_limit === "number") {
        this.displayFishLimit = clamp(Math.round(state.settings.display_fish_limit), 15, 150);
      }

      const nextTankId = state.active_tank || "tank01_reef";
      if (state.settings) {
        if (typeof state.settings.open_ocean_roaming === "boolean") {
          this.openOceanRoaming = state.settings.open_ocean_roaming;
        }
        if (typeof state.settings.parallax_enabled === "boolean") {
          this.parallaxEnabled = state.settings.parallax_enabled;
        }
        if (typeof state.settings.low_power_mode === "boolean") {
          this.setLowPowerMode(state.settings.low_power_mode);
        }
        if (typeof state.settings.typing_fx_enabled === "boolean") {
          this.typingFxEnabled = state.settings.typing_fx_enabled;
        }
        if (typeof state.settings.target_fps === "number") {
          const nextFps = (state.settings.target_fps === 24 || state.settings.target_fps === 30 || state.settings.target_fps === 60)
            ? state.settings.target_fps
            : 60;
          this.userTargetFps = nextFps;
          if (!this.isOccluded) {
            this.targetFps = nextFps;
            if (this.app.ticker) this.app.ticker.maxFPS = nextFps;
          }
        }
        this.effects.setEnvironment(state.settings.daylight_mode, state.settings.season_mode, nextTankId);
      }
      const tankChanged = this.currentTankId && this.currentTankId !== nextTankId;
      this.currentTankId = nextTankId;
      if (tankChanged) {
        this.hoveredFishUid = null;
        for (const m of this.energyMotes) {
          if (m && m.sprite) {
            if (m.sprite.parent) this.effects.fxLayer.removeChild(m.sprite);
            if (!m.sprite.destroyed) m.sprite.destroy();
          }
        }
        this.energyMotes = [];
        this.voltArcs = [];
        this.enterBeams = [];
        if (this.effects && this.effects.clearFeverRain) this.effects.clearFeverRain();
        for (const ent of this.fishEntities.values()) {
          this._removeEntityContainer(ent);
          ent.destroy();
        }
        this.fishEntities.clear();
        for (const pent of this.petEntities.values()) {
          this.petLayer.removeChild(pent.sprite);
          pent.sprite.destroy();
        }
        this.petEntities.clear();
        for (const item of this.dropSprites.values()) {
          this.dropLayer.removeChild(item.sprite);
          item.sprite.destroy();
        }
        this.dropSprites.clear();
        for (const p of this.foodPellets) {
          if (p.sprite && p.sprite.parent) this.foodLayer.removeChild(p.sprite);
          if (p.sprite && !p.sprite.destroyed) p.sprite.destroy();
        }
        this.foodPellets = [];
      }

      if (!this.draggingDecorUid) {
        this.aquascape.sync(
          this.tankSpec,
          Object.values(this.decorById),
          state.equipped_decor || [],
          tankChanged,
          Array.isArray(state.placed_decor) ? state.placed_decor : null
        );
      }
      this.activeSynergies = Array.isArray(state.active_synergies) ? state.active_synergies.slice() : [];
      this.petLevels = Object.assign({}, state.pet_levels || {});
      this.scoutSpeedMult = Math.max(1.0, Number(state.scout_speed_mult || 1.0));

      this.ownedFishRecords = Array.isArray(state.fish) ? state.fish.slice() : [];
      this.ownedFishByUid.clear();
      for (const f of this.ownedFishRecords) {
        this.ownedFishByUid.set(f.uid, f);
      }
      this._reconcileCrowd(tankChanged || this.fishEntities.size === 0);

      // Sync equipped special pets with strict cross-DPI logical height scaling
      const eqPets = new Set(state.equipped_pets || []);
      for (const pid of eqPets) {
        if (this.petEntities.has(pid)) {
          this._applyPetScale(this.petEntities.get(pid));
          continue;
        }
        const pspec = this.petById[pid];
        if (!pspec) continue;
        const tex = this.getTexture(pid, "pet", pspec);
        const sp = new PIXI.Sprite(tex);
        const isFloater = /(jelly|dolphin|swordfish|angler|seahorse|whale|ray|dragonfly|butterfly|crane|phoenix|wyrm|narwhal|orb|sneezy|puffin)/.test(pid);
        sp.anchor.set(0.5, isFloater ? 0.5 : 0.86);
        const px = this.width * (0.25 + Math.random() * 0.5);
        const py = isFloater ? this.height * (0.28 + Math.random() * 0.25) : root.LuminaAquascape.getSandY(px, this.width, this.height, this.monitors) + 8;
        sp.position.set(px, py);
        this.petLayer.addChild(sp);
        const pent = {
          id: pid,
          isFloater,
          sprite: sp,
          x: px,
          y: py,
          facing: 1,
          visualFacing: 1,
          phase: Math.random() * Math.PI * 2,
          baseScale: 1.0
        };
        this._applyPetScale(pent, tex);
        this.petEntities.set(pid, pent);
      }
      for (const [pid, pent] of this.petEntities.entries()) {
        if (!eqPets.has(pid)) {
          this.petLayer.removeChild(pent.sprite);
          pent.sprite.destroy();
          this.petEntities.delete(pid);
        }
      }

      // Sync pending collectible drops (keep collecting items suppressed until server clears them)
      const dropIds = new Set();
      for (const d of state.pending_drops || []) {
        dropIds.add(d.drop_id);
        const existing = this.dropSprites.get(d.drop_id);
        if (existing && existing.collecting) continue;
        this._ensureDropSprite(d);
      }
      for (const [did, item] of this.dropSprites.entries()) {
        if (!dropIds.has(did)) {
          if (item.sprite && item.sprite.parent) {
            this.dropLayer.removeChild(item.sprite);
          }
          if (item.sprite && !item.sprite.destroyed) {
            item.sprite.destroy();
          }
          this.dropSprites.delete(did);
        }
      }

      this._syncEvents(state.active_events || []);
    }

    spawnFood(x, y, golden) {
      const MAX_FOOD_PELLETS = 120;
      if (this.foodPellets.length >= MAX_FOOD_PELLETS) {
        const oldest = this.foodPellets.shift();
        if (oldest && oldest.sprite) {
          if (oldest.sprite.parent) this.foodLayer.removeChild(oldest.sprite);
          if (!oldest.sprite.destroyed) oldest.sprite.destroy();
        }
      }
      const fx = clamp(x, 48, this.width - 48);
      const topAtX = root.LuminaAquascape.getLocalTop ? root.LuminaAquascape.getLocalTop(fx, this.monitors) : 0;
      const floorAtX = root.LuminaAquascape.getSandY(fx, this.width, this.height, this.monitors);
      const fy = clamp(y, topAtX + 14, Math.max(topAtX + 40, floorAtX - 70));
      const hScale = this._getHScale();

      const sp = new PIXI.Sprite(golden ? this.effects.texFoodGold : this.effects.texFood);
      sp.anchor.set(0.5);
      const sz = (golden ? 28 : 22) * Math.min(1.25, this.globalScale);
      sp.width = sz;
      sp.height = sz;
      sp.position.set(fx, fy);
      this.foodLayer.addChild(sp);
      this.effects.spawnSplash(fx, fy, golden);

      this.foodPellets.push({
        sprite: sp,
        x: fx,
        y: fy,
        vx: (Math.random() - 0.5) * 75,
        vy: (220 + Math.random() * 90) * hScale,
        terminalVy: (golden ? 112 : 92) * hScale,
        wobbleAmp: 22 + Math.random() * 16,
        wobbleFreq: 2.6 + Math.random() * 1.4,
        golden: Boolean(golden),
        phase: Math.random() * Math.PI * 2,
        settled: false
      });
    }

    spawnFeedAccelPopup(fishUid, label, golden) {
      if (!label) return;
      const ent = this.fishEntities.get(fishUid);
      if (!ent) return;
      this.effects.spawnFloatingText(
        ent.x,
        ent.y - 46 * this.globalScale,
        label,
        golden ? "#FFE87A" : "#9CF8EC"
      );
    }

    captureCleanCanvasPng() {
      try {
        if (this.app && this.app.renderer && this.app.renderer.extract && typeof this.app.renderer.extract.canvas === "function") {
          const outCanvas = this.app.renderer.extract.canvas(this.app.stage);
          return outCanvas.toDataURL("image/png");
        }
      } catch (_e) {}
      try {
        return this.canvas.toDataURL("image/png");
      } catch (_e) {
        return "";
      }
    }

    setDecorMode(enabled) {
      this.decorMode = Boolean(enabled);
      if (!this.decorMode) {
        this.selectedDecorUid = null;
        this.hoveredDecorUid = null;
        this.draggingDecorUid = null;
        this._dragMoved = false;
        if (this.decorOverlayGfx) this.decorOverlayGfx.clear();
      }
    }

    selectDecor(uid) {
      this.selectedDecorUid = uid || null;
      if (this.cb.onSelectDecor) this.cb.onSelectDecor(this.selectedDecorUid);
    }

    handleDecorPointerDown(x, y) {
      if (!this.decorMode || !this.aquascape.hitTestDecor) return false;
      const hit = this.aquascape.hitTestDecor(x, y);
      if (hit) {
        this.selectedDecorUid = hit.uid;
        this.draggingDecorUid = hit.uid;
        this._dragOffsetX = hit.baseX - x;
        this._dragOffsetY = hit.baseY - y;
        this._dragMoved = false;
        if (this.cb.onSelectDecor) this.cb.onSelectDecor(hit.uid);
        return true;
      }
      this.selectedDecorUid = null;
      this.draggingDecorUid = null;
      if (this.cb.onSelectDecor) this.cb.onSelectDecor(null);
      return false;
    }

    handleDecorPointerMove(x, y) {
      if (!this.decorMode) return;
      if (this.draggingDecorUid && this.aquascape.previewMoveDecor) {
        const moved = this.aquascape.previewMoveDecor(
          this.draggingDecorUid,
          x + this._dragOffsetX,
          y + this._dragOffsetY
        );
        if (moved) this._dragMoved = true;
        return;
      }
      const hit = this.aquascape.hitTestDecor ? this.aquascape.hitTestDecor(x, y) : null;
      this.hoveredDecorUid = hit ? hit.uid : null;
    }

    handleDecorPointerUp() {
      if (!this.draggingDecorUid) return false;
      const uid = this.draggingDecorUid;
      const didMove = this._dragMoved;
      this.draggingDecorUid = null;
      this._dragMoved = false;
      if (didMove && this.aquascape.getDecorItem) {
        const item = this.aquascape.getDecorItem(uid);
        if (item && this.cb.onMoveDecor) {
          this.cb.onMoveDecor(uid, item.xNorm, item.yNorm, item.monitorIndex);
        }
      }
      return true;
    }

    handlePointerMove(x, y) {
      this.setGlobalPointer(x, y);
      if (this.decorMode) {
        this.handleDecorPointerMove(x, y);
        return;
      }
      this.targetParallaxX = clamp((x / Math.max(1, this.width)) * 2 - 1, -1, 1);
      this.targetParallaxY = clamp((y / Math.max(1, this.height)) * 2 - 1, -1, 1);
      let hoverUid = null;
      for (const ent of this.fishEntities.values()) {
        if (ent.exiting) continue;
        const rad = Math.max(40, ent.baseWidth * 0.42 * ent.scaleMul * this.globalScale);
        const hy = ent.isGardenEel ? (ent.y - 50 * (this.viewportScale || this.globalScale || 1.0)) : ent.y;
        if (Math.hypot(ent.x - x, hy - y) <= rad) {
          hoverUid = ent.uid;
          break;
        }
      }
      this.hoveredFishUid = hoverUid;
      for (const ent of this.fishEntities.values()) {
        ent.isHovered = Boolean(hoverUid && ent.uid === hoverUid);
      }
      const hoverR2 = (46 * this.globalScale) ** 2;
      for (const [did, item] of this.dropSprites.entries()) {
        if (item.collecting) continue;
        const dx = item.x - x;
        const dy = item.y - y;
        if (dx * dx + dy * dy <= hoverR2) {
          this._collectDropItem(did, item);
        }
      }
    }

    handleCanvasClick(x, y) {
      // 1) Collectible drops
      if (this.tryCollectDropAt(x, y)) return "drop";
      // 2) Random playful events
      for (const [uid, evItem] of this.eventSprites.entries()) {
        const dx = evItem.x - x;
        const dy = evItem.y - y;
        if (dx * dx + dy * dy <= (64 * this.globalScale) ** 2) {
          this.effects.spawnBurst(evItem.x, evItem.y, 12, true);
          if (this.cb.onClickEvent) this.cb.onClickEvent(uid);
          return "event";
        }
      }
      // 3) Owned fish hit-test -> open Fish Inspector Card (do NOT drop food)
      let hitEnt = null;
      let hitDist = Infinity;
      for (const ent of this.fishEntities.values()) {
        if (ent.isVisitor || ent.exiting) continue;
        const rad = Math.max(46, ent.baseWidth * 0.48 * ent.scaleMul * this.globalScale);
        const hy = ent.isGardenEel ? (ent.y - 50 * (this.viewportScale || this.globalScale || 1.0)) : ent.y;
        const d = Math.hypot(ent.x - x, hy - y);
        if (d <= rad && d < hitDist) {
          hitDist = d;
          hitEnt = ent;
        }
      }
      if (hitEnt) {
        const nowMs = Date.now();
        if (this._lastFishClickUid === hitEnt.uid && (nowMs - this._lastFishClickTs) < 400) {
          hitEnt.triggerPlayfulSpin();
          this.effects.spawnBurst(hitEnt.x, hitEnt.y, 12, true);
          this._lastFishClickUid = null;
        } else {
          hitEnt.triggerEatBounce();
          this.effects.spawnBubble(hitEnt.x, hitEnt.y - 24 * this.globalScale, true, 0.72);
          this._lastFishClickUid = hitEnt.uid;
          this._lastFishClickTs = nowMs;
        }
        this.setSelectedFish(hitEnt.uid);
        if (this.cb.onSelectFish) this.cb.onSelectFish(hitEnt.uid);
        return "fish";
      }
      // 3b) Equipped pet hit-test -> affectionate bounce + active skill
      for (const [pid, pent] of this.petEntities.entries()) {
        const rad = 52 * this.globalScale;
        if (Math.hypot(pent.x - x, pent.y - y) <= rad) {
          pent.bounceTimer = 0.4;
          this.effects.spawnBurst(pent.x, pent.y - 18, 10, true);
          if (this.cb.onClickPet) this.cb.onClickPet(pid);
          return "pet";
        }
      }
      // 4) Empty water -> deselect inspector & drop food at exact click point
      if (this.selectedFishUid) {
        this.setSelectedFish(null);
        if (this.cb.onSelectFish) this.cb.onSelectFish(null);
      }
      this.spawnFood(x, y, this.feverRemaining > 0);
      this.effects.spawnWaterRipple(x, y);
      return "feed";
    }

    handleEngineEvents(payload) {
      if (!payload) return;
      if (typeof payload.fever_remaining === "number") this.feverRemaining = payload.fever_remaining;
      if (typeof payload.deep_current_remaining === "number") {
        this.deepCurrentRemaining = payload.deep_current_remaining;
      }
      if (typeof payload.feed_bar === "number") this.feedBar = payload.feed_bar;
      if (typeof payload.algae_level === "number") this.algaeLevel = payload.algae_level;

      if (payload.delta && payload.delta.accepted) {
        if (this.typingFxEnabled) {
          this._spawnKeystrokeMote(payload.combo);
        } else {
          const bx = this.width * 0.5 + (Math.random() - 0.5) * 160;
          const by = root.LuminaAquascape.getSandY(bx, this.width, this.height, this.monitors) - 18;
          this.effects.spawnBubble(bx, by, true);
        }
      }

      for (const ev of payload.events || []) {
        if (ev.type === "drop_spawned" && ev.drop) {
          this._ensureDropSprite(ev.drop);
          const dx = clamp((ev.drop.x_norm || 0.5) * this.width, 60, this.width - 60);
          const dy = clamp((ev.drop.y_norm || 0.4) * this.height, 80, this.height * 0.78);
          this.effects.spawnBurst(dx, dy, 6, Boolean(ev.drop.is_star_pearl));
          if (Number(ev.drop.exp_reward || 0) > 0) {
            this.effects.spawnFloatingText(dx, dy - 26, `+${ev.drop.exp_reward} EXP`, ev.drop.is_star_pearl ? "#FFE892" : "#9CF8EC");
          }
        } else if (ev.type === "auto_feed") {
          const batches = Math.max(1, Number(ev.count || 1));
          const n = (ev.golden ? 5 : 2) * batches;
          for (let i = 0; i < n; i++) {
            const rx = this.width * (0.08 + Math.random() * 0.84);
            const topY = root.LuminaAquascape.getLocalTop ? root.LuminaAquascape.getLocalTop(rx, this.monitors) + 18 : 18;
            this.spawnFood(rx, topY, Boolean(ev.golden));
          }
        } else if (ev.type === "fever") {
          const cx = this.primaryRect ? (this.primaryRect.left + this.primaryRect.width * 0.5) : this.width * 0.5;
          const cy = this.primaryRect ? (this.primaryRect.top + this.primaryRect.height * 0.42) : this.height * 0.42;
          if (this.typingFxEnabled && this.effects.spawnUnderwaterFirework) {
            this.effects.spawnUnderwaterFirework(cx, cy, true);
            this.triggerSeabedShake(5, 0.35, cx);
          } else {
            this.effects.spawnShockwave(cx, cy, 0xffdf78, 1.05, 5.2);
            this.effects.spawnBurst(cx, cy * 0.72, 18, true);
          }
          if (this.typingFxEnabled && this.effects.spawnFeverCascade) {
            this.effects.spawnFeverCascade();
          }
          if (this.typingFxEnabled) {
            let pulsed = 0;
            for (const ent of this.fishEntities.values()) {
              if (pulsed >= 24) break;
              if (!ent.exiting) {
                ent.triggerMoteArrival();
                pulsed++;
              }
            }
          }
        } else if (ev.type === "enter_finisher") {
          const targetEnt = ev.target_uid ? this.fishEntities.get(ev.target_uid) : null;
          const tx = targetEnt
            ? clamp(targetEnt.x, 72, this.width - 72)
            : (this.primaryRect ? this.primaryRect.left + this.primaryRect.width * 0.5 : this.width * 0.5);
          const ty = targetEnt
            ? clamp(targetEnt.y, 72, this.height - 92)
            : (this.primaryRect ? this.primaryRect.top + this.primaryRect.height * 0.48 : this.height * 0.48);
          if (this.typingFxEnabled) {
            const topY = root.LuminaAquascape.getLocalTop ? root.LuminaAquascape.getLocalTop(tx, this.monitors) + 8 : 8;
            this.enterBeams.push({
              startX: tx + (Math.random() - 0.5) * 90,
              startY: topY,
              targetX: tx,
              targetY: ty,
              age: 0,
              life: 0.46,
              crit: Boolean(ev.crit)
            });
            if (this.effects.spawnUnderwaterFirework) {
              this.effects.spawnUnderwaterFirework(tx, ty, Boolean(ev.crit));
            } else {
              this.effects.spawnShockwave(tx, ty, ev.crit ? 0xff9884 : 0xffe88a, 0.72, 3.0);
            }
            if (targetEnt) {
              if (ev.crit) targetEnt.triggerPlayfulSpin();
              else targetEnt.triggerEatBounce();
            }
            this.triggerSeabedShake(ev.crit ? 13 : 6, ev.crit ? 0.55 : 0.36, tx);
          } else {
            this.effects.spawnShockwave(tx, ty, ev.crit ? 0xff98a6 : 0xffe88a);
          }
        } else if (ev.type === "purify") {
          for (let i = 0; i < 6; i++) {
            this.effects.spawnBubble(this.width * Math.random(), this.height * (0.4 + Math.random() * 0.45), true);
          }
        } else if (ev.type === "volt_lightning") {
          const targets = Array.isArray(ev.targets) ? ev.targets : [];
          const voltPet = this.petEntities.get("pet_jelly_volt");
          if (voltPet) voltPet.bounceTimer = 0.48;
          if (this.typingFxEnabled && targets.length > 0) {
            const label = this._formatPushSec(ev.cdr_sec || 600);
            for (const uid of targets) {
              const ent = this.fishEntities.get(uid);
              if (!ent) continue;
              const tx = clamp(ent.x, 72, this.width - 72);
              const ty = clamp(ent.y, 72, this.height - 92);
              const sx = voltPet ? voltPet.x : (this.primaryRect ? this.primaryRect.left + this.primaryRect.width * 0.5 : this.width * 0.5);
              const sy = voltPet ? voltPet.y - 12 : 48;
              this.voltArcs.push({
                sx,
                sy,
                tx,
                ty,
                targetUid: uid,
                age: 0,
                life: 0.38,
                seed: Math.random() * Math.PI * 2
              });
              this.effects.spawnShockwave(tx, ty, 0x9ef4ff, 0.56, 2.1);
              this.effects.spawnBurst(tx, ty, 6, false);
              ent.triggerMoteArrival();
              this.effects.spawnFloatingText(tx, ty - 28, label, "#A8F6FF");
            }
          } else {
            this.effects.spawnShockwave(this.width * 0.5, this.height * 0.35, 0x9ef4ff);
          }
        } else if (ev.type === "auto_collect" && ev.drop_id) {
          const item = this.dropSprites.get(ev.drop_id);
          if (item) this.effects.spawnBurst(item.x, item.y, 10, true);
        } else if (ev.type === "magnet_pull") {
          this.effects.spawnPulseRing(this.width * 0.5, this.height * 0.55, 0x8ef4ff);
        } else if (ev.type === "sneezy_burst") {
          this.effects.spawnShockwave(this.width * 0.5, this.height * 0.45, 0xd8a8ff, 0.8, 3.8);
          this.effects.spawnFloatingText(this.width * 0.5, this.height * 0.38, "噴嚏加速!", "#EAD4FF");
        } else if (ev.type === "dolphin_chest") {
          this.effects.spawnBurst(this.width * 0.5, this.height * 0.25, 20, true);
          this.effects.spawnFloatingText(this.width * 0.5, this.height * 0.28, `+${ev.shells || 0} 海貝`, "#FFE87A");
        } else if (ev.type === "oyster_giant_pearl") {
          this.effects.spawnPulseRing(this.width * 0.5, this.height * 0.72, 0xfff0b2);
          this.effects.spawnFloatingText(this.width * 0.5, this.height * 0.68, `巨珠 +${ev.shells || 0}`, "#FFF0C2");
        } else if (ev.type === "fusion_ready") {
          this.effects.spawnBurst(this.width * 0.5, this.height * 0.42, 16, true);
        } else if (ev.type === "sakura_petal_shells") {
          this.effects.spawnFloatingText(this.width * (0.2 + Math.random() * 0.6), this.height * 0.25, `+${ev.shells || 15}`, "#FFD2E6");
        } else if (ev.type === "shortcut_pulse") {
          this.effects.spawnCornerStreams(0x9ef8ec);
        } else if (ev.type === "set_synergy_fx") {
          this.effects.spawnSetSynergyCelebration(ev.sets || []);
          if (ev.bonus_shells > 0) {
            this.effects.spawnFloatingText(this.width * 0.5, this.height * 0.34, `共鳴 +${ev.bonus_shells} 海貝`, "#FFE88A");
          }
        } else if (ev.type === "mouse_mote") {
          this.effects.spawnBubble(this.width * (0.25 + Math.random() * 0.5), this.height * 0.68, true, 0.72);
        } else if (ev.type === "lobster_time_tide") {
          this.effects.spawnShockwave(this.width * 0.5, this.height * 0.48, 0x82b8ff, 1.3, 6.0);
          this.effects.spawnShockwave(this.width * 0.5, this.height * 0.48, 0xffe48a, 1.0, 4.4);
          this.effects.spawnFloatingText(this.width * 0.5, this.height * 0.36, "時間潮汐 -2h", "#FFE892");
        } else if (ev.type === "random_event_spawned" && ev.event) {
          const cur = Array.from(this.eventSprites.values()).map((e) => ({
            uid: e.uid, kind: e.kind, dir: e.dir, y_norm: e.y / this.height
          }));
          cur.push(ev.event);
          this._syncEvents(cur);
        } else if ((ev.type === "random_event_left" || ev.type === "random_event_cleared") && ev.event_uid) {
          const item = this.eventSprites.get(ev.event_uid);
          if (item) {
            this.effects.spawnBurst(item.x, item.y, 16, true);
            this.eventLayer.removeChild(item.sprite);
            item.sprite.destroy();
            this.eventSprites.delete(ev.event_uid);
          }
        }
      }
    }

    resize() {
      this.width = window.innerWidth || 1920;
      this.height = window.innerHeight || 1080;
      if (this._lastEnv) {
        this._applyEnvToMetrics(this._lastEnv);
        this.aquascape.setLayout(this.monitors);
        this.effects.setLayout(this.monitors, this.primaryRect);
      } else {
        this._updateScale();
      }
      this.app.renderer.resize(this.width, this.height);
      this.aquascape.resize(this.width, this.height);
      this.effects.resize(this.width, this.height);
    }

    _updateFishKinematics(ent, dt, nowSec, speedBoost, allowEat, updateVisuals = true) {
      if (!Number.isFinite(ent.x) || !Number.isFinite(ent.y)) {
        ent.x = this.width * 0.5;
        ent.y = this.height * 0.45;
      }
      if (!Number.isFinite(ent.vx)) ent.vx = 40;
      if (!Number.isFinite(ent.vy)) ent.vy = 0;
      const slow = ent.hungry && ent.feedingCdUntil <= nowSec ? 0.55 : 1.0;
      const mp = ent.motionProfile || "";

      // v5.2 Specialized Ecology Kinematics
      if (mp === "garden_eel") {
        const vScale = this.viewportScale || this.globalScale || 1.0;
        ent.burrowX = ent.burrowX != null ? ent.burrowX : clamp(ent.x, 72, this.width - 72);
        ent.x = ent.burrowX;
        ent.burrowSandY = root.LuminaAquascape.getSandY(ent.x, this.width, this.height, this.monitors) + 4;
        ent.y = ent.burrowSandY;
        const headY = ent.burrowSandY - 58 * vScale;
        const distCursor = Math.hypot(this.globalPointerX - ent.x, this.globalPointerY - headY);
        const shyRadius = 125 * vScale;
        if (ent.eelShyCooldown > 0) ent.eelShyCooldown = Math.max(0, ent.eelShyCooldown - dt);
        if (distCursor < shyRadius) {
          if (ent.eelEmerge > 0.72 && ent.eelShyCooldown <= 0 && this.effects) {
            this.effects.spawnBubble(ent.x - 6, ent.burrowSandY - 6, false, 0.42);
            this.effects.spawnBubble(ent.x + 8, ent.burrowSandY - 4, false, 0.36);
            ent.eelShyCooldown = 2.0;
          }
          ent.eelHideTimer = 1.5;
          ent.eelEmerge = Math.max(0.0, ent.eelEmerge - dt * 5.2);
        } else if (ent.eelHideTimer > 0) {
          ent.eelHideTimer = Math.max(0, ent.eelHideTimer - dt);
          ent.eelEmerge = Math.max(0.0, ent.eelEmerge - dt * 1.4);
        } else {
          ent.eelEmerge = Math.min(1.0, ent.eelEmerge + dt * 0.95);
        }
        // Gently look left/right while emerged (or toward nearby falling/resting pellets)
        if (ent.eelEmerge > 0.65) {
          let lookPellet = null;
          let lookDist = 160 * vScale;
          for (let i = 0; i < this.foodPellets.length; i++) {
            const p = this.foodPellets[i];
            const pd = Math.hypot(p.x - ent.x, p.y - headY);
            if (pd < lookDist) {
              lookDist = pd;
              lookPellet = p;
            }
          }
          if (lookPellet && Math.abs(lookPellet.x - ent.x) > 10) {
            ent.triggerFlip(lookPellet.x >= ent.x ? 1 : -1);
            ent.eelLookTimer = 3.2 + Math.random() * 2.5;
          } else {
            ent.eelLookTimer = (typeof ent.eelLookTimer === "number" ? ent.eelLookTimer : 5.0) - dt;
            if (ent.eelLookTimer <= 0) {
              ent.triggerFlip(ent.facing >= 0 ? -1 : 1);
              ent.eelLookTimer = 5.0 + Math.random() * 7.0;
            }
          }
        }
        // Let emerged garden eels nibble nearby falling/resting pellets
        if (allowEat && ent.feedingCdUntil <= nowSec && ent.eelEmerge > 0.35 && this.foodPellets.length > 0) {
          const mouthY = ent.burrowSandY - 46 * vScale;
          for (let i = 0; i < this.foodPellets.length; i++) {
            const p = this.foodPellets[i];
            if (Math.hypot(p.x - ent.x, p.y - mouthY) < 56 * vScale) {
              this.foodLayer.removeChild(p.sprite);
              p.sprite.destroy();
              this.foodPellets.splice(i, 1);
              ent.triggerEatBounce();
              ent.feedingCdUntil = nowSec + 22;
              if (this.cb.onFeedFish) this.cb.onFeedFish(ent.uid, p.golden);
              break;
            }
          }
        }
        ent.vx = 0;
        ent.vy = 0;
        ent.pitch = 0;
        if (updateVisuals) ent.updateVisual(this.simTime, dt, this.globalScale, speedBoost, nowSec);
        return false;
      }

      if (mp === "deep_whale") {
        // Distant misty giant whale cruising smoothly across 3x wide open ocean [-W, +2W]
        const dir = ent.facing >= 0 ? 1 : -1;
        const whaleSpd = 18 * slow * (0.85 + 0.15 * speedBoost);
        ent.vx = dir * whaleSpd;
        ent.vy = Math.sin(this.simTime * 0.45 + ent.phase) * 4.5;
        ent.x += ent.vx * dt;
        const tTop = root.LuminaAquascape.getLocalTop ? root.LuminaAquascape.getLocalTop(clamp(ent.x, 40, this.width - 40), this.monitors) : 0;
        const tBot = root.LuminaAquascape.getSandY(clamp(ent.x, 40, this.width - 40), this.width, this.height, this.monitors);
        ent.y = clamp(ent.y + ent.vy * dt, tTop + 96, Math.max(tTop + 140, tBot * 0.62));
        if (dir > 0 && ent.x > this.width * 2.0) {
          ent.facing = -1;
          ent.triggerFlip(-1, true);
        } else if (dir < 0 && ent.x < -this.width) {
          ent.facing = 1;
          ent.triggerFlip(1, true);
        }
        ent.planktonTimer -= dt;
        if (ent.planktonTimer <= 0 && ent.x > -80 && ent.x < this.width + 80 && this.effects && this.effects.spawnPlanktonMote) {
          ent.planktonTimer = this.lowPowerMode ? 1.4 : 0.62;
          const tailX = ent.x - ent.facing * 92 * this.viewportScale;
          const tailY = ent.y + (Math.random() - 0.5) * 34 * this.viewportScale;
          this.effects.spawnPlanktonMote(tailX, tailY, this._getEnvWhaleTint());
        }
        ent.pitch = Math.sin(this.simTime * 0.45 + ent.phase) * 0.04;
        if (updateVisuals) ent.updateVisual(this.simTime, dt, this.globalScale, speedBoost, nowSec);
        return false;
      }

      if (mp === "crab_walk") {
        // Grounded stop-go crab/lobster scurry with tip-toe waddle, claw wave & authentic sidestep
        const vScale = this.viewportScale || this.globalScale || 1.0;
        const isCrab = Boolean(ent.spec && ent.spec.body_template === "fauna_crab");
        let targetFood = null;
        if (allowEat && ent.feedingCdUntil <= nowSec && this.foodPellets.length > 0) {
          let bestD = 220 * vScale;
          for (let i = 0; i < this.foodPellets.length; i++) {
            const p = this.foodPellets[i];
            const pd = Math.hypot(p.x - ent.x, p.y - ent.y);
            if (pd < bestD) {
              bestD = pd;
              targetFood = p;
            }
          }
        }
        ent.gaitTimer = (typeof ent.gaitTimer === "number" ? ent.gaitTimer : 1.0) - dt;
        if (targetFood) {
          ent.gaitState = "scurry";
          ent.targetX = targetFood.x;
          ent.crabSidestep = false;
        } else if (ent.gaitTimer <= 0) {
          if (ent.gaitState === "scurry") {
            ent.gaitState = "pause";
            ent.gaitTimer = 0.9 + Math.random() * 1.5;
            ent.crabSidestep = false;
            if (Math.random() < 0.65) {
              ent.clawWaveActive = 0.78;
            }
          } else {
            ent.gaitState = "scurry";
            ent.gaitTimer = 0.55 + Math.random() * 0.80;
            ent.targetX = clamp(
              ent.x + (Math.random() < 0.5 ? -1 : 1) * (95 + Math.random() * 210) * vScale,
              58,
              this.width - 58
            );
            ent.crabSidestep = isCrab && Math.random() < 0.35;
            if (this.effects && Math.random() < 0.55) {
              this.effects.spawnBubble(ent.x - ent.facing * 10 * vScale, ent.y + 4, false, 0.34);
            }
          }
        }
        if (ent.clawWaveActive > 0) {
          ent.clawWaveActive = Math.max(0, ent.clawWaveActive - dt);
        } else {
          ent.clawWaveTimer -= dt;
          if (ent.clawWaveTimer <= 0) {
            ent.clawWaveActive = 0.72;
            ent.clawWaveTimer = 4.2 + Math.random() * 4.0;
          }
        }
        let stepLift = 0;
        if (ent.gaitState === "scurry") {
          const dx = ent.targetX - ent.x;
          if (!targetFood && Math.abs(dx) < 12) {
            ent.gaitState = "pause";
            ent.gaitTimer = 0.9 + Math.random() * 1.4;
          } else {
            const dir = dx >= 0 ? 1 : -1;
            const scurrySpd = (isCrab ? 52 : 44) * slow * (0.85 + 0.15 * speedBoost);
            ent.vx += (dir * scurrySpd - ent.vx) * Math.min(1, 9.5 * dt);
            if (!ent.crabSidestep && Math.abs(ent.vx) > 6) {
              ent.triggerFlip(dir);
            }
            ent.stepPhase = (ent.stepPhase || 0) + dt * 16.5;
            stepLift = Math.abs(Math.sin(ent.stepPhase)) * 4.5 * vScale;
            ent.stepTilt = Math.sin(ent.stepPhase) * 0.085;
          }
        } else {
          ent.vx *= Math.pow(0.02, dt);
          if (Math.abs(ent.vx) < 2) ent.vx = 0;
          ent.stepTilt = (ent.stepTilt || 0) * Math.pow(0.08, dt);
        }
        ent.hopHeight = 0;
        ent.hopProgress = 0;
        ent.x = clamp(ent.x + ent.vx * dt, 52, this.width - 52);
        const floorB = root.LuminaAquascape.getSandY(ent.x, this.width, this.height, this.monitors) - 9 * vScale;
        ent.y = floorB - stepLift;
        ent.vy = 0;
        ent.pitch = 0;
        ent.glideStroke = 0;
        if (allowEat && ent.feedingCdUntil <= nowSec && this.foodPellets.length > 0) {
          for (let i = 0; i < this.foodPellets.length; i++) {
            const p = this.foodPellets[i];
            if (Math.hypot(p.x - ent.x, p.y - ent.y) < 42 * vScale) {
              this.foodLayer.removeChild(p.sprite);
              p.sprite.destroy();
              this.foodPellets.splice(i, 1);
              ent.triggerEatBounce();
              ent.feedingCdUntil = nowSec + 22;
              if (this.cb.onFeedFish) this.cb.onFeedFish(ent.uid, p.golden);
              break;
            }
          }
        }
        if (updateVisuals) ent.updateVisual(this.simTime, dt, this.globalScale, speedBoost, nowSec);
        return false;
      }

      if (mp === "shrimp_hop") {
        // Sand-grazing nose-down walk alternating with brisk skitter and springy parabolic dart-hops
        const vScale = this.viewportScale || this.globalScale || 1.0;
        let targetFood = null;
        if (allowEat && ent.feedingCdUntil <= nowSec && this.foodPellets.length > 0) {
          let bestD = 240 * vScale;
          for (let i = 0; i < this.foodPellets.length; i++) {
            const p = this.foodPellets[i];
            const pd = Math.hypot(p.x - ent.x, p.y - ent.y);
            if (pd < bestD) {
              bestD = pd;
              targetFood = p;
            }
          }
        }
        ent.gaitTimer = (typeof ent.gaitTimer === "number" ? ent.gaitTimer : 1.5) - dt;
        if (ent.gaitState === "hop") {
          const hopDur = 0.68;
          ent.hopProgress += dt / hopDur;
          if (ent.hopProgress >= 1.0) {
            ent.hopProgress = 0.0;
            ent.hopHeight = 0.0;
            ent.gaitState = "graze";
            ent.gaitTimer = 1.4 + Math.random() * 1.4;
            ent.stepTilt = 0.08;
            if (this.effects) {
              this.effects.spawnBubble(ent.x, ent.y + 4, false, 0.36);
            }
          } else {
            const p = ent.hopProgress;
            const arcPeak = (34 + ((ent.phase * 13) % 24)) * vScale;
            ent.hopHeight = 4 * p * (1 - p) * arcPeak;
            // Nose lifts on launch, levels at apex, dips gently on touchdown
            ent.stepTilt = -0.22 * (1 - 2 * p) + 0.04;
            const dir = ent.facing >= 0 ? 1 : -1;
            const hopSpd = 82 * slow * (0.85 + 0.15 * speedBoost);
            ent.vx += (dir * hopSpd - ent.vx) * Math.min(1, 8.0 * dt);
          }
        } else {
          if (targetFood) {
            const dx = targetFood.x - ent.x;
            const dir = dx >= 0 ? 1 : -1;
            ent.triggerFlip(dir);
            if (Math.abs(dx) > 95 * vScale && Math.random() < dt * 1.4) {
              ent.gaitState = "hop";
              ent.hopProgress = 0.001;
              ent.vx = dir * 74 * slow;
            } else {
              ent.gaitState = "skitter";
              ent.targetX = targetFood.x;
            }
          } else if (ent.gaitTimer <= 0) {
            const roll = Math.random();
            if (roll < 0.34) {
              ent.gaitState = "hop";
              ent.hopProgress = 0.001;
              const hopDir = Math.random() < 0.5 ? ent.facing : -ent.facing;
              ent.triggerFlip(hopDir, true);
              ent.vx = hopDir * 76 * slow;
              if (this.effects) {
                this.effects.spawnBubble(ent.x - hopDir * 8 * vScale, ent.y + 3, false, 0.32);
              }
            } else if (roll < 0.72) {
              ent.gaitState = "graze";
              ent.gaitTimer = 1.3 + Math.random() * 1.5;
              ent.targetX = clamp(ent.x + (Math.random() < 0.5 ? -1 : 1) * (50 + Math.random() * 90) * vScale, 56, this.width - 56);
            } else {
              ent.gaitState = "skitter";
              ent.gaitTimer = 0.65 + Math.random() * 0.55;
              ent.targetX = clamp(ent.x + (Math.random() < 0.5 ? -1 : 1) * (80 + Math.random() * 140) * vScale, 56, this.width - 56);
            }
          }
          const dx = ent.targetX - ent.x;
          const dir = dx >= 0 ? 1 : -1;
          if (Math.abs(dx) > 10) ent.triggerFlip(dir);
          if (ent.gaitState === "skitter") {
            const spd = 42 * slow * (0.85 + 0.15 * speedBoost);
            ent.vx += (dir * spd - ent.vx) * Math.min(1, 7.5 * dt);
            ent.stepPhase = (ent.stepPhase || 0) + dt * 19;
            ent.stepTilt = 0.03 + Math.sin(ent.stepPhase) * 0.03;
            ent.hopHeight = Math.abs(Math.sin(ent.stepPhase)) * 2.2 * vScale;
          } else {
            const spd = 14 * slow;
            ent.vx += (dir * spd - ent.vx) * Math.min(1, 5.0 * dt);
            // Cute nose-down pecking while grazing on the sand bed
            ent.stepPhase = (ent.stepPhase || 0) + dt * 7.5;
            ent.stepTilt = 0.11 + Math.sin(ent.stepPhase) * 0.035;
            ent.hopHeight = 0;
          }
        }
        ent.x = clamp(ent.x + ent.vx * dt, 52, this.width - 52);
        const floorB = root.LuminaAquascape.getSandY(ent.x, this.width, this.height, this.monitors) - 10 * vScale;
        ent.y = floorB;
        ent.vy = 0;
        ent.pitch = 0;
        ent.glideStroke = 0;
        if (allowEat && ent.feedingCdUntil <= nowSec && this.foodPellets.length > 0) {
          for (let i = 0; i < this.foodPellets.length; i++) {
            const p = this.foodPellets[i];
            if (Math.hypot(p.x - ent.x, p.y - (ent.y - (ent.hopHeight || 0))) < 42 * vScale) {
              this.foodLayer.removeChild(p.sprite);
              p.sprite.destroy();
              this.foodPellets.splice(i, 1);
              ent.triggerEatBounce();
              ent.feedingCdUntil = nowSec + 22;
              if (this.cb.onFeedFish) this.cb.onFeedFish(ent.uid, p.golden);
              break;
            }
          }
        }
        if (updateVisuals) ent.updateVisual(this.simTime, dt, this.globalScale, speedBoost, nowSec);
        return false;
      }

      if (mp === "slow_glide") {
        // Dedicated stroke-and-glide propulsion for turtles & rays; rhythmic umbrella-pulse bob for dumbo octo / sea angel
        const vScale = this.viewportScale || this.globalScale || 1.0;
        const isFloatBob = Boolean(ent.spec && ent.spec.float_bob);
        const isTurtle = Boolean(ent.spec && ent.spec.body_template === "fauna_turtle");
        const cycleDur = isFloatBob ? 2.4 : (isTurtle ? 3.2 : 3.6);
        ent.glidePhase = ((ent.glidePhase || 0) + (dt / cycleDur) * Math.PI * 2) % (Math.PI * 2000);
        const u = ((ent.glidePhase % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2) / (Math.PI * 2);
        // First ~28% of cycle is power stroke (surge), remaining ~72% is effortless coasting glide
        const strokePulse = u < 0.28 ? Math.sin((u / 0.28) * Math.PI) : 0.0;
        ent.glideStroke = strokePulse;
        const glideBoost = isFloatBob
          ? (0.55 + strokePulse * 1.15)
          : (0.48 + (u < 0.28 ? strokePulse * 1.32 : Math.pow(1 - (u - 0.28) / 0.72, 1.55) * 0.48));

        if (ent.exiting) {
          const exitX = ent.exitDir > 0 ? this.width + 150 : -150;
          const dx = exitX - ent.x;
          const spd = 76 * speedBoost * glideBoost;
          ent.vx += (Math.sign(dx || ent.exitDir) * spd - ent.vx) * Math.min(1, 2.2 * dt);
          ent.vy *= 0.94;
          ent.x += ent.vx * dt;
          ent.y += ent.vy * dt;
          if (Math.abs(ent.vx) > 8) ent.triggerFlip(ent.vx >= 0 ? 1 : -1, true);
          ent.pitch *= 0.92;
          if (updateVisuals) ent.updateVisual(this.simTime, dt, this.globalScale, speedBoost, nowSec);
          return ent.x < -130 || ent.x > this.width + 130;
        }
        if (ent.entering && Math.abs(ent.targetX - ent.x) < 120) {
          ent.entering = false;
        }

        let targetFood = null;
        let targetFoodIdx = -1;
        if (allowEat && ent.feedingCdUntil <= nowSec && !ent.entering && this.foodPellets.length > 0) {
          let bestD = 320 * vScale;
          for (let i = 0; i < this.foodPellets.length; i++) {
            const p = this.foodPellets[i];
            const pd = Math.hypot(p.x - ent.x, p.y - ent.y);
            if (pd < bestD) {
              bestD = pd;
              targetFood = p;
              targetFoodIdx = i;
            }
          }
        }

        let desiredVx = 0;
        let desiredVy = 0;
        if (targetFood) {
          const dx = targetFood.x - ent.x;
          const dy = targetFood.y - ent.y;
          const dist = Math.max(1, Math.hypot(dx, dy));
          const chaseSpd = (isFloatBob ? 58 : 74) * slow * speedBoost * (0.72 + strokePulse * 0.55);
          desiredVx = (dx / dist) * chaseSpd;
          desiredVy = (dy / dist) * chaseSpd;
          if (dist < 42 * vScale) {
            this.foodLayer.removeChild(targetFood.sprite);
            targetFood.sprite.destroy();
            this.foodPellets.splice(targetFoodIdx, 1);
            ent.triggerEatBounce();
            this.effects.spawnBubble(ent.x + ent.facing * 24 * vScale, ent.y - 6, Boolean(targetFood.golden), 0.52);
            ent.feedingCdUntil = nowSec + 22;
            if (this.cb.onFeedFish) this.cb.onFeedFish(ent.uid, targetFood.golden);
          }
        } else {
          ent.wanderTimer -= dt;
          if (ent.wanderTimer <= 0 || Math.hypot(ent.targetX - ent.x, ent.targetY - ent.y) < 68) {
            const dirPick = Math.random() < 0.72 ? ent.facing : -ent.facing;
            let tx = ent.x + dirPick * this.width * (0.26 + Math.random() * 0.30);
            if (tx < this.width * 0.08 || tx > this.width * 0.92) {
              tx = this.width * (0.14 + Math.random() * 0.72);
            }
            ent.targetX = tx;
            const clampTX = clamp(ent.targetX, 40, this.width - 40);
            const floorAtT = root.LuminaAquascape.getSandY(clampTX, this.width, this.height, this.monitors);
            const topAtT = root.LuminaAquascape.getLocalTop ? root.LuminaAquascape.getLocalTop(clampTX, this.monitors) : 0;
            const usableH = Math.max(120, floorAtT - topAtT - 190);
            const dMin = (ent.swimProfile && ent.swimProfile.depthMin != null) ? ent.swimProfile.depthMin : 0.24;
            const dMax = (ent.swimProfile && ent.swimProfile.depthMax != null) ? ent.swimProfile.depthMax : 0.70;
            ent.targetY = topAtT + 92 + (dMin + Math.random() * Math.max(0.08, dMax - dMin)) * usableH;
            ent.wanderTimer = isFloatBob ? (5.5 + Math.random() * 4.5) : (7.0 + Math.random() * 6.0);
          }
          const dx = ent.targetX - ent.x;
          const dy = ent.targetY - ent.y;
          const dist = Math.max(1, Math.hypot(dx, dy));
          const baseGlide = (isFloatBob ? 22 : (isTurtle ? 32 : 38)) * slow * speedBoost;
          if (isFloatBob) {
            // Rhythmic umbrella-pulse lift + dreamy parachute sink between beats
            desiredVx = (dx / dist) * baseGlide * (0.65 + strokePulse * 0.65);
            const pulseLift = strokePulse > 0.05 ? (-46 * strokePulse) : 14;
            desiredVy = (dy / dist) * (baseGlide * 0.6) + pulseLift;
          } else {
            desiredVx = (dx / dist) * baseGlide * glideBoost;
            const arcLift = strokePulse > 0.05 ? (-10 * strokePulse) : 4.5;
            desiredVy = (dy / dist) * baseGlide * (0.72 + glideBoost * 0.28) + arcLift;
          }
        }
        const steer = isFloatBob ? 1.8 : 1.05;
        ent.vx += (desiredVx - ent.vx) * Math.min(1, steer * dt);
        ent.vy += (desiredVy - ent.vy) * Math.min(1, steer * dt);
        ent.x = clamp(ent.x + ent.vx * dt, 58, this.width - 58);
        const clampedX = clamp(ent.x, 40, this.width - 40);
        const topLim = (root.LuminaAquascape.getLocalTop ? root.LuminaAquascape.getLocalTop(clampedX, this.monitors) : 0) + 74;
        const botLim = root.LuminaAquascape.getSandY(clampedX, this.width, this.height, this.monitors) - 62 * vScale;
        ent.y = clamp(ent.y + ent.vy * dt, topLim, Math.max(topLim + 80, botLim));
        if (Math.abs(ent.vx) > 8) ent.triggerFlip(ent.vx >= 0 ? 1 : -1);
        const tPitch = isFloatBob
          ? clamp(-strokePulse * 0.08 + 0.03, -0.14, 0.14)
          : clamp(Math.atan2(ent.vy, Math.max(40, Math.abs(ent.vx))) * 0.48 - strokePulse * 0.05, -0.26, 0.26);
        ent.pitch += (tPitch - ent.pitch) * Math.min(1, 3.2 * dt);
        ent.stepTilt = 0;
        if (updateVisuals) {
          const skipSpine = Boolean(this._throttleFishMesh) && (((this._frameCounter + (ent._meshPhaseOffset || 0)) & 1) === 1);
          ent.updateVisual(this.simTime, dt, this.globalScale, speedBoost, nowSec, skipSpine);
        }
        return false;
      }

      if (mp === "beluga_cruise" && ent.spec && ent.spec.bubble_ring && this.effects && this.effects.spawnBubbleRing) {
        ent.bubbleRingTimer -= dt;
        if (ent.bubbleRingTimer <= 0 && ent.x > 80 && ent.x < this.width - 80) {
          ent.bubbleRingTimer = 25.0 + Math.random() * 15.0;
          this.effects.spawnBubbleRing(ent.x + ent.facing * 42 * this.viewportScale, ent.y - 12 * this.viewportScale);
        }
      }
      if (ent.exiting) {
        const exitX = ent.exitDir > 0 ? this.width + 150 : -150;
        const dx = exitX - ent.x;
        const spd = 118 * speedBoost;
        ent.vx += (Math.sign(dx || ent.exitDir) * spd - ent.vx) * Math.min(1, 3.0 * dt);
        ent.vy *= 0.94;
        ent.x += ent.vx * dt;
        ent.y += ent.vy * dt;
        if (Math.abs(ent.vx) > 12) ent.triggerFlip(ent.vx >= 0 ? 1 : -1, true);
        ent.pitch *= 0.9;
        if (updateVisuals) ent.updateVisual(this.simTime, dt, this.globalScale, speedBoost, nowSec);
        return ent.x < -130 || ent.x > this.width + 130;
      }

      if (ent.entering) {
        const dx = ent.targetX - ent.x;
        if (Math.abs(dx) < 90 || (ent.x > 60 && ent.x < this.width - 60)) {
          ent.entering = false;
        }
      }

      let nearestIdx = -1;
      let nearestDist = Infinity;
      const isFull = ent.feedingCdUntil > nowSec;
      if (allowEat && !isFull && !ent.entering && this.foodPellets.length > 0) {
        for (let i = 0; i < this.foodPellets.length; i++) {
          const p = this.foodPellets[i];
          const d = Math.hypot(p.x - ent.x, p.y - ent.y);
          if (d < nearestDist) {
            nearestDist = d;
            nearestIdx = i;
          }
        }
      }

      const prof = ent.swimProfile || {
        chase: 245, depthMin: 0.15, depthMax: 0.80, steerMul: 1.0, bobAmp: 7,
        pauseChance: 0.15, pauseMin: 0.8, pauseMax: 1.8, burstChance: 0.12, burstMul: 1.3
      };
      const stageSpeedMul = ent.stage === 0 ? 1.12 : (ent.stage >= 2 ? 0.90 : 1.0);
      if (ent.burstTimer > 0) ent.burstTimer = Math.max(0, ent.burstTimer - dt);
      if (ent.burstCooldown > 0) ent.burstCooldown = Math.max(0, ent.burstCooldown - dt);

      let desiredVx = 0;
      let desiredVy = 0;
      if (nearestIdx >= 0) {
        ent.pauseTimer = 0;
        const food = this.foodPellets[nearestIdx];
        const dx = food.x - ent.x;
        const dy = food.y - ent.y;
        const dist = Math.max(1, Math.hypot(dx, dy));
        const chase = (prof.chase || 245) * stageSpeedMul * slow * speedBoost;
        desiredVx = (dx / dist) * chase;
        desiredVy = (dy / dist) * chase;
        if (dist < 34 * this.globalScale) {
          this.foodLayer.removeChild(food.sprite);
          food.sprite.destroy();
          this.foodPellets.splice(nearestIdx, 1);
          ent.triggerEatBounce();
          this.effects.spawnBubble(ent.x + ent.facing * 24, ent.y - 6, Boolean(food.golden), 0.52);
          this.effects.spawnBubble(ent.x + ent.facing * 18, ent.y - 12, false, 0.38);
          // Optimistically set short CD until backend confirms 20-30s exact value
          ent.feedingCdUntil = nowSec + 22;
          if (this.cb.onFeedFish) this.cb.onFeedFish(ent.uid, food.golden);
        }
      } else if (ent.pauseTimer > 0) {
        ent.pauseTimer = Math.max(0, ent.pauseTimer - dt);
        desiredVx = ent.vx * 0.25;
        desiredVy = Math.sin(this.simTime * 1.1 + ent.phase) * (prof.bobAmp || 6) * 0.7;
      } else {
        ent.wanderTimer -= dt;
        const rec = this.ownedFishByUid.get(ent.uid);
        const soonDrop = rec && Number(rec.stage || 0) >= 1 && Number(rec.cooldown_remain || 9999) <= 120;
        const offScreen = ent.x < 30 || ent.x > this.width - 30;
        if (soonDrop && offScreen) {
          ent.targetX = this.width * (0.22 + Math.random() * 0.56);
          ent.wanderTimer = 3.5;
        } else if (ent.wanderTimer <= 0 || Math.hypot(ent.targetX - ent.x, ent.targetY - ent.y) < 42) {
          if (!soonDrop && !offScreen && Math.random() < (prof.pauseChance || 0.15)) {
            const pMin = prof.pauseMin || 0.8;
            const pMax = prof.pauseMax || 1.8;
            ent.pauseTimer = pMin + Math.random() * (pMax - pMin);
          }
          const allowOuter = this.openOceanRoaming && !soonDrop && ent.uid !== this.selectedFishUid && Math.random() < 0.24;
          if (allowOuter) {
            ent.targetX = Math.random() < 0.5 ? -this.width * (0.10 + Math.random() * 0.14) : this.width * (1.10 + Math.random() * 0.14);
          } else {
            let candX = this.width * (0.06 + Math.random() * 0.88);
            for (let tries = 0; tries < 2 && Math.abs(candX - ent.x) < this.width * 0.16; tries++) {
              candX = this.width * (0.06 + Math.random() * 0.88);
            }
            ent.targetX = candX;
          }
          const clampTX = clamp(ent.targetX, 40, this.width - 40);
          const floorAtT = root.LuminaAquascape.getSandY(clampTX, this.width, this.height, this.monitors);
          const topAtT = root.LuminaAquascape.getLocalTop ? root.LuminaAquascape.getLocalTop(clampTX, this.monitors) : 0;
          const topBand = topAtT + 90;
          const usableHeight = Math.max(120, floorAtT - topAtT - 190);
          const dMin = prof.depthMin != null ? prof.depthMin : 0.15;
          const dMax = prof.depthMax != null ? prof.depthMax : 0.80;
          ent.targetY = topBand + (dMin + Math.random() * Math.max(0.05, dMax - dMin)) * usableHeight;
          ent.wanderTimer = allowOuter ? (6.5 + Math.random() * 5.0) : (4.2 + Math.random() * 5.8);
          if ((ent.burstCooldown || 0) <= 0 && Math.random() < (prof.burstChance || 0.12)) {
            ent.burstTimer = 0.9 + Math.random() * 0.7;
            ent.burstCooldown = 6 + Math.random() * 8;
          }
        }
        const dx = ent.targetX - ent.x;
        const dy = ent.targetY - ent.y;
        const dist = Math.max(1, Math.hypot(dx, dy));
        const glide = 0.84 + 0.16 * Math.sin(this.simTime * 0.85 + ent.phase);
        const burstMul = ent.burstTimer > 0 ? (prof.burstMul || 1.3) : 1.0;
        const roam = (ent.cruiseSpeed || 56) * stageSpeedMul * slow * speedBoost * glide * burstMul;
        desiredVx = (dx / dist) * roam;
        desiredVy = (dy / dist) * roam + Math.sin(this.simTime * 1.15 + ent.phase) * (prof.bobAmp || 7);
      }

      // Soft fish-to-fish separation + gentle same-species schooling cohesion
      let sepX = 0;
      let sepY = 0;
      let schoolVx = 0;
      let schoolVy = 0;
      let schoolCx = 0;
      let schoolCy = 0;
      let schoolN = 0;
      if (this.fishEntities.size > 1 && this.fishEntities.size <= 40) {
        const minSep = 54 * this.globalScale;
        const minSepSq = minSep * minSep;
        const cohMinSq = (85 * this.globalScale) ** 2;
        const cohMaxSq = (230 * this.globalScale) ** 2;
        const mySp = ent.spec && ent.spec.id;
        for (const other of this.fishEntities.values()) {
          if (other === ent) continue;
          const sdx = ent.x - other.x;
          const sdy = ent.y - other.y;
          const dSq = sdx * sdx + sdy * sdy;
          if (dSq > 1 && dSq < minSepSq) {
            const d = Math.sqrt(dSq);
            const push = (1 - d / minSep) * 16;
            sepX += (sdx / d) * push;
            sepY += (sdy / d) * push;
          } else if (nearestIdx < 0 && mySp && other.spec && other.spec.id === mySp && dSq >= cohMinSq && dSq <= cohMaxSq) {
            schoolVx += other.vx;
            schoolVy += other.vy;
            schoolCx += other.x;
            schoolCy += other.y;
            schoolN++;
          }
        }
      }
      desiredVx += sepX;
      desiredVy += sepY;
      if (schoolN > 0) {
        const avgVx = schoolVx / schoolN;
        const avgVy = schoolVy / schoolN;
        const avgCx = schoolCx / schoolN;
        const avgCy = schoolCy / schoolN;
        desiredVx += (avgVx - desiredVx) * 0.12 + (avgCx - ent.x) * 0.06;
        desiredVy += (avgVy - desiredVy) * 0.12 + (avgCy - ent.y) * 0.05;
      }

      const baseSteer = nearestIdx >= 0 ? 4.4 : 1.55;
      const steer = baseSteer * (prof.steerMul || 1.0);
      ent.vx += (desiredVx - ent.vx) * Math.min(1, steer * dt);
      ent.vy += (desiredVy - ent.vy) * Math.min(1, steer * dt);
      if (ent.entering || this.openOceanRoaming || ent.x < 48 || ent.x > this.width - 48) {
        ent.x = clamp(ent.x + ent.vx * dt, -this.width * 0.28, this.width * 1.28);
      } else {
        ent.x = clamp(ent.x + ent.vx * dt, 48, this.width - 48);
      }
      const clampedX = clamp(ent.x, 40, this.width - 40);
      const topLim = (root.LuminaAquascape.getLocalTop ? root.LuminaAquascape.getLocalTop(clampedX, this.monitors) : 0) + 64;
      const sandMargin = nearestIdx >= 0 ? 18 : 52;
      const botLim = root.LuminaAquascape.getSandY(clampedX, this.width, this.height, this.monitors) - sandMargin * this.globalScale;
      ent.y = clamp(ent.y + ent.vy * dt, topLim, Math.max(topLim + 60, botLim));
      if (!Number.isFinite(ent.x) || !Number.isFinite(ent.y)) {
        ent.x = this.width * 0.5;
        ent.y = this.height * 0.45;
        ent.vx = 40;
        ent.vy = 0;
      }

      if (Math.abs(ent.vx) > 18) ent.triggerFlip(ent.vx >= 0 ? 1 : -1);
      const tPitch = clamp(Math.atan2(ent.vy, Math.max(52, Math.abs(ent.vx))) * 0.42, -0.30, 0.30);
      ent.pitch += (tPitch - ent.pitch) * Math.min(1, 4.5 * dt);
      if (updateVisuals) {
        const skipSpine = Boolean(this._throttleFishMesh) && (((this._frameCounter + (ent._meshPhaseOffset || 0)) & 1) === 1);
        ent.updateVisual(this.simTime, dt, this.globalScale, speedBoost, nowSec, skipSpine);
      }
      return false;
    }

    _tick() {
      try {
      const deltaMS = (this.app.ticker && this.app.ticker.deltaMS) || 16.67;
      const totalDt = Math.min(0.25, Math.max(0.001, deltaMS / 1000));
      const substeps = Math.max(1, Math.ceil(totalDt / 0.05));
      const stepDt = totalDt / substeps;
      const dt = Math.min(0.05, totalDt);
      const nowSec = Date.now() / 1000;
      let speedBoost = 1.0;

      this._frameCounter = (this._frameCounter + 1) & 1;
      this._throttleFishMesh = this.lowPowerMode;

      for (let s = 0; s < substeps; s++) {
        const updateVisuals = s === substeps - 1;
        this.simTime += stepDt;
        if (this.feverRemaining > 0) this.feverRemaining = Math.max(0, this.feverRemaining - stepDt);
        if (this.deepCurrentRemaining > 0) {
          this.deepCurrentRemaining = Math.max(0, this.deepCurrentRemaining - stepDt);
        }
        const feverBoost = (this.feverRemaining > 0 && this.typingFxEnabled) ? 1.18 : 1.0;
        speedBoost = (this.deepCurrentRemaining > 0 ? 1.25 : 1.0) * feverBoost;

        // Hydrodynamic food pellet physics: plunge -> drag -> terminal sink -> persistent rest on sand bed
        for (let i = this.foodPellets.length - 1; i >= 0; i--) {
          const f = this.foodPellets[i];
          const floorY = root.LuminaAquascape.getSandY(f.x, this.width, this.height, this.monitors) - 8;
          if (!f.settled) {
            f.vy += (f.terminalVy - f.vy) * Math.min(1, 4.2 * stepDt);
            f.vx *= Math.pow(0.16, stepDt);
            f.x += (f.vx + Math.sin(this.simTime * f.wobbleFreq + f.phase) * f.wobbleAmp) * stepDt;
            f.x = clamp(f.x, 32, this.width - 32);
            f.y += f.vy * stepDt;
            f.sprite.rotation = Math.sin(this.simTime * 3.4 + f.phase) * 0.24;
            if (f.y >= floorY) {
              f.y = floorY;
              f.settled = true;
              f.sprite.alpha = 1.0;
              f.sprite.rotation = 0;
              this.effects.spawnBubble(f.x, f.y - 4, f.golden, 0.55);
            }
            f.sprite.position.set(f.x, f.y);
          } else {
            f.sprite.position.set(f.x, floorY);
          }
        }

        // Owned fish crowd rotation when owned.length > displayFishLimit
        if (this.ownedFishRecords.length > this.displayFishLimit) {
          this.crowdRotateTimer -= stepDt;
          if (this.crowdRotateTimer <= 0) {
            this.crowdRotateTimer = 8.5 + Math.random() * 5.5;
            const candidates = Array.from(this.fishEntities.values()).filter(
              (e) => !e.exiting && !e.entering && e.uid !== this.selectedFishUid
            );
            if (candidates.length > 0) {
              const pick = candidates[Math.floor(Math.random() * candidates.length)];
              pick.exiting = true;
              pick.exitDir = pick.x < this.width * 0.5 ? -1 : 1;
            }
          }
        }

        // Update owned fish (food priority) with per-entity isolation so one species never freezes the tank
        let ownedExited = false;
        for (const [uid, ent] of Array.from(this.fishEntities.entries())) {
          let doneExit = false;
          try {
            doneExit = this._updateFishKinematics(ent, stepDt, nowSec, speedBoost, true, updateVisuals);
          } catch (_fishErr) {
            doneExit = false;
          }
          if (doneExit) {
            this._removeEntityContainer(ent);
            ent.destroy();
            this.fishEntities.delete(uid);
            ownedExited = true;
          }
        }
        if (ownedExited) this._reconcileCrowd(false);
      }

      // Periodic gentle depth sort by Y position for natural overlap
      try {
        this._zSortCounter = (this._zSortCounter + 1) % 10;
        if (this._zSortCounter === 0) {
          if (this.fishLayer.children.length > 1) {
            this.fishLayer.children.sort((a, b) => a.y - b.y);
          }
          if (this.benthicLayer && this.benthicLayer.children.length > 1) {
            this.benthicLayer.children.sort((a, b) => a.y - b.y);
          }
        }
      } catch (_sortErr) {}

      // Update drops floating gently toward local visible sand bed
      try {
        for (const item of this.dropSprites.values()) {
          if (item.collecting) continue;
          const floorY = root.LuminaAquascape.getSandY(item.x, this.width, this.height, this.monitors) - 16 * this.globalScale;
          if (!item.resting) {
            item.y += 42 * dt;
            item.x = item.baseX + Math.sin(this.simTime * 2.4 + item.phase) * 14;
            if (item.y >= floorY) {
              item.y = floorY;
              item.resting = true;
            }
          }
          item.sprite.position.set(item.x, item.y);
        }
      } catch (_dropErr) {}

      // Update active random events
      try {
        for (const evItem of this.eventSprites.values()) {
          evItem.x += evItem.dir * 52 * dt;
          if (evItem.x > this.width - 90) evItem.dir = -1;
          if (evItem.x < 90) evItem.dir = 1;
          if (evItem.kind === "mischievous_octopus" || evItem.kind === "pirate_crab") {
            const sc = evItem.baseScale || 1;
            evItem.sprite.scale.set(sc * (evItem.dir >= 0 ? 1 : -1), sc);
          }
          const bob = Math.sin(this.simTime * 3.0 + evItem.phase) * 12;
          evItem.sprite.position.set(evItem.x, evItem.y + bob);
          evItem.sprite.rotation = Math.sin(this.simTime * 2.1 + evItem.phase) * 0.08;
        }
      } catch (_evErr) {}

      // Seabed-only damped tremor (far ocean, caustics, rays, fish & floating pets stay serene)
      let shakeX = 0;
      let shakeY = 0;
      if (this._seabedShakeTimer > 0) {
        this._seabedShakeTimer = Math.max(0, this._seabedShakeTimer - dt);
        const decay = Math.pow(this._seabedShakeTimer / Math.max(0.01, this._seabedShakeDur), 1.6);
        const mag = this._seabedShakeAmp * decay;
        shakeX = Math.sin(this.simTime * 58) * mag;
        shakeY = Math.cos(this.simTime * 71) * mag * 0.65;
        if (this._seabedShakeTimer <= 0) this._seabedShakeAmp = 0;
      }

      // Update special pets with smart goal-seeking AI across ALL monitors
      try {
        for (const pent of this.petEntities.values()) {
        if (pent.isFloater) {
          if ((pent.id === "pet_swordfish_blade" || pent.id === "pet_penguin_punch") && this.eventSprites.size > 0) {
            const targetEv = this.eventSprites.values().next().value;
            const dx = targetEv.x - pent.x;
            const dy = targetEv.y - pent.y;
            const dist = Math.max(1, Math.hypot(dx, dy));
            pent.x += (dx / dist) * 165 * dt;
            pent.y += (dy / dist) * 120 * dt;
            pent.facing = dx >= 0 ? 1 : -1;
            pent.visualFacing = pent.facing;
            pent.sprite.scale.set(pent.facing * pent.baseScale, pent.baseScale);
          } else {
            const dvx = Math.sin(this.simTime * 0.65 + pent.phase) * 32;
            pent.x += dvx * dt;
            pent.y += Math.sin(this.simTime * 1.4 + pent.phase) * 18 * dt;
            const isSymmetricFloater = /^(pet_jelly_|pet_orb_spirit)/.test(pent.id);
            if (!isSymmetricFloater && Math.abs(dvx) > 2.5) {
              pent.facing = dvx >= 0 ? 1 : -1;
            }
            const curVf = typeof pent.visualFacing === "number" ? pent.visualFacing : (pent.facing || 1);
            pent.visualFacing = curVf + ((pent.facing || 1) - curVf) * Math.min(1, 10 * dt);
            const safeVf = (pent.visualFacing >= 0 ? 1 : -1) * Math.max(0.18, Math.abs(pent.visualFacing));
            const b = 1 + Math.sin(this.simTime * 3.0 + pent.phase) * 0.06;
            pent.sprite.scale.set((isSymmetricFloater ? 1 : safeVf) * pent.baseScale * b, pent.baseScale / b);
          }
          pent.sprite.position.set(clamp(pent.x, 90, this.width - 90), clamp(pent.y, 120, this.height * 0.58));
          pent.sprite.rotation = 0;
        } else {
          const turbo = pent.id === "pet_snail_stinky" && this.deepCurrentRemaining > 0 ? 2.5 : 1.0;
          const petLv = Number((this.petLevels && this.petLevels[pent.id]) || 1);
          const lvMult = 1 + 0.05 * Math.max(0, petLv - 1);
          const scoutMult = (pent.id === "pet_snail_stinky" || pent.id === "pet_shrimp_bubbles" || pent.id === "pet_jelly_niko")
            ? Math.max(1.0, Number(this.scoutSpeedMult || 1.0))
            : 1.0;
          const spd = (pent.id === "pet_snail_stinky" ? 44 : 28) * turbo * lvMult * scoutMult;
          if ((pent.id === "pet_snail_stinky" || pent.id === "pet_crab_porter") && this.dropSprites.size > 0) {
            let bestDrop = null;
            let bestDist = Infinity;
            for (const d of this.dropSprites.values()) {
              const dd = Math.abs(d.x - pent.x);
              if (dd < bestDist) {
                bestDist = dd;
                bestDrop = d;
              }
            }
            if (bestDrop && bestDist > 10) {
              pent.facing = bestDrop.x >= pent.x ? 1 : -1;
              pent.x += pent.facing * spd * 1.35 * dt;
            }
          } else {
            pent.x += pent.facing * spd * dt;
            if (pent.x > this.width - 80) pent.facing = -1;
            if (pent.x < 80) pent.facing = 1;
          }
          const sy = root.LuminaAquascape.getSandY(pent.x, this.width, this.height, this.monitors) + 8;
          pent.sprite.position.set(pent.x + shakeX, sy + shakeY * 0.65);
          pent.sprite.rotation = shakeX * 0.012;
          const bop = pent.bounceTimer > 0 ? 1 + Math.sin(pent.bounceTimer * 18) * 0.16 : 1.0;
          pent.sprite.scale.set(pent.facing * pent.baseScale * bop, pent.baseScale * bop);
        }
        if (pent.bounceTimer > 0) pent.bounceTimer = Math.max(0, pent.bounceTimer - dt);
      }
      } catch (_petErr) {}

      // Draw gentle watercolor synergy energy arcs, pet auras, Enter beams, volt arcs & keystroke motes
      try {
      this.synergyGfx.clear();
      const synPairs = [
        ["超導電網", "pet_jelly_volt", "pet_jelly_prism", 0x9ef8ff],
        ["深海長眠", "pet_clam_niko", "pet_turtle_chrono", 0xffe49e],
        ["真理工坊", "pet_seahorse_alche", "pet_anemone_catalyst", 0xd8b4ff]
      ];
      for (const [label, aId, bId, col] of synPairs) {
        if (!this.activeSynergies.includes(label)) continue;
        const pa = this.petEntities.get(aId);
        const pb = this.petEntities.get(bId);
        if (!pa || !pb) continue;
        const mx = (pa.x + pb.x) * 0.5;
        const my = (pa.y + pb.y) * 0.5 - 32 + Math.sin(this.simTime * 3.0) * 14;
        this.synergyGfx.lineStyle(3, col, 0.38 + Math.sin(this.simTime * 4.0) * 0.14);
        this.synergyGfx.moveTo(pa.x, pa.y - 18);
        this.synergyGfx.quadraticCurveTo(mx, my, pb.x, pb.y - 18);
      }

      // Pet evolution aura rings (Lv.5 / Lv.10 / Lv.15 / Lv.20) on same Graphics batch
      for (const pent of this.petEntities.values()) {
        const lv = Number((this.petLevels && this.petLevels[pent.id]) || 1);
        if (lv < 5) continue;
        const cy = pent.isFloater ? pent.sprite.y : pent.sprite.y - 38 * this.globalScale;
        const cx = pent.sprite.x;
        const pulse = 1 + Math.sin(this.simTime * 2.6 + pent.phase) * 0.06;
        const baseR = (pent.isFloater ? 54 : 48) * this.globalScale * pulse;
        if (lv >= 20) {
          this.synergyGfx.lineStyle(2.4, 0xffe49a, 0.58);
          this.synergyGfx.drawCircle(cx, cy, baseR + 6);
          this.synergyGfx.lineStyle(1.8, 0xdcb8ff, 0.52);
          this.synergyGfx.drawCircle(cx, cy, baseR);
          for (let i = 0; i < 3; i++) {
            const ang = this.simTime * 1.45 + (i * Math.PI * 2) / 3 + pent.phase;
            this.synergyGfx.lineStyle(0);
            this.synergyGfx.beginFill(i % 2 === 0 ? 0xfff0b2 : 0xead4ff, 0.85);
            this.synergyGfx.drawCircle(cx + Math.cos(ang) * (baseR + 6), cy + Math.sin(ang) * (baseR + 6), 3.1);
            this.synergyGfx.endFill();
          }
        } else if (lv >= 15) {
          this.synergyGfx.lineStyle(2.0, 0xd8b4ff, 0.48);
          this.synergyGfx.drawCircle(cx, cy, baseR + 3);
          for (let i = 0; i < 2; i++) {
            const ang = this.simTime * 1.2 + i * Math.PI + pent.phase;
            this.synergyGfx.lineStyle(0);
            this.synergyGfx.beginFill(0xead4ff, 0.78);
            this.synergyGfx.drawCircle(cx + Math.cos(ang) * (baseR + 3), cy + Math.sin(ang) * (baseR + 3), 2.6);
            this.synergyGfx.endFill();
          }
        } else if (lv >= 10) {
          this.synergyGfx.lineStyle(1.9, 0xffdc88, 0.44);
          this.synergyGfx.drawCircle(cx, cy, baseR + 1);
        } else {
          this.synergyGfx.lineStyle(1.5, 0xb6f2f0, 0.36);
          this.synergyGfx.drawCircle(cx, cy, baseR);
        }
      }

      // Draw Enter targeted beams & Volt Jellyfish electric arcs on the SAME synergyGfx batch
      for (let i = this.enterBeams.length - 1; i >= 0; i--) {
        const bm = this.enterBeams[i];
        bm.age += dt;
        if (bm.age >= bm.life) {
          this.enterBeams.splice(i, 1);
          continue;
        }
        const p = bm.age / bm.life;
        const alpha = (1 - p) * 0.88;
        const mx = (bm.startX + bm.targetX) * 0.5 + (bm.crit ? 42 : -28);
        const my = (bm.startY + bm.targetY) * 0.5 - 24;
        const headT = Math.min(1, p * 2.2);
        const curX = (1 - headT) * (1 - headT) * bm.startX + 2 * (1 - headT) * headT * mx + headT * headT * bm.targetX;
        const curY = (1 - headT) * (1 - headT) * bm.startY + 2 * (1 - headT) * headT * my + headT * headT * bm.targetY;
        const col = bm.crit ? 0xff9d86 : 0xffe48a;
        this.synergyGfx.lineStyle(bm.crit ? 7.0 : 5.0, col, alpha * 0.56);
        this.synergyGfx.moveTo(bm.startX, bm.startY);
        this.synergyGfx.quadraticCurveTo(mx, my, curX, curY);
        this.synergyGfx.lineStyle(bm.crit ? 3.2 : 2.2, 0xfff8dc, alpha * 0.96);
        this.synergyGfx.moveTo(bm.startX, bm.startY);
        this.synergyGfx.quadraticCurveTo(mx, my, curX, curY);
      }

      for (let i = this.voltArcs.length - 1; i >= 0; i--) {
        const arc = this.voltArcs[i];
        arc.age += dt;
        if (arc.age >= arc.life) {
          this.voltArcs.splice(i, 1);
          continue;
        }
        const livePet = this.petEntities.get("pet_jelly_volt");
        const liveFish = this.fishEntities.get(arc.targetUid);
        const sx = livePet ? livePet.x : arc.sx;
        const sy = livePet ? livePet.y - 12 : arc.sy;
        const tx = liveFish ? clamp(liveFish.x, 40, this.width - 40) : arc.tx;
        const ty = liveFish ? clamp(liveFish.y, 40, this.height - 40) : arc.ty;
        const fade = 1 - arc.age / arc.life;
        const dx = tx - sx;
        const dy = ty - sy;
        const len = Math.max(1, Math.hypot(dx, dy));
        const nx = -dy / len;
        const ny = dx / len;
        const segs = 5;
        this.synergyGfx.lineStyle(3.4, 0x7ae8ff, fade * 0.55);
        this.synergyGfx.moveTo(sx, sy);
        for (let k = 1; k < segs; k++) {
          const u = k / segs;
          const jitter = Math.sin(this.simTime * 42 + arc.seed + k * 2.3) * 16 * fade;
          this.synergyGfx.lineTo(sx + dx * u + nx * jitter, sy + dy * u + ny * jitter);
        }
        this.synergyGfx.lineTo(tx, ty);
        this.synergyGfx.lineStyle(1.4, 0xe8fcff, fade * 0.92);
        this.synergyGfx.moveTo(sx, sy);
        for (let k = 1; k < segs; k++) {
          const u = k / segs;
          const jitter = Math.sin(this.simTime * 42 + arc.seed + k * 2.3) * 16 * fade;
          this.synergyGfx.lineTo(sx + dx * u + nx * jitter, sy + dy * u + ny * jitter);
        }
        this.synergyGfx.lineTo(tx, ty);
      }

      // Keystroke energy motes curving smoothly toward active fish with luminous comet trail
      for (let i = this.energyMotes.length - 1; i >= 0; i--) {
        const m = this.energyMotes[i];
        m.age += dt;
        const target = this.fishEntities.get(m.targetUid);
        if (!target || m.age >= m.dur) {
          if (target && m.age >= m.dur) {
            const ax = clamp(target.x, 40, this.width - 40);
            const ay = clamp(target.y, 40, this.height - 40);
            target.triggerMoteArrival();
            this.effects.spawnShockwave(ax, ay, m.gold ? 0xffe68a : 0x9ef8ec, 0.36, 1.15);
            this.effects.spawnBurst(ax, ay, this.lowPowerMode ? 3 : 5, m.gold);
            this.effects.spawnBubble(ax, ay - 6, true, 0.52);
          }
          if (m.sprite.parent) this.effects.fxLayer.removeChild(m.sprite);
          if (!m.sprite.destroyed) m.sprite.destroy();
          this.energyMotes.splice(i, 1);
          continue;
        }
        const t = clamp(m.age / m.dur, 0, 1);
        const eased = 1 - Math.pow(1 - t, 2);
        const inv = 1 - eased;
        const tx = clamp(target.x, 40, this.width - 40);
        const ty = clamp(target.y, 40, this.height - 40);
        const px = inv * inv * m.startX + 2 * inv * eased * m.ctrlX + eased * eased * tx;
        const py = inv * inv * m.startY + 2 * inv * eased * m.ctrlY + eased * eased * ty;
        if (!m.trail) m.trail = [];
        m.trail.push({ x: px, y: py });
        if (m.trail.length > 6) m.trail.shift();
        if (m.trail.length >= 2) {
          const tCol = m.gold ? 0xffe27a : 0x82f6f0;
          for (let k = 1; k < m.trail.length; k++) {
            const frac = k / m.trail.length;
            this.synergyGfx.lineStyle(2.0 + frac * 7.5, tCol, frac * 0.62);
            this.synergyGfx.moveTo(m.trail[k - 1].x, m.trail[k - 1].y);
            this.synergyGfx.lineTo(m.trail[k].x, m.trail[k].y);
            this.synergyGfx.lineStyle(0.8 + frac * 2.8, 0xfffdf2, frac * 0.72);
            this.synergyGfx.moveTo(m.trail[k - 1].x, m.trail[k - 1].y);
            this.synergyGfx.lineTo(m.trail[k].x, m.trail[k].y);
          }
        }
        m.sprite.position.set(px, py);
        const sz = m.baseSize * (0.9 + Math.sin(t * Math.PI) * 0.42);
        m.sprite.width = sz;
        m.sprite.height = sz;
        m.sprite.alpha = Math.min(1, t * 4) * (1 - t * 0.18);
        m.sprite.rotation += dt * 3.8;
      }
      } catch (_fxErr) {}

      try {
        this.aquascape.update(this.simTime, this.deepCurrentRemaining > 0);
      } catch (_aqErr) {}
      // Living bubbles gently rising from equipped chests, clams, chimneys & lanterns
      this._decorBubbleTimer -= dt;
      if (this._decorBubbleTimer <= 0) {
        this._decorBubbleTimer = this.lowPowerMode ? (2.8 + Math.random() * 2.2) : (1.4 + Math.random() * 1.4);
        const emitters = this.aquascape.getBubbleEmitterPoints ? this.aquascape.getBubbleEmitterPoints() : [];
        if (emitters.length > 0) {
          const pt = emitters[Math.floor(Math.random() * emitters.length)];
          this.effects.spawnBubble(pt.x + (Math.random() - 0.5) * 18, pt.y, true, 0.58);
        }
      }
      // Gentle Studio Ghibli depth parallax across backdrop/midground/foreground layers (disabled in low_power_mode)
      // Seabed tremor offsets ONLY substrate/midground/foreground layers (never bgLayer/backdropLayer/causticsLayer/fishLayer)
      this.aquascape.substrateLayer.position.set(shakeX * 0.45, shakeY * 0.35);
      if (this.parallaxEnabled && !this.lowPowerMode) {
        const driftX = Math.sin(this.simTime * 0.28) * 0.18;
        const driftY = Math.cos(this.simTime * 0.22) * 0.12;
        this.parallaxX += ((this.targetParallaxX + driftX) - this.parallaxX) * Math.min(1, 2.8 * dt);
        this.parallaxY += ((this.targetParallaxY + driftY) - this.parallaxY) * Math.min(1, 2.8 * dt);
        if (this.aquascape.setBackdropParallax) {
          this.aquascape.setBackdropParallax(-this.parallaxX * 7, -this.parallaxY * 4);
        }
        this.aquascape.midLayer.position.set(-this.parallaxX * 4 + shakeX * 0.65, -this.parallaxY * 2 + shakeY * 0.45);
        this.aquascape.fgLayer.position.set(-this.parallaxX * 11 + shakeX * 1.0, -this.parallaxY * 5 + shakeY * 0.65);
      } else {
        this.parallaxX *= 0.9;
        this.parallaxY *= 0.9;
        if (this.aquascape.setBackdropParallax) {
          this.aquascape.setBackdropParallax(0, 0);
        }
        this.aquascape.midLayer.position.set(shakeX * 0.65, shakeY * 0.45);
        this.aquascape.fgLayer.position.set(shakeX * 1.0, shakeY * 0.65);
      }
      this.effects.update(
        this.simTime,
        dt,
        this.feverRemaining > 0,
        this.deepCurrentRemaining > 0,
        this.feedBar,
        this.algaeLevel,
        this.aquascape.usingRealTankBg
      );

      // Draw crisp Decor Mode selection / hover outlines (zero shadowBlur, zero pure black)
      if (this.decorOverlayGfx) {
        this.decorOverlayGfx.clear();
        if (this.decorMode) {
          const drawBox = (item, colorHex, alpha, doubleRing) => {
            if (!item || !item.sprite) return;
            const sp = item.sprite;
            const hw = Math.max(28, Math.abs(sp.width || 64) * 0.54);
            const h = Math.max(36, Math.abs(sp.height || 64));
            const lx = sp.x - hw;
            const ty = sp.y - h * 0.96;
            const bw = hw * 2;
            const bh = h * 1.04;
            this.decorOverlayGfx.lineStyle(doubleRing ? 2.4 : 1.6, colorHex, alpha);
            this.decorOverlayGfx.drawRoundedRect(lx, ty, bw, bh, 12);
            if (doubleRing) {
              this.decorOverlayGfx.lineStyle(1.8, 0xfff0c2, alpha * 0.85);
              this.decorOverlayGfx.drawEllipse(sp.x, sp.y + 4, hw * 0.72, 10);
              this.decorOverlayGfx.beginFill(0xffe48a, 0.22);
              this.decorOverlayGfx.drawEllipse(sp.x, sp.y + 4, hw * 0.52, 6);
              this.decorOverlayGfx.endFill();
            }
          };
          if (this.hoveredDecorUid && this.hoveredDecorUid !== this.selectedDecorUid) {
            drawBox(this.aquascape.getDecorItem(this.hoveredDecorUid), 0x9ef8ec, 0.65, false);
          }
          if (this.selectedDecorUid) {
            drawBox(this.aquascape.getDecorItem(this.selectedDecorUid), 0xffe48a, 0.92, true);
          }
        }
      }
      } catch (_err) {}
    }
  }

  root.LuminaPixiApp = LuminaPixiApp;
})(typeof globalThis !== "undefined" ? globalThis : this);
