/* Lumina Wallpaper Tank v0.1 - PixiJS v7 SimpleRope Mesh Animator & Caustics Filter
 * Deforms any static right-facing fish PNG or watercolor fallback texture with
 * a silky 14-segment horizontal S-wave, tail sway, breathing, and turn squash-stretch.
 * Zero pure-black hard outlines, zero shadowBlur, zero emojis.
 */
(function (root) {
  "use strict";

  const MESH_SEGMENTS = 14;

  // Lightweight GLSL fragment shader casting animated sunlit caustics on the seabed.
  const CAUSTICS_FRAG = `
    varying vec2 vTextureCoord;
    uniform sampler2D uSampler;
    uniform float uTime;
    uniform vec2 uResolution;
    uniform float uIntensity;
    uniform float uBandStart;

    float waveGrid(vec2 p, float t) {
      float a = sin(p.x * 9.5 + t * 1.15 + cos(p.y * 7.2 - t * 0.8));
      float b = sin(p.y * 11.0 - t * 0.95 + sin(p.x * 6.4 + t * 0.7));
      float c = cos((p.x + p.y) * 8.0 + t * 0.65);
      float v = (a + b + c) / 3.0;
      return pow(clamp(1.0 - abs(v), 0.0, 1.0), 4.0);
    }

    void main(void) {
      vec4 base = texture2D(uSampler, vTextureCoord);
      vec2 uv = vTextureCoord;
      uv.x *= max(1.0, uResolution.x / max(1.0, uResolution.y));
      float caustic = waveGrid(uv * 1.45, uTime) * 0.7 + waveGrid(uv * 2.15 + vec2(1.7, 0.8), -uTime * 0.85) * 0.45;
      float bandMask = smoothstep(uBandStart, min(0.95, uBandStart + 0.28), vTextureCoord.y) * (1.0 - smoothstep(0.96, 1.0, vTextureCoord.y));
      vec3 tint = vec3(0.82, 0.98, 0.94);
      vec3 outRgb = base.rgb + tint * (caustic * uIntensity * bandMask * base.a);
      gl_FragColor = vec4(outRgb, base.a);
    }
  `;

  const CAUSTICS_VERT = `
    precision mediump float;
    attribute vec2 aVertexPosition;
    attribute vec2 aTextureCoord;
    uniform mat3 translationMatrix;
    uniform mat3 projectionMatrix;
    varying vec2 vUv;

    void main(void) {
      vUv = aTextureCoord;
      gl_Position = vec4((projectionMatrix * translationMatrix * vec3(aVertexPosition, 1.0)).xy, 0.0, 1.0);
    }
  `;

  const CAUSTICS_QUAD_FRAG = `
    precision mediump float;
    varying vec2 vUv;
    uniform float uTime;
    uniform vec2 uResolution;
    uniform float uIntensity;
    uniform vec3 uTint;

    float waveGrid(vec2 p, float t) {
      float a = sin(p.x * 9.5 + t * 1.15 + cos(p.y * 7.2 - t * 0.8));
      float b = sin(p.y * 11.0 - t * 0.95 + sin(p.x * 6.4 + t * 0.7));
      float c = cos((p.x + p.y) * 8.0 + t * 0.65);
      float v = (a + b + c) * 0.333333;
      return pow(clamp(1.0 - abs(v), 0.0, 1.0), 4.0);
    }

    void main(void) {
      vec2 uv = vUv;
      uv.x *= max(1.0, uResolution.x / max(1.0, uResolution.y));
      float caustic = waveGrid(uv * 1.4, uTime) * 0.72 + waveGrid(uv * 2.1 + vec2(1.7, 0.8), -uTime * 0.85) * 0.44;
      float band = smoothstep(0.0, 0.38, vUv.y) * (1.0 - smoothstep(0.92, 1.0, vUv.y));
      float alpha = clamp(caustic * uIntensity * band, 0.0, 0.48);
      gl_FragColor = vec4(uTint * alpha, alpha);
    }
  `;

  function createCausticsMesh(width, height) {
    if (typeof PIXI === "undefined" || !PIXI.Mesh || !PIXI.PlaneGeometry || !PIXI.Shader) {
      return null;
    }
    const w = Math.max(1, width || 1920);
    const h = Math.max(1, height || 540);
    const geom = new PIXI.PlaneGeometry(w, h, 2, 2);
    const shader = PIXI.Shader.from(CAUSTICS_VERT, CAUSTICS_QUAD_FRAG, {
      uTime: 0.0,
      uResolution: [w, Math.max(1, h * 2.0)],
      uIntensity: 0.16,
      uTint: [0.80, 0.98, 0.94]
    });
    const mesh = new PIXI.Mesh(geom, shader);
    mesh.blendMode = PIXI.BLEND_MODES.ADD;
    mesh.eventMode = "none";
    return mesh;
  }

  function createCausticsFilter(width, height) {
    if (typeof PIXI === "undefined" || !PIXI.Filter) return null;
    const filter = new PIXI.Filter(undefined, CAUSTICS_FRAG, {
      uTime: 0.0,
      uResolution: [Math.max(1, width || 1920), Math.max(1, height || 1080)],
      uIntensity: 0.22,
      uBandStart: 0.05
    });
    return filter;
  }

  function createSoftGlowTexture(hexColor, size) {
    const dim = size || 128;
    const canvas = document.createElement("canvas");
    canvas.width = dim;
    canvas.height = dim;
    const ctx = canvas.getContext("2d");
    const cx = dim * 0.5;
    const g = ctx.createRadialGradient(cx, cx, dim * 0.06, cx, cx, cx);
    g.addColorStop(0, hexColor || "rgba(255, 232, 148, 0.75)");
    g.addColorStop(0.45, "rgba(255, 224, 140, 0.22)");
    g.addColorStop(1, "rgba(255, 224, 140, 0)");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, dim, dim);
    return PIXI.Texture.from(canvas);
  }

  const QUALITY_SIZE_SCALE = {
    normal: 1.00, // 常鱗（現行基準大小）
    jade:   1.16, // 碧輝
    azure:  1.32, // 琉璃
    astral: 1.48, // 星輝
    prism:  1.64  // 虹霓（原 v5.0.1 大體型尺寸）
  };

  const CROWN_PALETTES = {
    normal: { top: "#FFFDF8", mid: "#E2E8F0", bot: "#94A3B8", stroke: "#475569", gem1: "#F8FAFC", gem2: "#CBD5E1" },
    jade:   { top: "#D1FAE5", mid: "#34D399", bot: "#059669", stroke: "#065F46", gem1: "#6EE7B7", gem2: "#FEF08A" },
    azure:  { top: "#E0F2FE", mid: "#38BDF8", bot: "#0284C7", stroke: "#0C4A6E", gem1: "#7DD3FC", gem2: "#FDE68A" },
    astral: { top: "#F3E8FF", mid: "#A78BFA", bot: "#6D28D9", stroke: "#4C1D95", gem1: "#DDD6FE", gem2: "#67E8F9" },
    prism:  { top: "#FFEDD5", mid: "#FB923C", bot: "#EA580C", stroke: "#9A3412", gem1: "#FDE047", gem2: "#F472B6" }
  };

  function createCrownTexture(qualityKey) {
    const pal = CROWN_PALETTES[qualityKey] || CROWN_PALETTES.normal;
    const canvas = document.createElement("canvas");
    canvas.width = 48;
    canvas.height = 36;
    const ctx = canvas.getContext("2d");
    const grad = ctx.createLinearGradient(8, 6, 40, 30);
    grad.addColorStop(0, pal.top);
    grad.addColorStop(0.5, pal.mid);
    grad.addColorStop(1, pal.bot);
    ctx.fillStyle = grad;
    ctx.strokeStyle = pal.stroke;
    ctx.lineWidth = 2;
    ctx.lineJoin = "round";
    ctx.beginPath();
    ctx.moveTo(8, 28);
    ctx.lineTo(6, 12);
    ctx.lineTo(17, 19);
    ctx.lineTo(24, 6);
    ctx.lineTo(31, 19);
    ctx.lineTo(42, 12);
    ctx.lineTo(40, 28);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = pal.gem1;
    ctx.beginPath();
    ctx.arc(24, 21, 3.1, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = pal.gem2;
    ctx.beginPath();
    ctx.arc(15, 22.5, 2.2, 0, Math.PI * 2);
    ctx.arc(33, 22.5, 2.2, 0, Math.PI * 2);
    ctx.fill();
    return PIXI.Texture.from(canvas);
  }

  function createHungryBubbleTexture() {
    const canvas = document.createElement("canvas");
    canvas.width = 48;
    canvas.height = 42;
    const ctx = canvas.getContext("2d");
    ctx.fillStyle = "rgba(255, 249, 238, 0.92)";
    ctx.strokeStyle = "#6E5242";
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    ctx.ellipse(24, 17, 18, 12, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();

    ctx.beginPath();
    ctx.arc(24, 34, 3.2, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();

    // Dashed warm food pellet emblem inside thought bubble
    ctx.strokeStyle = "#D87A42";
    ctx.lineWidth = 2.2;
    ctx.setLineDash([4, 3]);
    ctx.beginPath();
    ctx.arc(24, 17, 5.8, 0, Math.PI * 2);
    ctx.stroke();
    ctx.setLineDash([]);
    return PIXI.Texture.from(canvas);
  }

  function createSatisfiedBubbleTexture() {
    const canvas = document.createElement("canvas");
    canvas.width = 48;
    canvas.height = 42;
    const ctx = canvas.getContext("2d");
    ctx.fillStyle = "rgba(255, 248, 244, 0.94)";
    ctx.strokeStyle = "#B87872";
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    ctx.ellipse(24, 17, 15, 11.5, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();

    ctx.beginPath();
    ctx.arc(24, 33.5, 2.8, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();

    // Warm coral-pink watercolor heart (strictly zero pure black, zero emoji)
    const hg = ctx.createLinearGradient(18, 11, 30, 23);
    hg.addColorStop(0, "#FFADAE");
    hg.addColorStop(1, "#E86F7A");
    ctx.fillStyle = hg;
    ctx.beginPath();
    ctx.moveTo(24, 22.8);
    ctx.bezierCurveTo(15.5, 17.8, 15.5, 11.2, 20.6, 11.2);
    ctx.bezierCurveTo(22.6, 11.2, 23.6, 12.6, 24, 13.7);
    ctx.bezierCurveTo(24.4, 12.6, 25.4, 11.2, 27.4, 11.2);
    ctx.bezierCurveTo(32.5, 11.2, 32.5, 17.8, 24, 22.8);
    ctx.closePath();
    ctx.fill();
    return PIXI.Texture.from(canvas);
  }

  function createSelectRingTexture() {
    const canvas = document.createElement("canvas");
    canvas.width = 160;
    canvas.height = 160;
    const ctx = canvas.getContext("2d");
    ctx.strokeStyle = "rgba(255, 234, 162, 0.88)";
    ctx.lineWidth = 4;
    ctx.setLineDash([12, 8]);
    ctx.beginPath();
    ctx.arc(80, 80, 66, 0, Math.PI * 2);
    ctx.stroke();
    return PIXI.Texture.from(canvas);
  }

  class SharedOverlayTextures {
    constructor() {
      this.crown = null;
      this.crowns = {};
      this.hungry = null;
      this.satisfied = null;
      this.aura = null;
      this.shinyAura = null;
      this.crystalAura = null;
      this.astralAura = null;
      this.selectRing = null;
    }

    ensure() {
      if (!this.crown) this.crown = createCrownTexture("normal");
      for (const q of ["normal", "jade", "azure", "astral", "prism"]) {
        if (!this.crowns[q]) this.crowns[q] = createCrownTexture(q);
      }
      if (!this.hungry) this.hungry = createHungryBubbleTexture();
      if (!this.satisfied) this.satisfied = createSatisfiedBubbleTexture();
      if (!this.aura) this.aura = createSoftGlowTexture("rgba(255, 234, 152, 0.65)", 140);
      if (!this.shinyAura) this.shinyAura = createSoftGlowTexture("rgba(255, 240, 178, 0.72)", 144);
      if (!this.crystalAura) this.crystalAura = createSoftGlowTexture("rgba(164, 240, 255, 0.72)", 144);
      if (!this.astralAura) this.astralAura = createSoftGlowTexture("rgba(226, 188, 255, 0.82)", 168);
      if (!this.selectRing) this.selectRing = createSelectRingTexture();
    }

    setCrownOverride(qualityKey, tex) {
      if (CROWN_PALETTES[qualityKey] && tex) {
        this.crowns[qualityKey] = tex;
        if (qualityKey === "normal") this.crown = tex;
      }
    }

    getCrownTexture(qualityKey) {
      this.ensure();
      return this.crowns[qualityKey] || this.crowns.normal || this.crown;
    }
  }

  const sharedOverlays = new SharedOverlayTextures();

  const SWIM_ARCHETYPES = {
    danio_stripe:    { style: "dart",    cruiseMin: 76, cruiseMax: 98, chase: 278, depthMin: 0.10, depthMax: 0.52, steerMul: 1.25, bobAmp: 5, pauseChance: 0.06, pauseMin: 0.5, pauseMax: 1.1, burstChance: 0.34, burstMul: 1.48, wagMul: 1.18, ampMul: 0.90 },
    tetra_sleek:     { style: "dart",    cruiseMin: 68, cruiseMax: 90, chase: 266, depthMin: 0.22, depthMax: 0.68, steerMul: 1.18, bobAmp: 5, pauseChance: 0.08, pauseMin: 0.6, pauseMax: 1.2, burstChance: 0.28, burstMul: 1.42, wagMul: 1.14, ampMul: 0.92 },
    damselfish_oval: { style: "brisk",   cruiseMin: 58, cruiseMax: 78, chase: 252, depthMin: 0.26, depthMax: 0.74, steerMul: 1.12, bobAmp: 6, pauseChance: 0.16, pauseMin: 0.7, pauseMax: 1.5, burstChance: 0.22, burstMul: 1.36, wagMul: 1.06, ampMul: 0.96 },
    guppy_fan:       { style: "lively",  cruiseMin: 54, cruiseMax: 72, chase: 244, depthMin: 0.12, depthMax: 0.58, steerMul: 1.08, bobAmp: 7, pauseChance: 0.14, pauseMin: 0.7, pauseMax: 1.5, burstChance: 0.18, burstMul: 1.30, wagMul: 1.08, ampMul: 1.05 },
    clown_round:     { style: "playful", cruiseMin: 44, cruiseMax: 60, chase: 226, depthMin: 0.40, depthMax: 0.84, steerMul: 1.02, bobAmp: 9, pauseChance: 0.22, pauseMin: 0.8, pauseMax: 1.8, burstChance: 0.14, burstMul: 1.28, wagMul: 1.04, ampMul: 1.06 },
    molly_plump:     { style: "steady",  cruiseMin: 46, cruiseMax: 62, chase: 228, depthMin: 0.24, depthMax: 0.72, steerMul: 0.96, bobAmp: 6, pauseChance: 0.18, pauseMin: 0.8, pauseMax: 1.7, burstChance: 0.10, burstMul: 1.22, wagMul: 0.98, ampMul: 0.98 },
    butterfly_tall:  { style: "glide",   cruiseMin: 38, cruiseMax: 54, chase: 214, depthMin: 0.24, depthMax: 0.74, steerMul: 0.88, bobAmp: 6, pauseChance: 0.30, pauseMin: 1.0, pauseMax: 2.3, burstChance: 0.08, burstMul: 1.24, wagMul: 0.90, ampMul: 0.96 },
    goldfish_veil:   { style: "serene",  cruiseMin: 34, cruiseMax: 48, chase: 204, depthMin: 0.32, depthMax: 0.80, steerMul: 0.84, bobAmp: 7, pauseChance: 0.28, pauseMin: 1.1, pauseMax: 2.4, burstChance: 0.06, burstMul: 1.20, wagMul: 0.86, ampMul: 1.10 },
    ryukin_arch:     { style: "serene",  cruiseMin: 32, cruiseMax: 46, chase: 200, depthMin: 0.38, depthMax: 0.84, steerMul: 0.82, bobAmp: 8, pauseChance: 0.32, pauseMin: 1.1, pauseMax: 2.5, burstChance: 0.05, burstMul: 1.18, wagMul: 0.88, ampMul: 1.04 },
    angel_ribbon:    { style: "regal",   cruiseMin: 26, cruiseMax: 40, chase: 192, depthMin: 0.20, depthMax: 0.74, steerMul: 0.76, bobAmp: 5, pauseChance: 0.42, pauseMin: 1.3, pauseMax: 2.9, burstChance: 0.04, burstMul: 1.18, wagMul: 0.78, ampMul: 1.08 },
    puffer_chubby:   { style: "hover",   cruiseMin: 24, cruiseMax: 36, chase: 184, depthMin: 0.36, depthMax: 0.84, steerMul: 0.78, bobAmp: 9, pauseChance: 0.46, pauseMin: 1.3, pauseMax: 3.0, burstChance: 0.06, burstMul: 1.22, wagMul: 0.96, ampMul: 0.82 },
    // v5.2 Marine Fauna motion profiles
    fauna_shrimp:     { style: "shrimp_hop",    cruiseMin: 26, cruiseMax: 40, chase: 140, depthMin: 0.88, depthMax: 0.98, steerMul: 1.35, bobAmp: 2, pauseChance: 0.36, pauseMin: 0.9, pauseMax: 2.2, burstChance: 0.14, burstMul: 1.35, wagMul: 0.82, ampMul: 0.42 },
    fauna_crab:       { style: "crab_walk",     cruiseMin: 22, cruiseMax: 34, chase: 118, depthMin: 0.92, depthMax: 0.99, steerMul: 1.4,  bobAmp: 1, pauseChance: 0.42, pauseMin: 1.0, pauseMax: 2.5, burstChance: 0.10, burstMul: 1.28, wagMul: 0.55, ampMul: 0.22 },
    fauna_lobster:    { style: "crab_walk",     cruiseMin: 20, cruiseMax: 32, chase: 110, depthMin: 0.92, depthMax: 0.99, steerMul: 1.2,  bobAmp: 1, pauseChance: 0.44, pauseMin: 1.2, pauseMax: 2.8, burstChance: 0.08, burstMul: 1.25, wagMul: 0.52, ampMul: 0.24 },
    fauna_garden_eel: { style: "garden_eel",    cruiseMin: 0,  cruiseMax: 0,  chase: 0,   depthMin: 0.95, depthMax: 0.99, steerMul: 0.0,  bobAmp: 0, pauseChance: 1.0,  pauseMin: 2.0, pauseMax: 4.0, burstChance: 0.0,  burstMul: 1.0,  wagMul: 0.42, ampMul: 0.25 },
    fauna_turtle:     { style: "slow_glide",    cruiseMin: 18, cruiseMax: 28, chase: 146, depthMin: 0.28, depthMax: 0.72, steerMul: 0.62, bobAmp: 4, pauseChance: 0.26, pauseMin: 1.2, pauseMax: 2.6, burstChance: 0.04, burstMul: 1.15, wagMul: 0.45, ampMul: 0.68 },
    fauna_manta:      { style: "slow_glide",    cruiseMin: 22, cruiseMax: 34, chase: 158, depthMin: 0.24, depthMax: 0.68, steerMul: 0.65, bobAmp: 5, pauseChance: 0.18, pauseMin: 1.0, pauseMax: 2.2, burstChance: 0.05, burstMul: 1.18, wagMul: 0.45, ampMul: 0.85 },
    fauna_dumbo_octo: { style: "slow_glide",    cruiseMin: 18, cruiseMax: 28, chase: 132, depthMin: 0.30, depthMax: 0.74, steerMul: 0.72, bobAmp: 12, pauseChance: 0.35, pauseMin: 1.0, pauseMax: 2.4, burstChance: 0.05, burstMul: 1.16, wagMul: 0.55, ampMul: 0.72 },
    fauna_sea_angel:  { style: "slow_glide",    cruiseMin: 16, cruiseMax: 26, chase: 124, depthMin: 0.22, depthMax: 0.66, steerMul: 0.70, bobAmp: 14, pauseChance: 0.30, pauseMin: 1.0, pauseMax: 2.2, burstChance: 0.04, burstMul: 1.15, wagMul: 0.52, ampMul: 0.76 },
    fauna_dugong:     { style: "beluga_cruise", cruiseMin: 24, cruiseMax: 36, chase: 152, depthMin: 0.10, depthMax: 0.36, steerMul: 0.64, bobAmp: 6, pauseChance: 0.16, pauseMin: 0.9, pauseMax: 2.0, burstChance: 0.05, burstMul: 1.18, wagMul: 0.58, ampMul: 0.78 },
    fauna_beluga:     { style: "beluga_cruise", cruiseMin: 28, cruiseMax: 42, chase: 166, depthMin: 0.08, depthMax: 0.34, steerMul: 0.70, bobAmp: 6, pauseChance: 0.14, pauseMin: 0.8, pauseMax: 1.8, burstChance: 0.08, burstMul: 1.24, wagMul: 0.62, ampMul: 0.84 },
    fauna_dolphin:    { style: "beluga_cruise", cruiseMin: 36, cruiseMax: 52, chase: 188, depthMin: 0.08, depthMax: 0.32, steerMul: 0.82, bobAmp: 7, pauseChance: 0.10, pauseMin: 0.6, pauseMax: 1.4, burstChance: 0.14, burstMul: 1.32, wagMul: 0.72, ampMul: 0.88 },
    fauna_orca:       { style: "beluga_cruise", cruiseMin: 34, cruiseMax: 48, chase: 180, depthMin: 0.08, depthMax: 0.34, steerMul: 0.76, bobAmp: 6, pauseChance: 0.10, pauseMin: 0.7, pauseMax: 1.5, burstChance: 0.12, burstMul: 1.28, wagMul: 0.66, ampMul: 0.86 },
    fauna_narwhal:    { style: "beluga_cruise", cruiseMin: 26, cruiseMax: 40, chase: 162, depthMin: 0.08, depthMax: 0.35, steerMul: 0.66, bobAmp: 5, pauseChance: 0.16, pauseMin: 0.9, pauseMax: 1.8, burstChance: 0.08, burstMul: 1.22, wagMul: 0.56, ampMul: 0.80 },
    fauna_whale:      { style: "deep_whale",    cruiseMin: 14, cruiseMax: 22, chase: 96,  depthMin: 0.16, depthMax: 0.52, steerMul: 0.42, bobAmp: 4, pauseChance: 0.0,  pauseMin: 0.5, pauseMax: 1.0, burstChance: 0.0,  burstMul: 1.0,  wagMul: 0.38, ampMul: 0.64 }
  };

  function resolveSwimProfile(spec) {
    const s = spec || {};
    const tpl = s.body_template || "guppy_fan";
    const base = Object.assign({}, SWIM_ARCHETYPES[tpl] || SWIM_ARCHETYPES.guppy_fan);
    const id = String(s.id || "").toLowerCase();
    const mp = String(s.motion_profile || "");

    if (mp === "slow_glide") {
      base.wagMul = s.float_bob ? 0.52 : 0.45;
      base.cruiseMin = Math.min(base.cruiseMin, 28);
      base.cruiseMax = Math.min(base.cruiseMax, 38);
    } else if (mp === "deep_whale") {
      base.wagMul = 0.38;
    } else if (!mp && (id.includes("jelly") || id.includes("whale") || id.includes("moonray") || id.includes("ray") || id.includes("ghost"))) {
      base.cruiseMin *= 0.78;
      base.cruiseMax *= 0.78;
      base.wagMul *= 0.80;
      base.pauseChance = Math.min(0.65, base.pauseChance + 0.12);
    } else if (!mp && (id.includes("koi") || id.includes("dragon"))) {
      base.cruiseMin *= 0.86;
      base.cruiseMax *= 0.86;
      base.steerMul *= 0.85;
    }

    const scale = typeof s.scale === "number" ? s.scale : 1.0;
    if (scale > 1.15) {
      const sizeDiv = Math.min(1.22, scale / 1.05);
      base.cruiseMin /= sizeDiv;
      base.cruiseMax /= sizeDiv;
    }

    if (s.swim_profile && typeof s.swim_profile === "object") {
      Object.assign(base, s.swim_profile);
    }
    return base;
  }

  function isTextureAlive(tex) {
    return Boolean(tex && tex.baseTexture && !tex.baseTexture.destroyed && tex.valid !== false);
  }

  class FishMeshEntity {
    constructor(uid, spec, texture, baseWidth, segments) {
      sharedOverlays.ensure();
      this.uid = uid;
      this.spec = spec;
      this.baseWidth = baseWidth || 128;
      this.segments = Math.max(6, Math.min(20, segments || MESH_SEGMENTS));
      this.swimProfile = resolveSwimProfile(spec);
      this.phase = Math.random() * Math.PI * 2;
      this.swimPhase = this.phase;
      this.smoothSpeed = 1.0;
      this.cruiseSpeed = this.swimProfile.cruiseMin + Math.random() * (this.swimProfile.cruiseMax - this.swimProfile.cruiseMin);
      this.pauseTimer = 0;
      this.burstTimer = 0;
      this.burstCooldown = 2 + Math.random() * 6;
      this.facing = 1;
      this.visualFacing = 1;
      this.flipCooldown = 0;
      this.flipTimer = 0;
      this.hoverScale = 1.0;
      this.eatBounce = 0;
      this.spinTimer = 0;
      this.keystrokeFlash = 0;
      this.tailPulseTimer = 0;
      this._meshPhaseOffset = Math.random() < 0.5 ? 0 : 1;
      this.pitch = 0;
      this.stage = 0;
      this.hungry = false;
      this.feedingCdUntil = 0;
      this.isSelected = false;
      this.isHovered = false;
      this.isVisitor = false;
      this.entering = false;
      this.exiting = false;
      this.exitDir = 1;
      this.lifeTimer = 18 + Math.random() * 14;
      this.variant = "normal";
      this.quality = null;
      this.qualityRevealed = false;
      this.revealTimer = 0;
      this.x = 400;
      this.y = 300;
      this.vx = 40;
      this.vy = 0;
      this.targetX = 800;
      this.targetY = 300;
      this.wanderTimer = 2 + Math.random() * 3;
      this.scaleMul = 1.0;

      // v5.2 Marine Fauna ecology & motion state
      this.ecologyLayer = String((spec && spec.ecology_layer) || "mid");
      this.motionProfile = String((spec && spec.motion_profile) || "");
      this.envTintHex = 0xffffff;
      this.burrowX = null;
      this.burrowSandY = null;
      this.eelEmerge = 1.0;
      this.eelHideTimer = 0.0;
      this.eelShyCooldown = 0.0;
      this.hopTimer = 3.0 + Math.random() * 3.0;
      this.hopProgress = 0.0;
      this.hopHeight = 0.0;
      this.clawWaveTimer = 4.0 + Math.random() * 4.5;
      this.clawWaveActive = 0.0;
      this.bubbleRingTimer = 25.0 + Math.random() * 15.0;
      this.planktonTimer = 0.45 + Math.random() * 0.65;
      this.glidePhase = Math.random() * Math.PI * 2;
      this.glideStroke = 0.0;
      this.stepPhase = Math.random() * Math.PI * 2;
      this.stepTilt = 0.0;
      this.gaitState = this.motionProfile === "shrimp_hop" ? "graze" : "pause";
      this.gaitTimer = 0.6 + Math.random() * 1.4;
      this.crabSidestep = false;
      this.isGardenEel = this.motionProfile === "garden_eel";
      this.eelLookTimer = 4.5 + Math.random() * 6.5;
      if (this.isGardenEel) {
        const initDir = Math.random() < 0.5 ? 1 : -1;
        this.facing = initDir;
        this.visualFacing = initDir;
      }
      this.eelMask = null;
      this.eelMaskY = -1;

      this.container = new PIXI.Container();

      // Soft additive crown glow aura
      this.auraSprite = new PIXI.Sprite(sharedOverlays.aura);
      this.auraSprite.anchor.set(0.5);
      this.auraSprite.blendMode = PIXI.BLEND_MODES.ADD;
      this.auraSprite.visible = false;
      this.container.addChild(this.auraSprite);

      // Horizontal SimpleRope spine (head right at last index, tail left at index 0)
      this.points = [];
      this.flexWeights = [];
      for (let i = 0; i < this.segments; i++) {
        const t = i / (this.segments - 1);
        this.points.push(new PIXI.Point((t - 0.5) * this.baseWidth, 0));
        this.flexWeights.push(Math.pow(1 - t, 1.55));
      }
      this.rope = new PIXI.SimpleRope(texture, this.points);
      this.container.addChild(this.rope);

      // Crown accessory for stage >= 2
      this.crownSprite = new PIXI.Sprite(sharedOverlays.crown);
      this.crownSprite.anchor.set(0.5, 0.9);
      this.crownSprite.scale.set(0.66);
      this.crownSprite.visible = false;
      this.container.addChild(this.crownSprite);

      // Warm watercolor hungry bubble (non-lethal low-pressure cue)
      this.hungrySprite = new PIXI.Sprite(sharedOverlays.hungry);
      this.hungrySprite.anchor.set(0.5, 1.0);
      this.hungrySprite.scale.set(0.62);
      this.hungrySprite.visible = false;
      this.container.addChild(this.hungrySprite);

      // Satisfied heart bubble while in 20-30s independent feeding cooldown
      this.satisfiedSprite = new PIXI.Sprite(sharedOverlays.satisfied);
      this.satisfiedSprite.anchor.set(0.5, 1.0);
      this.satisfiedSprite.scale.set(0.6);
      this.satisfiedSprite.visible = false;
      this.container.addChild(this.satisfiedSprite);

      // Gentle dashed ring shown when fish is selected in Inspector Card
      this.selectRing = new PIXI.Sprite(sharedOverlays.selectRing);
      this.selectRing.anchor.set(0.5);
      this.selectRing.visible = false;
      this.container.addChildAt(this.selectRing, 0);

      // Vertical bottom-anchored sprite mode for garden eels (avoids horizontal SimpleRope stretch)
      this.eelSprite = null;
      if (this.isGardenEel) {
        this.rope.visible = false;
        this.eelSprite = new PIXI.Sprite(texture);
        this.eelSprite.anchor.set(0.5, 1.0);
        this.container.addChildAt(this.eelSprite, this.container.getChildIndex(this.rope) + 1);
        this.eelMask = new PIXI.Graphics();
        this.container.addChild(this.eelMask);
        this.eelSprite.mask = this.eelMask;
      }

      this.setTexture(texture);
    }

    setTexture(texture) {
      if (!isTextureAlive(texture)) return;
      if (this.eelSprite) {
        this.eelSprite.texture = texture;
      }
      const shader = this.rope && this.rope.shader;
      const cur = shader && shader.uniforms ? shader.uniforms.uSampler : null;
      if (shader && shader.uniforms && (!cur || !cur.baseTexture || cur.baseTexture.destroyed)) {
        shader.uniforms.uSampler = texture;
        if (shader.uvMatrix) shader.uvMatrix.texture = texture;
        shader._colorDirty = true;
      } else {
        this.rope.texture = texture;
      }
      // Track natural texture dimensions so SimpleRope preserves exact PNG aspect ratio
      this.texW = texture.width || 256;
      this.texH = texture.height || 192;
      const halfW = this.texW * 0.5;
      const segs = this.points.length;
      for (let i = 0; i < segs; i++) {
        const u = i / (segs - 1);
        this.points[i].x = u * this.texW - halfW;
        this.points[i].y = 0;
      }
      if (this.rope.geometry) {
        this.rope.geometry._width = this.texH;
        if (typeof this.rope.geometry.update === "function") {
          this.rope.geometry.update();
        } else if (typeof this.rope.geometry.invalidate === "function") {
          this.rope.geometry.invalidate();
        }
      }
    }

    triggerEatBounce() {
      this.eatBounce = 1.0;
    }

    triggerPlayfulSpin() {
      this.spinTimer = 0.65;
      this.eatBounce = 1.0;
    }

    triggerMoteArrival() {
      this.keystrokeFlash = 0.42;
      this.tailPulseTimer = 0.55;
    }

    triggerQualityReveal(qualityKey) {
      this.quality = qualityKey || "normal";
      this.qualityRevealed = true;
      this.revealTimer = 1.2;
      this.eatBounce = 1.0;
      this.keystrokeFlash = 0.42;
    }

    triggerFlip(nextFacing, force = false) {
      if (nextFacing !== this.facing) {
        if (!force && this.flipCooldown > 0) return;
        this.facing = nextFacing;
        this.flipCooldown = 0.55;
        this.flipTimer = 0.20;
      }
    }

    updateVisual(time, dt, globalScale, speedBoost, nowSec, skipSpineUpdate) {
      if (this.flipCooldown > 0) this.flipCooldown = Math.max(0, this.flipCooldown - dt);
      if (this.flipTimer > 0) this.flipTimer = Math.max(0, this.flipTimer - dt);
      if (this.eatBounce > 0) this.eatBounce = Math.max(0, this.eatBounce - dt * 3.8);
      if (this.spinTimer > 0) this.spinTimer = Math.max(0, this.spinTimer - dt);
      if (this.keystrokeFlash > 0) this.keystrokeFlash = Math.max(0, this.keystrokeFlash - dt);
      if (this.tailPulseTimer > 0) this.tailPulseTimer = Math.max(0, this.tailPulseTimer - dt);
      if (this.revealTimer > 0) this.revealTimer = Math.max(0, this.revealTimer - dt);

      this.visualFacing += (this.facing - this.visualFacing) * Math.min(1, 10.5 * dt);
      if (Math.abs(this.facing - this.visualFacing) < 0.01) this.visualFacing = this.facing;
      const safeVisualFacing = (this.visualFacing >= 0 ? 1 : -1) * Math.max(0.16, Math.abs(this.visualFacing));

      // v5.1 Cross-DPI normalized height scaling:
      // viewportScale = clamp(logicalH / 1080, 0.55, 1.8) — NEVER multiplied by devicePixelRatio.
      // Consistent visual proportions across 768p, 1080p(100%~150% DPI), 2K, and 4K displays.
      const viewportScale = Math.max(0.55, Math.min(1.8, globalScale || 1.0));
      const stageScale = this.stage === 0 ? 0.68 : this.stage === 1 ? 0.98 : (this.stage >= 3 ? 1.16 : 1.10);
      const specScale = (this.spec && typeof this.spec.scale === "number") ? Math.max(0.65, Math.min(1.55, this.spec.scale)) : 1.0;
      const qKeySize = (this.qualityRevealed && this.quality && QUALITY_SIZE_SCALE[this.quality]) ? this.quality : "normal";
      const qualityScale = QUALITY_SIZE_SCALE[qKeySize] || 1.0;
      const texW = Math.max(1, this.texW || 256);
      const texH = Math.max(1, this.texH || 192);
      const mp = this.motionProfile || "";
      const isCrown = this.stage >= 2;
      const isAstral = this.stage >= 3;
      const isShiny = this.variant === "shiny";
      const isCrystal = this.variant === "crystal";
      const moteGlow = this.keystrokeFlash > 0;
      const isDeepWhale = mp === "deep_whale";
      let targetLogicalH = 74 * stageScale * specScale * qualityScale;
      if (mp === "shrimp_hop" || mp === "crab_walk") {
        // Benthic shrimp & crabs locked to crisp 36px - 54px logical height at 1080p
        targetLogicalH = Math.max(36, Math.min(54, 42 * (0.85 + 0.15 * stageScale) * (0.9 + 0.1 * qualityScale)));
      } else if (mp === "garden_eel") {
        // Garden eels scaled to 88px - 118px logical height at 1080p for clear visual presence
        targetLogicalH = Math.max(88, Math.min(118, 96 * (0.86 + 0.14 * stageScale) * (0.88 + 0.12 * qualityScale)));
      } else if (mp === "slow_glide") {
        // Turtles, rays, dumbo octo, sea angels locked to 72px - 105px logical height at 1080p
        targetLogicalH = Math.max(72, Math.min(105, 80 * (0.85 + 0.15 * stageScale) * (0.88 + 0.12 * qualityScale)));
      } else if (mp === "beluga_cruise") {
        targetLogicalH = Math.max(108, Math.min(142, 112 * (0.86 + 0.14 * stageScale) * (0.92 + 0.08 * qualityScale)));
      } else if (mp === "deep_whale") {
        // Distant misty silhouette whales in pelagicBgLayer
        targetLogicalH = Math.max(155, Math.min(225, 168 * (0.86 + 0.14 * stageScale) * Math.min(1.18, specScale * 0.82)));
      }
      const sBase = stageScale * specScale * qualityScale * viewportScale;
      this.scaleMul = targetLogicalH / 74;
      const normScale = (targetLogicalH * viewportScale) / texH / Math.max(0.01, sBase);
      const renderedHalfH = targetLogicalH * viewportScale * 0.5;

      let flipX = 1.0;
      let flipY = 1.0;
      if (this.flipTimer > 0) {
        const p = 1 - Math.min(1, this.flipTimer / 0.20);
        const s = Math.sin(p * Math.PI);
        flipX = 1 - s * 0.08;
        flipY = 1 + s * 0.05;
      }
      const eatPop = this.eatBounce > 0 ? 1 + Math.sin(this.eatBounce * Math.PI) * 0.25 : 1.0;
      const moteLift = this.keystrokeFlash > 0 ? 1 + Math.sin((this.keystrokeFlash / 0.42) * Math.PI) * 0.055 : 1.0;
      const targetHover = this.isHovered && !this.isSelected ? 1.045 : 1.0;
      this.hoverScale += (targetHover - this.hoverScale) * Math.min(1, 10 * dt);
      const hoverLift = this.hoverScale;
      const breathe = 1 + Math.sin(time * 2.0 + this.phase) * 0.018;
      const clawWiggle = this.clawWaveActive > 0 ? Math.sin(this.clawWaveActive * 24) * 0.16 : 0;

      if (this.isGardenEel && this.eelSprite) {
        const eelH = targetLogicalH * viewportScale;
        const eelScale = eelH / Math.max(1, texH);
        const burrowSandY = (this.burrowSandY != null) ? this.burrowSandY : this.y;
        const emerge = Math.max(0.0, Math.min(1.0, this.eelEmerge));
        const sway = Math.sin(time * 1.65 + this.phase) * 0.095 * emerge;
        this.container.position.set(this.x, burrowSandY);
        this.eelSprite.position.set(0, (1 - emerge) * eelH * 1.06 + 4 * viewportScale);
        this.eelSprite.scale.set(
          safeVisualFacing * eelScale * eatPop * hoverLift,
          eelScale * eatPop * hoverLift * breathe
        );
        this.eelSprite.rotation = sway + clawWiggle;
        this.eelSprite.alpha = isCrystal ? 0.82 : 1.0;
        if (this.eelMask) {
          const mw = Math.max(96, texW * eelScale * 1.8);
          const mh = eelH * 1.8;
          this.eelMask.clear();
          this.eelMask.beginFill(0xffffff, 1.0);
          this.eelMask.drawRect(-mw * 0.5, -mh, mw, mh + 6 * viewportScale);
          this.eelMask.endFill();
        }
      } else {
        const stroke = this.glideStroke || 0;
        const isFloatBob = Boolean(this.spec && this.spec.float_bob);
        const tpl = (this.spec && this.spec.body_template) || "";
        const strokeScaleX = isFloatBob
          ? (1 + stroke * 0.08)
          : (tpl === "fauna_turtle" ? (1 + stroke * 0.045) : (tpl === "fauna_manta" ? (1 + stroke * 0.035) : 1.0));
        const strokeScaleY = isFloatBob
          ? (1 - stroke * 0.055)
          : (tpl === "fauna_turtle" ? (1 - stroke * 0.04) : (tpl === "fauna_manta" ? (1 + stroke * 0.075) : 1.0));
        this.container.position.set(this.x, this.y - (this.hopHeight || 0));
        this.rope.scale.set(
          safeVisualFacing * flipX * eatPop * moteLift * hoverLift * strokeScaleX * sBase * normScale,
          flipY * eatPop * moteLift * hoverLift * breathe * strokeScaleY * sBase * normScale
        );
        const spinWiggle = this.spinTimer > 0 ? Math.sin(this.spinTimer * 26) * 0.24 : 0;
        const stepTilt = this.stepTilt || 0;
        this.rope.rotation = this.pitch * this.visualFacing * 0.68 + spinWiggle + clawWiggle + stepTilt * this.visualFacing;
      }

      // S-wave spine deformation using incremental phase integration (prevents high-time jitter)
      const targetSpeed = Math.min(2.0, Math.max(0.55, Math.hypot(this.vx, this.vy) / 68));
      this.smoothSpeed += (targetSpeed - this.smoothSpeed) * Math.min(1, 3.8 * dt);
      const wagMul = (this.swimProfile && this.swimProfile.wagMul) || 1.0;
      const ampMul = (this.swimProfile && this.swimProfile.ampMul) || 1.0;
      const pulseMul = this.tailPulseTimer > 0 ? 1.45 : 1.0;
      const wagFreq = (this.hungry ? 3.2 : 4.6 * this.smoothSpeed) * wagMul * (speedBoost || 1.0) * pulseMul;
      this.swimPhase = (this.swimPhase + dt * wagFreq) % (Math.PI * 2000);
      this.rope.autoUpdate = !skipSpineUpdate;
      if (!skipSpineUpdate) {
        if (!this.isGardenEel) {
          const halfW = texW * 0.5;
          const segs = this.points.length;
          const tpl = (this.spec && this.spec.body_template) || "";
          if (mp === "crab_walk") {
            // Hard rigid carapace: zero rubbery fish tail-wag
            for (let i = 0; i < segs; i++) {
              const u = i / (segs - 1);
              this.points[i].x = u * texW - halfW;
              this.points[i].y = 0;
            }
          } else if (mp === "shrimp_hop") {
            // Grounded shrimp stays crisp; gentle arch only during parabolic dart-hops
            const hopping = (this.hopProgress || 0) > 0;
            const archAmp = hopping ? texH * 0.055 * Math.sin(this.hopProgress * Math.PI) : 0;
            for (let i = 0; i < segs; i++) {
              const u = i / (segs - 1);
              this.points[i].x = u * texW - halfW;
              this.points[i].y = hopping ? Math.sin(u * Math.PI) * archAmp : 0;
            }
          } else if (tpl === "fauna_manta") {
            // Broad, serene wing-glide undulation synced to stroke-and-glide phase
            const glideWave = this.glidePhase || 0;
            const maxAmp = texH * 0.068 * ampMul;
            for (let i = 0; i < segs; i++) {
              const u = i / (segs - 1);
              this.points[i].x = u * texW - halfW;
              this.points[i].y = Math.sin(glideWave - (1 - u) * 1.9) * maxAmp * (0.28 + 0.72 * this.flexWeights[i]);
            }
          } else {
            const speedAmpMul = 0.78 + 0.22 * Math.min(1.6, this.smoothSpeed);
            const turtleRigid = tpl === "fauna_turtle" ? 0.14 : 1.0;
            const maxAmp = texH * (this.hungry ? 0.032 : 0.058) * speedAmpMul * ampMul * turtleRigid;
            for (let i = 0; i < segs; i++) {
              const u = i / (segs - 1); // 0 = tail, 1 = head
              const flexibility = this.flexWeights[i];
              const wave = Math.sin(this.swimPhase - (1 - u) * 2.8);
              this.points[i].x = u * texW - halfW;
              this.points[i].y = wave * maxAmp * flexibility;
            }
          }
        }
      }

      // Crown / Astral / Shiny / Crystal aura state positioned cleanly relative to rendered sprite height
      const baseAlpha = isDeepWhale ? 0.78 : (isCrystal ? 0.82 : 1.0);
      const targetTint = isDeepWhale
        ? (this.envTintHex || 0xd4e8f8)
        : isAstral
          ? (Math.sin(time * 2.8 + this.phase) > 0 ? 0xfff6d2 : 0xf2e4ff)
          : (isShiny && !isCrystal)
            ? (Math.sin(time * 3.8 + this.phase) > 0.35 ? 0xfff8dc : (moteGlow ? 0xfff4c8 : 0xffffff))
            : isCrystal
              ? (moteGlow ? 0xf2fcff : 0xdff8ff)
              : (moteGlow ? 0xfff2c2 : 0xffffff);
      this.rope.alpha = baseAlpha;
      this.rope.tint = targetTint;
      if (this.eelSprite) {
        this.eelSprite.tint = targetTint;
      }

      const eelHidden = this.isGardenEel && this.eelEmerge < 0.25;
      const showAura = !eelHidden && (isCrown || isShiny || isCrystal || moteGlow);
      this.crownSprite.visible = isCrown && !eelHidden;
      this.auraSprite.visible = showAura;
      if (showAura) {
        const desiredTex = isAstral
          ? sharedOverlays.astralAura
          : (isCrystal
            ? sharedOverlays.crystalAura
            : ((isShiny && !isCrown) || moteGlow ? sharedOverlays.shinyAura : sharedOverlays.aura));
        if (this.auraSprite.texture !== desiredTex) this.auraSprite.texture = desiredTex;
        const auraSize = this.baseWidth * sBase * ((isAstral ? 1.52 : (isCrown || isShiny || isCrystal ? 1.28 : 1.12)) + Math.sin(time * 2.8 + this.phase) * 0.09);
        this.auraSprite.width = auraSize;
        this.auraSprite.height = Math.max(auraSize * 0.85, renderedHalfH * (isAstral ? 2.8 : 2.4));
        if (this.isGardenEel) {
          this.auraSprite.position.set(0, -renderedHalfH * 1.1 * this.eelEmerge);
        } else {
          this.auraSprite.position.set(0, 0);
        }
        this.auraSprite.alpha = (isAstral
          ? 0.96
          : (isCrown ? 0.92 : (isShiny || isCrystal ? 0.65 : Math.min(0.68, (this.keystrokeFlash / 0.42) * 0.68)))) * (isDeepWhale ? 0.72 : 1.0);
      }
      if (isCrown && !eelHidden) {
        const crownKey = (this.qualityRevealed && this.quality) ? this.quality : "normal";
        const desiredCrown = sharedOverlays.getCrownTexture(crownKey);
        if (this.crownSprite.texture !== desiredCrown) this.crownSprite.texture = desiredCrown;
        if (this.isGardenEel) {
          this.crownSprite.position.set(
            Math.sin(time * 1.65 + this.phase) * 4 * viewportScale * this.eelEmerge,
            -targetLogicalH * viewportScale * this.eelEmerge - 2 * viewportScale
          );
        } else {
          const crownOffsetX = mp === "shrimp_hop" || mp === "crab_walk" ? 2 : 10;
          this.crownSprite.position.set(
            this.visualFacing * crownOffsetX * viewportScale,
            -renderedHalfH * 0.92 + Math.sin(time * 3.1 + this.phase) * 2
          );
        }
        const crownTargetH = (isAstral ? 28 : 24) * viewportScale * Math.min(1.32, 0.92 + qualityScale * 0.24) * (mp === "shrimp_hop" || mp === "crab_walk" ? 0.72 : 1.0);
        const cScale = crownTargetH / Math.max(16, desiredCrown.height || 36);
        this.crownSprite.scale.set(cScale);
      }

      const now = typeof nowSec === "number" ? nowSec : (Date.now() / 1000);
      const isFull = this.feedingCdUntil > now;
      this.satisfiedSprite.visible = isFull;
      if (isFull) {
        this.satisfiedSprite.position.set(0, -renderedHalfH - 12 * sBase + Math.sin(time * 3.4 + this.phase) * 3.5);
        this.satisfiedSprite.scale.set(0.6 * sBase);
      }

      this.hungrySprite.visible = this.hungry && !isFull;
      if (this.hungrySprite.visible) {
        this.hungrySprite.position.set(0, -renderedHalfH - 12 * sBase + Math.sin(time * 3.0 + this.phase) * 3);
        this.hungrySprite.scale.set(0.6 * sBase);
      }

      this.selectRing.visible = Boolean(this.isSelected);
      if (this.isSelected) {
        const ringSz = this.baseWidth * sBase * 1.18;
        this.selectRing.width = ringSz;
        this.selectRing.height = Math.max(ringSz * 0.8, renderedHalfH * 2.3);
        this.selectRing.rotation = time * 0.55;
      }
    }

    destroy() {
      this.container.destroy({ children: true, texture: false, baseTexture: false });
    }
  }

  function setCrownOverrideTexture(qualityKey, tex) {
    sharedOverlays.setCrownOverride(qualityKey, tex);
  }

  root.LuminaMesh = {
    MESH_SEGMENTS,
    SWIM_ARCHETYPES,
    QUALITY_SIZE_SCALE,
    CROWN_PALETTES,
    resolveSwimProfile,
    setCrownOverrideTexture,
    FishMeshEntity,
    createCausticsMesh,
    createCausticsFilter,
    createSoftGlowTexture
  };
})(typeof globalThis !== "undefined" ? globalThis : this);
