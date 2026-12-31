/* Lumina Wallpaper Tank v0.1 - God Rays, Bubbles, Shockwaves, Particles & Drops FX
 * Strictly zero shadowBlur and zero pure black: all glows are pre-baked radial textures.
 */
(function (root) {
  "use strict";

  function clamp(v, lo, hi) {
    return Math.max(lo, Math.min(hi, v));
  }

  function makeGodRayTexture() {
    const c = document.createElement("canvas");
    c.width = 160;
    c.height = 512;
    const ctx = c.getContext("2d");
    const g = ctx.createLinearGradient(0, 0, 0, 512);
    g.addColorStop(0, "rgba(246, 252, 224, 0.55)");
    g.addColorStop(0.5, "rgba(184, 240, 232, 0.22)");
    g.addColorStop(1, "rgba(160, 224, 236, 0)");

    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.moveTo(46, 0);
    ctx.lineTo(114, 0);
    ctx.lineTo(156, 512);
    ctx.lineTo(4, 512);
    ctx.closePath();
    ctx.fill();
    return PIXI.Texture.from(c);
  }

  function makeBubbleTexture(glow) {
    const c = document.createElement("canvas");
    c.width = 48;
    c.height = 48;
    const ctx = c.getContext("2d");
    const g = ctx.createRadialGradient(18, 17, 2, 24, 24, 21);
    g.addColorStop(0, "rgba(255, 255, 255, 0.34)");
    g.addColorStop(0.72, glow ? "rgba(160, 252, 238, 0.16)" : "rgba(188, 238, 250, 0.08)");
    g.addColorStop(1, glow ? "rgba(218, 255, 246, 0.78)" : "rgba(220, 248, 255, 0.62)");
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(24, 24, 20, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = glow ? "rgba(210, 255, 246, 0.75)" : "rgba(224, 248, 255, 0.55)";
    ctx.lineWidth = 1.6;
    ctx.stroke();

    ctx.fillStyle = "rgba(255, 255, 255, 0.85)";
    ctx.beginPath();
    ctx.ellipse(16, 15, 6, 3.2, -0.65, 0, Math.PI * 2);
    ctx.fill();
    return PIXI.Texture.from(c);
  }

  function makeStarTexture(tintHex) {
    const c = document.createElement("canvas");
    c.width = 36;
    c.height = 36;
    const ctx = c.getContext("2d");
    ctx.fillStyle = tintHex || "#FFF4C4";
    ctx.translate(18, 18);
    ctx.beginPath();
    for (let i = 0; i < 8; i++) {
      const r = i % 2 === 0 ? 15 : 4.5;
      const a = (i * Math.PI) / 4;
      if (i === 0) ctx.moveTo(Math.cos(a) * r, Math.sin(a) * r);
      else ctx.lineTo(Math.cos(a) * r, Math.sin(a) * r);
    }
    ctx.closePath();
    ctx.fill();
    return PIXI.Texture.from(c);
  }

  function makeFoodTexture(golden) {
    const c = document.createElement("canvas");
    c.width = 36;
    c.height = 36;
    const ctx = c.getContext("2d");
    const halo = ctx.createRadialGradient(18, 18, 2, 18, 18, 17);
    halo.addColorStop(0, golden ? "rgba(255, 242, 156, 0.9)" : "rgba(255, 214, 156, 0.65)");
    halo.addColorStop(1, "rgba(255, 214, 156, 0)");
    ctx.fillStyle = halo;
    ctx.fillRect(0, 0, 36, 36);

    const g = ctx.createRadialGradient(15, 14, 1.5, 18, 18, 9);
    if (golden) {
      g.addColorStop(0, "#FFFCE4");
      g.addColorStop(0.5, "#FFD65E");
      g.addColorStop(1, "#C47824");
    } else {
      g.addColorStop(0, "#FFF0D6");
      g.addColorStop(0.5, "#ECA052");
      g.addColorStop(1, "#9E562A");
    }
    ctx.fillStyle = g;
    ctx.strokeStyle = "#6E3A1E";
    ctx.lineWidth = 1.4;
    ctx.beginPath();
    ctx.arc(18, 18, 8.2, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = "rgba(255, 255, 255, 0.8)";
    ctx.beginPath();
    ctx.ellipse(15.2, 14.5, 2.8, 1.7, -0.5, 0, Math.PI * 2);
    ctx.fill();
    return PIXI.Texture.from(c);
  }

  function makePearlTexture(isStar) {
    const c = document.createElement("canvas");
    c.width = 56;
    c.height = 56;
    const ctx = c.getContext("2d");
    const halo = ctx.createRadialGradient(28, 28, 5, 28, 28, 27);
    if (isStar) {
      halo.addColorStop(0, "rgba(255, 236, 150, 0.78)");
      halo.addColorStop(0.6, "rgba(182, 240, 255, 0.25)");
    } else {
      halo.addColorStop(0, "rgba(244, 250, 255, 0.62)");
    }
    halo.addColorStop(1, "rgba(244, 250, 255, 0)");
    ctx.fillStyle = halo;
    ctx.fillRect(0, 0, 56, 56);

    const g = ctx.createRadialGradient(23, 22, 2, 28, 28, 13.5);
    if (isStar) {
      g.addColorStop(0, "#FFFDF0");
      g.addColorStop(0.45, "#FFE694");
      g.addColorStop(0.85, "#E8A63C");
      g.addColorStop(1, "#A66A22");
    } else {
      g.addColorStop(0, "#FFFFFF");
      g.addColorStop(0.5, "#F2F4F8");
      g.addColorStop(0.85, "#CBD6E4");
      g.addColorStop(1, "#8A9EB4");
    }
    ctx.fillStyle = g;
    ctx.strokeStyle = isStar ? "#8A561E" : "#64768C";
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    ctx.arc(28, 28, 12.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = "rgba(255, 255, 255, 0.92)";
    ctx.beginPath();
    ctx.ellipse(23.5, 22.5, 4.6, 2.7, -0.5, 0, Math.PI * 2);
    ctx.fill();
    return PIXI.Texture.from(c);
  }

  function makeShockwaveTexture() {
    const c = document.createElement("canvas");
    c.width = 160;
    c.height = 160;
    const ctx = c.getContext("2d");
    const g = ctx.createRadialGradient(80, 80, 52, 80, 80, 76);
    g.addColorStop(0, "rgba(255, 232, 148, 0)");
    g.addColorStop(0.65, "rgba(255, 232, 148, 0.85)");
    g.addColorStop(1, "rgba(255, 232, 148, 0)");
    ctx.strokeStyle = g;
    ctx.lineWidth = 14;
    ctx.beginPath();
    ctx.arc(80, 80, 66, 0, Math.PI * 2);
    ctx.stroke();
    return PIXI.Texture.from(c);
  }

  function makeMossCornerTexture() {
    const c = document.createElement("canvas");
    c.width = 240;
    c.height = 240;
    const ctx = c.getContext("2d");
    const blobs = [
      [34, 34, 58],
      [88, 22, 42],
      [26, 94, 46],
      [62, 68, 38],
      [126, 16, 28],
      [18, 146, 30]
    ];
    for (const [bx, by, br] of blobs) {
      const g = ctx.createRadialGradient(bx, by, 4, bx, by, br);
      g.addColorStop(0, "rgba(116, 186, 118, 0.72)");
      g.addColorStop(0.55, "rgba(68, 134, 92, 0.42)");
      g.addColorStop(1, "rgba(44, 96, 72, 0)");
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(bx, by, br, 0, Math.PI * 2);
      ctx.fill();
    }
    return PIXI.Texture.from(c);
  }

  function makePetalTexture(fillHex, edgeHex) {
    const c = document.createElement("canvas");
    c.width = 28;
    c.height = 28;
    const ctx = c.getContext("2d");
    ctx.fillStyle = fillHex || "#FFD0E2";
    ctx.strokeStyle = edgeHex || "#D488A6";
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.moveTo(14, 3);
    ctx.bezierCurveTo(24, 6, 25, 20, 14, 25);
    ctx.bezierCurveTo(3, 20, 4, 6, 14, 3);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();
    return PIXI.Texture.from(c);
  }

  function makeSnowflakeTexture() {
    const c = document.createElement("canvas");
    c.width = 24;
    c.height = 24;
    const ctx = c.getContext("2d");
    const g = ctx.createRadialGradient(12, 12, 1, 12, 12, 10);
    g.addColorStop(0, "rgba(248, 252, 255, 0.95)");
    g.addColorStop(0.55, "rgba(206, 238, 255, 0.5)");
    g.addColorStop(1, "rgba(206, 238, 255, 0)");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 24, 24);
    return PIXI.Texture.from(c);
  }

  function makeDaylightOverlayTexture() {
    const c = document.createElement("canvas");
    c.width = 8;
    c.height = 8;
    const ctx = c.getContext("2d");
    ctx.fillStyle = "#FFFFFF";
    ctx.fillRect(0, 0, 8, 8);
    return PIXI.Texture.from(c);
  }

  function makeEnergyOrbTexture(gold) {
    const c = document.createElement("canvas");
    c.width = 64;
    c.height = 64;
    const ctx = c.getContext("2d");
    const outer = ctx.createRadialGradient(32, 32, 3, 32, 32, 31);
    if (gold) {
      outer.addColorStop(0.0, "rgba(255, 254, 240, 1.0)");
      outer.addColorStop(0.24, "rgba(255, 232, 122, 0.94)");
      outer.addColorStop(0.54, "rgba(255, 194, 72, 0.42)");
      outer.addColorStop(1.0, "rgba(255, 186, 68, 0.0)");
    } else {
      outer.addColorStop(0.0, "rgba(248, 255, 254, 1.0)");
      outer.addColorStop(0.24, "rgba(124, 248, 240, 0.94)");
      outer.addColorStop(0.54, "rgba(62, 214, 238, 0.42)");
      outer.addColorStop(1.0, "rgba(56, 198, 232, 0.0)");
    }
    ctx.fillStyle = outer;
    ctx.fillRect(0, 0, 64, 64);

    ctx.fillStyle = "rgba(255, 255, 255, 0.92)";
    ctx.beginPath();
    ctx.arc(32, 32, 7.5, 0, Math.PI * 2);
    ctx.fill();
    return PIXI.Texture.from(c);
  }

  function makeFireworkPetalTexture() {
    const c = document.createElement("canvas");
    c.width = 48;
    c.height = 18;
    const ctx = c.getContext("2d");
    const g = ctx.createLinearGradient(0, 9, 48, 9);
    g.addColorStop(0.0, "rgba(255, 255, 255, 0.0)");
    g.addColorStop(0.32, "rgba(255, 252, 240, 0.65)");
    g.addColorStop(0.76, "rgba(255, 255, 255, 0.96)");
    g.addColorStop(1.0, "rgba(255, 255, 255, 0.0)");
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.moveTo(2, 9);
    ctx.quadraticCurveTo(22, 1.5, 42, 6);
    ctx.quadraticCurveTo(47, 9, 42, 12);
    ctx.quadraticCurveTo(22, 16.5, 2, 9);
    ctx.closePath();
    ctx.fill();

    ctx.fillStyle = "rgba(255, 255, 255, 0.95)";
    ctx.beginPath();
    ctx.ellipse(34, 9, 8.5, 3.2, 0, 0, Math.PI * 2);
    ctx.fill();
    return PIXI.Texture.from(c);
  }

  function makeFeverShellTexture() {
    const c = document.createElement("canvas");
    c.width = 44;
    c.height = 44;
    const ctx = c.getContext("2d");
    const g = ctx.createRadialGradient(18, 16, 3, 22, 24, 20);
    g.addColorStop(0.0, "#FFF6E6");
    g.addColorStop(0.48, "#FFC2A2");
    g.addColorStop(1.0, "#E47E68");
    ctx.fillStyle = g;
    ctx.strokeStyle = "#8C4234";
    ctx.lineWidth = 2.0;
    ctx.lineJoin = "round";
    ctx.beginPath();
    ctx.moveTo(22, 37);
    ctx.lineTo(15, 33);
    ctx.bezierCurveTo(6, 26, 6, 12, 14, 9);
    ctx.quadraticCurveTo(22, 6, 30, 9);
    ctx.bezierCurveTo(38, 12, 38, 26, 29, 33);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    ctx.strokeStyle = "rgba(176, 86, 68, 0.55)";
    ctx.lineWidth = 1.4;
    for (const tx of [14, 18, 22, 26, 30]) {
      ctx.beginPath();
      ctx.moveTo(22, 35);
      ctx.quadraticCurveTo((22 + tx) * 0.5, 22, tx, 11);
      ctx.stroke();
    }
    ctx.fillStyle = "rgba(255, 255, 255, 0.72)";
    ctx.beginPath();
    ctx.ellipse(17, 15, 4.5, 2.2, -0.4, 0, Math.PI * 2);
    ctx.fill();
    return PIXI.Texture.from(c);
  }

  function makeFeverKelpTexture() {
    const c = document.createElement("canvas");
    c.width = 44;
    c.height = 44;
    const ctx = c.getContext("2d");
    const g = ctx.createLinearGradient(10, 38, 34, 6);
    g.addColorStop(0.0, "#2E8C6C");
    g.addColorStop(0.55, "#5CE0A4");
    g.addColorStop(1.0, "#C4F8BE");
    ctx.fillStyle = g;
    ctx.strokeStyle = "#1E5C48";
    ctx.lineWidth = 2.0;
    ctx.lineJoin = "round";
    ctx.beginPath();
    ctx.moveTo(20, 38);
    ctx.bezierCurveTo(9, 28, 10, 14, 24, 6);
    ctx.bezierCurveTo(34, 12, 33, 28, 22, 38);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    ctx.strokeStyle = "rgba(232, 255, 224, 0.68)";
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(21, 35);
    ctx.bezierCurveTo(18, 25, 20, 16, 23, 9);
    ctx.stroke();
    return PIXI.Texture.from(c);
  }

  function makeFeverStarfishTexture() {
    const c = document.createElement("canvas");
    c.width = 44;
    c.height = 44;
    const ctx = c.getContext("2d");
    ctx.translate(22, 22);
    const g = ctx.createRadialGradient(-2, -3, 2, 0, 0, 18);
    g.addColorStop(0.0, "#FFF2BA");
    g.addColorStop(0.45, "#FFA44E");
    g.addColorStop(1.0, "#E45D54");
    ctx.fillStyle = g;
    ctx.strokeStyle = "#8C3028";
    ctx.lineWidth = 2.0;
    ctx.lineJoin = "round";
    ctx.beginPath();
    for (let i = 0; i < 10; i++) {
      const r = i % 2 === 0 ? 17 : 7.5;
      const a = (i * Math.PI) / 5 - Math.PI / 2;
      if (i === 0) ctx.moveTo(Math.cos(a) * r, Math.sin(a) * r);
      else ctx.lineTo(Math.cos(a) * r, Math.sin(a) * r);
    }
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = "rgba(255, 252, 228, 0.85)";
    ctx.beginPath();
    ctx.arc(0, 0, 2.8, 0, Math.PI * 2);
    ctx.fill();
    return PIXI.Texture.from(c);
  }

  function makeBubbleRingTexture() {
    const c = document.createElement("canvas");
    c.width = 96;
    c.height = 96;
    const ctx = c.getContext("2d");
    const g = ctx.createRadialGradient(48, 48, 22, 48, 48, 44);
    g.addColorStop(0.0, "rgba(220, 248, 255, 0)");
    g.addColorStop(0.55, "rgba(210, 246, 255, 0.25)");
    g.addColorStop(0.76, "rgba(242, 254, 255, 0.86)");
    g.addColorStop(0.88, "rgba(168, 234, 250, 0.42)");
    g.addColorStop(1.0, "rgba(168, 234, 250, 0)");
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(48, 48, 46, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "rgba(255, 255, 255, 0.78)";
    ctx.lineWidth = 3.0;
    ctx.beginPath();
    ctx.arc(48, 48, 33, -2.55, -1.05);
    ctx.stroke();
    return PIXI.Texture.from(c);
  }

  class EffectsSystem {
    constructor(width, height) {
      this.width = width || 1920;
      this.height = height || 1080;
      this.monitors = [];
      this.primaryRect = { left: 0, top: 0, width: this.width, height: this.height };

      this.texRay = makeGodRayTexture();
      this.texBubble = makeBubbleTexture(false);
      this.texGlowBubble = makeBubbleTexture(true);
      this.texBubbleRing = makeBubbleRingTexture();
      this.texStarGold = makeStarTexture("#FFE88A");
      this.texStarAqua = makeStarTexture("#A4F8F2");
      this.texFood = makeFoodTexture(false);
      this.texFoodGold = makeFoodTexture(true);
      this.texPearl = makePearlTexture(false);
      this.texPearlStar = makePearlTexture(true);
      this.texShockwave = makeShockwaveTexture();
      this.texMoss = makeMossCornerTexture();
      this.texSakura = makePetalTexture("#FFD2E4", "#CF88A6");
      this.texMaple = makePetalTexture("#F4A460", "#B45E32");
      this.texSnow = makeSnowflakeTexture();
      this.texDaylight = makeDaylightOverlayTexture();
      this.texEnergyOrbAqua = makeEnergyOrbTexture(false);
      this.texEnergyOrbGold = makeEnergyOrbTexture(true);
      this.texFireworkPetal = makeFireworkPetalTexture();
      this.texFeverShell = makeFeverShellTexture();
      this.texFeverKelp = makeFeverKelpTexture();
      this.texFeverStarfish = makeFeverStarfishTexture();

      this.daylightLayer = new PIXI.Container();
      this.daylightLayer.eventMode = "none";
      this.daylightSprite = new PIXI.Sprite(this.texDaylight);
      this.daylightSprite.width = this.width;
      this.daylightSprite.height = this.height;
      this.daylightSprite.alpha = 0;
      this.daylightLayer.addChild(this.daylightSprite);

      this.rayLayer = new PIXI.Container();
      this.surfaceGfx = new PIXI.Graphics();
      this.surfaceGfx.eventMode = "none";
      this.rayLayer.addChild(this.surfaceGfx);
      this.feverRainLayer = new PIXI.Container();
      this.feverRainLayer.eventMode = "none";
      this.fxLayer = new PIXI.Container();
      this.bubbleLayer = new PIXI.Container();
      this.algaeLayer = new PIXI.Container();
      this.seasonLayer = new PIXI.Container();
      this.seasonLayer.eventMode = "none";

      this.rays = [];
      this.motes = [];
      this.bubbles = [];
      this.bubbleRings = [];
      this.planktonMotes = [];
      this.particles = [];
      this.shockwaves = [];
      this.floatingTexts = [];
      this.mossCorners = [];
      this.seasonItems = [];
      this.feverRainItems = [];
      this.feverBountyTimer = 0.0;
      this.seasonSpawnTimer = 0.8;
      this.feverRainTimer = 0.25;
      this.daylightMode = "auto";
      this.seasonMode = "auto";
      this.activeTankId = "tank01_reef";
      this.lowPowerMode = false;
      this.ambientTimer = 0.6;
      this.chargeGfx = new PIXI.Graphics();
      this._lastChargeKey = "";
      this.fxLayer.addChild(this.chargeGfx);

      this._initRays();
      this._initMotes();
      this._initMossCorners();
    }

    _getCaps() {
      const ultraWide = (this.width / Math.max(1, this.height)) > 2.2;
      if (this.lowPowerMode) {
        return {
          maxParticles: 72,
          maxShockwaves: 12,
          maxFloatingTexts: 12,
          maxBubbles: ultraWide ? 52 : 36,
          maxSeasonItems: ultraWide ? 12 : 8
        };
      }
      return {
        maxParticles: 180,
        maxShockwaves: 24,
        maxFloatingTexts: 24,
        maxBubbles: ultraWide ? 120 : 84,
        maxSeasonItems: ultraWide ? 32 : 20
      };
    }

    setLowPowerMode(enabled) {
      this.lowPowerMode = Boolean(enabled);
      const caps = this._getCaps();
      for (let i = 0; i < this.motes.length; i++) {
        const m = this.motes[i];
        if (m && m.sprite) m.sprite.visible = !this.lowPowerMode || (i % 3 === 0);
      }
      while (this.bubbles.length > caps.maxBubbles) {
        const old = this.bubbles.shift();
        if (old && old.sprite) {
          this.bubbleLayer.removeChild(old.sprite);
          old.sprite.destroy();
        }
      }
      while (this.seasonItems.length > caps.maxSeasonItems) {
        const old = this.seasonItems.shift();
        if (old && old.sprite) {
          this.seasonLayer.removeChild(old.sprite);
          old.sprite.destroy();
        }
      }
      while (this.particles.length > caps.maxParticles) {
        const old = this.particles.shift();
        if (old && old.sprite) {
          this.fxLayer.removeChild(old.sprite);
          old.sprite.destroy();
        }
      }
      while (this.shockwaves.length > caps.maxShockwaves) {
        const old = this.shockwaves.shift();
        if (old && old.sprite) {
          this.fxLayer.removeChild(old.sprite);
          old.sprite.destroy();
        }
      }
      while (this.floatingTexts.length > caps.maxFloatingTexts) {
        const old = this.floatingTexts.shift();
        if (old && old.sprite) {
          this.fxLayer.removeChild(old.sprite);
          old.sprite.destroy();
        }
      }
    }

    setEnvironment(daylightMode, seasonMode, activeTankId) {
      if (daylightMode) this.daylightMode = daylightMode;
      if (seasonMode) this.seasonMode = seasonMode;
      if (activeTankId) this.activeTankId = activeTankId;
    }

    _resolveEffectiveSeason() {
      if (this.activeTankId === "tank04_sakura") return "spring";
      if (this.seasonMode && this.seasonMode !== "auto") return this.seasonMode;
      const month = new Date().getMonth() + 1;
      if (month >= 3 && month <= 5) return "spring";
      if (month >= 6 && month <= 8) return "summer";
      if (month >= 9 && month <= 11) return "autumn";
      return "winter";
    }

    _resolveDaylightState() {
      let hour = new Date().getHours();
      if (this.daylightMode === "day") hour = 12;
      else if (this.daylightMode === "night") hour = 23;
      if (hour >= 5 && hour < 7) return { tint: 0xffd0a8, alpha: 0.12, nightFactor: 0.35 };
      if (hour >= 7 && hour < 17) return { tint: 0xeefcf8, alpha: 0.0, nightFactor: 0.0 };
      if (hour >= 17 && hour < 19) return { tint: 0xf4a878, alpha: 0.14, nightFactor: 0.4 };
      return { tint: 0x162b58, alpha: 0.24, nightFactor: 1.0 };
    }

    spawnPulseRing(x, y, colorHex) {
      this.spawnShockwave(x, y, colorHex || 0x8ef4ff, 0.72, 3.2);
    }

    spawnCornerStreams(colorHex) {
      const col = colorHex || 0x9ef8ec;
      const pts = [
        [24, 24],
        [this.width - 24, 24],
        [24, this.height - 24],
        [this.width - 24, this.height - 24]
      ];
      for (const [cx, cy] of pts) {
        this.spawnShockwave(cx, cy, col, 0.65, 2.1);
      }
    }

    spawnSetSynergyCelebration(sets) {
      const palette = {
        reef_harmony: 0xffe48a,
        abyss_glow: 0x84f0ff,
        atlantis_ruins: 0x7ef2c8,
        sakura_garden: 0xffc0da,
        nebula_void: 0xc8a4ff
      };
      for (const sid of sets || []) {
        const col = palette[sid] || 0xffe48a;
        this.spawnShockwave(this.width * 0.5, this.height * 0.45, col, 1.15, 5.2);
        this.spawnBurst(this.width * 0.5, this.height * 0.42, 12, true);
      }
    }

    _initMossCorners() {
      this.algaeLayer.removeChildren();
      this.mossCorners = [];
      let lx = 0;
      let lyTop = 0;
      let lyBot = this.height;
      let rx = this.width;
      let ryTop = 0;
      let ryBot = this.height;
      if (Array.isArray(this.monitors) && this.monitors.length > 0) {
        const sorted = this.monitors.slice().sort((a, b) => a.left - b.left);
        const first = sorted[0];
        const last = sorted[sorted.length - 1];
        lx = Number(first.left || 0);
        lyTop = Number(first.top || 0);
        lyBot = Number(typeof first.bottom === "number" ? first.bottom : (lyTop + (first.height || this.height)));
        rx = Number(typeof last.right === "number" ? last.right : ((last.left || 0) + (last.width || this.width)));
        ryTop = Number(last.top || 0);
        ryBot = Number(typeof last.bottom === "number" ? last.bottom : (ryTop + (last.height || this.height)));
      }
      const defs = [
        { x: lx, y: lyTop, sx: 1, sy: 1 },
        { x: rx, y: ryTop, sx: -1, sy: 1 },
        { x: lx, y: lyBot, sx: 1, sy: -1 },
        { x: rx, y: ryBot, sx: -1, sy: -1 }
      ];
      for (const d of defs) {
        const sp = new PIXI.Sprite(this.texMoss);
        sp.position.set(d.x, d.y);
        sp.scale.set(d.sx, d.sy);
        sp.alpha = 0;
        this.algaeLayer.addChild(sp);
        this.mossCorners.push({ sprite: sp, def: d });
      }
    }

    _initRays() {
      this.rayLayer.removeChildren();
      if (this.surfaceGfx) {
        this.rayLayer.addChild(this.surfaceGfx);
      }
      this.rays = [];
      const ultraWide = (this.width / Math.max(1, this.height)) > 2.2;
      const defs = ultraWide
        ? [
            { xn: 0.04, w: 0.085, rot: -0.2, sp: 0.24, ph: 0.3, mul: 0.78 },
            { xn: 0.13, w: 0.1, rot: -0.17, sp: 0.29, ph: 1.4, mul: 0.96 },
            { xn: 0.23, w: 0.095, rot: -0.15, sp: 0.25, ph: 2.5, mul: 0.88 },
            { xn: 0.33, w: 0.115, rot: -0.13, sp: 0.31, ph: 0.9, mul: 1.08 },
            { xn: 0.43, w: 0.098, rot: -0.11, sp: 0.27, ph: 3.6, mul: 0.92 },
            { xn: 0.53, w: 0.105, rot: -0.09, sp: 0.33, ph: 1.9, mul: 0.98 },
            { xn: 0.62, w: 0.095, rot: -0.08, sp: 0.24, ph: 4.5, mul: 0.86 },
            { xn: 0.71, w: 0.11, rot: -0.06, sp: 0.3, ph: 2.8, mul: 1.0 },
            { xn: 0.8, w: 0.095, rot: -0.05, sp: 0.26, ph: 0.6, mul: 0.9 },
            { xn: 0.89, w: 0.105, rot: -0.04, sp: 0.32, ph: 3.9, mul: 0.94 },
            { xn: 0.97, w: 0.085, rot: -0.03, sp: 0.28, ph: 5.1, mul: 0.74 }
          ]
        : [
            { xn: 0.08, w: 0.14, rot: -0.22, sp: 0.25, ph: 0.4, mul: 0.8 },
            { xn: 0.21, w: 0.17, rot: -0.18, sp: 0.31, ph: 1.5, mul: 1.0 },
            { xn: 0.35, w: 0.15, rot: -0.15, sp: 0.23, ph: 2.7, mul: 0.9 },
            { xn: 0.5, w: 0.21, rot: -0.12, sp: 0.29, ph: 0.9, mul: 1.15 },
            { xn: 0.64, w: 0.16, rot: -0.1, sp: 0.33, ph: 3.9, mul: 0.92 },
            { xn: 0.78, w: 0.18, rot: -0.07, sp: 0.26, ph: 2.1, mul: 0.96 },
            { xn: 0.92, w: 0.14, rot: -0.05, sp: 0.3, ph: 5.0, mul: 0.75 }
          ];
      for (const d of defs) {
        const sp = new PIXI.Sprite(this.texRay);
        sp.anchor.set(0.5, 0);
        sp.blendMode = PIXI.BLEND_MODES.ADD;
        const rayX = d.xn * this.width;
        const bounds = (root.LuminaAquascape && root.LuminaAquascape.getLocalBounds)
          ? root.LuminaAquascape.getLocalBounds(rayX, this.width, this.height, this.monitors)
          : { top: 0, bottom: this.height };
        const localH = Math.max(120, bounds.bottom - bounds.top);
        sp.position.set(rayX, bounds.top - 24);
        sp.width = d.w * this.width;
        sp.height = localH * 0.96;
        sp.rotation = d.rot;
        this.rayLayer.addChild(sp);
        this.rays.push({ sprite: sp, def: d });
      }
    }

    _initMotes() {
      for (const m of this.motes) {
        this.fxLayer.removeChild(m.sprite);
        m.sprite.destroy();
      }
      this.motes = [];
      const count = (this.width / Math.max(1, this.height)) > 2.2 ? 56 : 36;
      for (let i = 0; i < count; i++) {
        const sp = new PIXI.Sprite(i % 2 === 0 ? this.texStarAqua : this.texStarGold);
        sp.anchor.set(0.5);
        sp.blendMode = PIXI.BLEND_MODES.ADD;
        const size = 4 + (i % 4) * 2.1;
        sp.width = size;
        sp.height = size;
        sp.alpha = 0.22;
        sp.visible = !this.lowPowerMode || (i % 3 === 0);
        this.fxLayer.addChild(sp);
        this.motes.push({
          sprite: sp,
          xn: ((i * 37.3 + 11) % 100) / 100,
          y: Math.random() * this.height * 0.85,
          speed: 14 + (i % 4) * 5,
          drift: 16 + (i % 5) * 4,
          phase: i * 1.13
        });
      }
    }

    setLayout(monitors, primaryRect) {
      this.monitors = Array.isArray(monitors) ? monitors : [];
      this.primaryRect = primaryRect || { left: 0, top: 0, width: this.width, height: this.height };
      this._initRays();
      this._initMotes();
      this._initMossCorners();
    }

    resize(w, h) {
      const prevRatio = this.width / Math.max(1, this.height);
      this.width = w;
      this.height = h;
      const nextRatio = w / Math.max(1, h);
      if ((prevRatio > 2.2) !== (nextRatio > 2.2)) {
        this._initRays();
        this._initMotes();
      } else {
        for (const r of this.rays) {
          r.sprite.position.x = r.def.xn * w;
          r.sprite.width = r.def.w * w;
          r.sprite.height = h * 0.96;
        }
      }
      if (this.mossCorners.length === 4) {
        this.mossCorners[0].sprite.position.set(0, 0);
        this.mossCorners[1].sprite.position.set(w, 0);
        this.mossCorners[2].sprite.position.set(0, h);
        this.mossCorners[3].sprite.position.set(w, h);
      }
      if (this.daylightSprite) {
        this.daylightSprite.width = w;
        this.daylightSprite.height = h;
      }
    }

    spawnBubble(x, y, glow, scaleMul) {
      const caps = this._getCaps();
      if (this.bubbles.length >= caps.maxBubbles) return;
      const sp = new PIXI.Sprite(glow ? this.texGlowBubble : this.texBubble);
      sp.anchor.set(0.5);
      const sm = scaleMul || 1.0;
      const size = (glow ? 9 + Math.random() * 10 : 8 + Math.random() * 12) * sm;
      sp.width = size;
      sp.height = size;
      sp.alpha = 0.0;
      sp.position.set(x, y);
      this.bubbleLayer.addChild(sp);
      const baseSpd = glow ? 86 + Math.random() * 52 : 58 + Math.random() * 44;
      this.bubbles.push({
        sprite: sp,
        baseX: x,
        x,
        y,
        speed: baseSpd,
        maxSpeed: baseSpd + 42,
        wobbleAmp: 9 + Math.random() * 14,
        wobbleFreq: 2.2 + Math.random() * 1.6,
        phase: Math.random() * Math.PI * 2,
        age: 0,
        targetAlpha: glow ? 0.9 : 0.64,
        baseSize: size
      });
    }

    spawnSplash(x, y, golden) {
      this.spawnShockwave(x, y, golden ? 0xffe88a : 0xb8f4ff, 0.42, 0.9);
      const n = golden ? 3 : 2;
      for (let i = 0; i < n; i++) {
        this.spawnBubble(x + (Math.random() - 0.5) * 18, y + Math.random() * 8, Boolean(golden), 0.68);
      }
    }

    spawnBubbleRing(x, y) {
      if (!this.bubbleLayer || !this.texBubbleRing) return;
      if (this.bubbleRings.length >= (this.lowPowerMode ? 4 : 10)) return;
      const sp = new PIXI.Sprite(this.texBubbleRing);
      sp.anchor.set(0.5);
      sp.position.set(x, y);
      sp.scale.set(0.35, 0.22);
      sp.alpha = 0.0;
      this.bubbleLayer.addChild(sp);
      this.bubbleRings.push({
        sprite: sp,
        baseX: x,
        y,
        vy: 36 + Math.random() * 14,
        swayAmp: 12 + Math.random() * 8,
        phase: Math.random() * Math.PI * 2,
        rotSpd: (Math.random() < 0.5 ? -1 : 1) * (0.45 + Math.random() * 0.35),
        age: 0,
        life: 5.4 + Math.random() * 1.4
      });
    }

    spawnPlanktonMote(x, y, tintHex) {
      if (!this.fxLayer || !this.texStarAqua) return;
      const cap = this.lowPowerMode ? 18 : 48;
      if (this.planktonMotes.length >= cap) return;
      const sp = new PIXI.Sprite(this.texStarAqua);
      sp.anchor.set(0.5);
      sp.blendMode = PIXI.BLEND_MODES.ADD;
      const sz = 5 + Math.random() * 8;
      sp.width = sz;
      sp.height = sz;
      sp.alpha = 0.0;
      if (typeof tintHex === "number") sp.tint = tintHex;
      sp.position.set(x, y);
      this.fxLayer.addChild(sp);
      this.planktonMotes.push({
        sprite: sp,
        vx: (Math.random() - 0.5) * 14,
        vy: -8 - Math.random() * 14,
        baseSize: sz,
        phase: Math.random() * Math.PI * 2,
        age: 0,
        life: 2.8 + Math.random() * 2.0
      });
    }

    spawnBurst(x, y, count, gold) {
      const caps = this._getCaps();
      const targetCount = this.lowPowerMode ? Math.max(2, Math.ceil(count * 0.5)) : count;
      while (this.particles.length + targetCount > caps.maxParticles && this.particles.length > 0) {
        const old = this.particles.shift();
        if (old && old.sprite) {
          this.fxLayer.removeChild(old.sprite);
          old.sprite.destroy();
        }
      }
      for (let i = 0; i < targetCount; i++) {
        if (this.particles.length >= caps.maxParticles) break;
        const sp = new PIXI.Sprite(i % 2 === 0 || gold ? this.texStarGold : this.texStarAqua);
        sp.anchor.set(0.5);
        sp.blendMode = PIXI.BLEND_MODES.ADD;
        const size = 9 + Math.random() * 12;
        sp.width = size;
        sp.height = size;
        sp.position.set(x, y);
        this.fxLayer.addChild(sp);
        const ang = (Math.PI * 2 * i) / count + (Math.random() - 0.5) * 0.35;
        const spd = 55 + Math.random() * 125;
        this.particles.push({
          sprite: sp,
          vx: Math.cos(ang) * spd,
          vy: Math.sin(ang) * spd - 20,
          age: 0,
          life: 0.55 + Math.random() * 0.45,
          baseSize: size
        });
      }
    }

    spawnShockwave(x, y, colorHex, lifeSec, maxScale) {
      const caps = this._getCaps();
      while (this.shockwaves.length >= caps.maxShockwaves && this.shockwaves.length > 0) {
        const old = this.shockwaves.shift();
        if (old && old.sprite) {
          this.fxLayer.removeChild(old.sprite);
          old.sprite.destroy();
        }
      }
      const sp = new PIXI.Sprite(this.texShockwave);
      sp.anchor.set(0.5);
      sp.blendMode = PIXI.BLEND_MODES.ADD;
      sp.tint = colorHex || 0xffe88a;
      sp.position.set(x, y);
      sp.scale.set(0.2);
      sp.alpha = 0.85;
      this.fxLayer.addChild(sp);
      this.shockwaves.push({
        sprite: sp,
        age: 0,
        life: lifeSec || 0.85,
        maxScale: maxScale || 4.6
      });
    }

    spawnWaterRipple(x, y) {
      if (!this.fxLayer || this.fxLayer.destroyed) return;
      this.spawnShockwave(x, y, 0xb8f6f4, 0.55, 1.7);
      setTimeout(() => {
        if (!this.fxLayer || this.fxLayer.destroyed) return;
        this.spawnShockwave(x, y, 0xe0fcfc, 0.62, 2.3);
      }, 110);
    }

    _spawnFireworkBloom(x, y, petalCount, sparkCount, bubbleCount, palette, baseSpeed, lifeBase) {
      if (!this.fxLayer || this.fxLayer.destroyed) return;
      const caps = this._getCaps();
      const scaleFac = this.lowPowerMode ? 0.5 : 1.0;
      const pCount = Math.max(6, Math.round(petalCount * scaleFac));
      const sCount = Math.max(3, Math.round(sparkCount * scaleFac));
      const bCount = Math.max(2, Math.round(bubbleCount * scaleFac));
      const totalNew = pCount + sCount;
      while (this.particles.length + totalNew > caps.maxParticles && this.particles.length > 0) {
        const old = this.particles.shift();
        if (old && old.sprite) {
          this.fxLayer.removeChild(old.sprite);
          old.sprite.destroy();
        }
      }

      for (let i = 0; i < pCount; i++) {
        if (this.particles.length >= caps.maxParticles) break;
        const sp = new PIXI.Sprite(this.texFireworkPetal);
        sp.anchor.set(0.75, 0.5);
        sp.blendMode = PIXI.BLEND_MODES.ADD;
        const ang = (Math.PI * 2 * i) / pCount + (Math.random() - 0.5) * 0.16;
        const spd = baseSpeed * (0.72 + Math.random() * 0.56);
        const w = 26 + Math.random() * 20;
        const h = 10 + Math.random() * 6;
        sp.tint = palette[i % palette.length];
        sp.width = w;
        sp.height = h;
        sp.position.set(x, y);
        sp.rotation = ang;
        this.fxLayer.addChild(sp);
        this.particles.push({
          sprite: sp,
          vx: Math.cos(ang) * spd,
          vy: Math.sin(ang) * spd,
          drag: 0.90,
          gravity: -18,
          orientToVel: true,
          scaleStretch: true,
          baseW: w,
          baseH: h,
          age: 0,
          life: lifeBase + Math.random() * 0.42,
          baseSize: w
        });
      }

      for (let i = 0; i < sCount; i++) {
        if (this.particles.length >= caps.maxParticles) break;
        const sp = new PIXI.Sprite(i % 2 === 0 ? this.texStarGold : this.texStarAqua);
        sp.anchor.set(0.5);
        sp.blendMode = PIXI.BLEND_MODES.ADD;
        sp.tint = palette[(i + 1) % palette.length];
        const sz = 11 + Math.random() * 14;
        sp.width = sz;
        sp.height = sz;
        sp.position.set(x, y);
        this.fxLayer.addChild(sp);
        const ang = Math.random() * Math.PI * 2;
        const spd = baseSpeed * (0.35 + Math.random() * 0.65);
        this.particles.push({
          sprite: sp,
          vx: Math.cos(ang) * spd,
          vy: Math.sin(ang) * spd,
          drag: 0.92,
          gravity: -12,
          age: 0,
          life: lifeBase + 0.15 + Math.random() * 0.45,
          baseSize: sz
        });
      }

      for (let i = 0; i < bCount; i++) {
        this.spawnBubble(
          x + (Math.random() - 0.5) * 64,
          y + (Math.random() - 0.5) * 44,
          true,
          0.55 + Math.random() * 0.55
        );
      }
    }

    spawnUnderwaterFirework(x, y, isCrit) {
      if (!this.fxLayer || this.fxLayer.destroyed) return;
      if (isCrit) {
        const critPal = [0xff6b8b, 0xff9f45, 0xffe46b, 0x76f6e6, 0xc884ff, 0xfff8dc];
        this.spawnShockwave(x, y, 0xff7c96, 0.78, 3.8);
        this.spawnShockwave(x, y, 0xffe27a, 0.62, 2.7);
        this.spawnShockwave(x, y, 0xfff6d8, 0.46, 1.8);
        this._spawnFireworkBloom(x, y, 28, 14, 10, critPal, 290, 0.78);
        setTimeout(() => {
          if (!this.fxLayer || this.fxLayer.destroyed) return;
          const outerPal = [0xff8eb2, 0xffd27a, 0x8ef8ff, 0xd8a8ff];
          this.spawnShockwave(x, y, 0xffa6c4, 0.72, 4.4);
          this.spawnShockwave(x, y, 0xffe89e, 0.58, 3.1);
          this._spawnFireworkBloom(x, y, 16, 8, 5, outerPal, 240, 0.72);
        }, 140);
      } else {
        const normPal = [0xffe48a, 0x9cf8ec, 0xffc096, 0xfff6dc];
        this.spawnShockwave(x, y, 0xffe48a, 0.68, 2.8);
        this.spawnShockwave(x, y, 0x9cf8ec, 0.52, 2.0);
        this._spawnFireworkBloom(x, y, 18, 10, 6, normPal, 215, 0.68);
      }
    }

    spawnFloatingText(x, y, text, colorHex) {
      if (!text || typeof PIXI === "undefined" || !PIXI.Text) return;
      const caps = this._getCaps();
      while (this.floatingTexts.length >= caps.maxFloatingTexts && this.floatingTexts.length > 0) {
        const old = this.floatingTexts.shift();
        if (old && old.sprite) {
          this.fxLayer.removeChild(old.sprite);
          old.sprite.destroy();
        }
      }
      const label = new PIXI.Text(String(text), {
        fontFamily: "Segoe UI, Microsoft JhengHei UI, sans-serif",
        fontSize: 22,
        fontWeight: "800",
        fill: colorHex || "#FFF0A8",
        stroke: "#2C4C64",
        strokeThickness: 4,
        lineJoin: "round"
      });
      label.anchor.set(0.5);
      label.position.set(x, y);
      this.fxLayer.addChild(label);
      this.floatingTexts.push({
        sprite: label,
        age: 0,
        life: 1.35,
        vy: 42
      });
    }

    clearFeverRain() {
      for (const it of this.feverRainItems) {
        if (it && it.sprite) {
          this.feverRainLayer.removeChild(it.sprite);
          if (!it.sprite.destroyed) it.sprite.destroy();
        }
      }
      this.feverRainItems = [];
    }

    _spawnFeverBountyItem(startYOverride) {
      const cap = this.lowPowerMode ? 48 : 140;
      if (this.feverRainItems.length >= cap) return;
      const roll = Math.random();
      let tex = this.texFoodGold;
      let baseSz = 26;
      let additive = false;
      if (roll < 0.38) {
        tex = this.texFoodGold;
        baseSz = 24;
      } else if (roll < 0.60) {
        tex = this.texFeverShell;
        baseSz = 30;
      } else if (roll < 0.78) {
        tex = this.texFeverKelp;
        baseSz = 30;
      } else if (roll < 0.90) {
        tex = this.texFeverStarfish;
        baseSz = 29;
      } else if (roll < 0.96) {
        tex = this.texPearlStar;
        baseSz = 28;
      } else {
        tex = this.texStarGold;
        baseSz = 20;
        additive = true;
      }

      const depthRoll = Math.random();
      const depthScale = depthRoll < 0.30 ? 0.62 : (depthRoll < 0.72 ? 0.95 : 1.32);
      const depthAlpha = depthRoll < 0.30 ? 0.68 : (depthRoll < 0.72 ? 0.92 : 1.0);
      const depthSpeed = depthRoll < 0.30 ? 0.78 : (depthRoll < 0.72 ? 1.0 : 1.24);

      const sp = new PIXI.Sprite(tex);
      sp.anchor.set(0.5);
      if (additive) sp.blendMode = PIXI.BLEND_MODES.ADD;
      const sz = baseSz * depthScale * (0.85 + Math.random() * 0.30);
      sp.width = sz;
      sp.height = sz;
      sp.alpha = depthAlpha;
      const bx = Math.random() * this.width;
      const topAtX = (root.LuminaAquascape && root.LuminaAquascape.getLocalTop)
        ? root.LuminaAquascape.getLocalTop(bx, this.monitors)
        : 0;
      const sy = typeof startYOverride === "number" ? startYOverride : (topAtX - 24 - Math.random() * 60);
      sp.position.set(bx, sy);
      sp.rotation = (Math.random() - 0.5) * 1.4;
      this.feverRainLayer.addChild(sp);

      this.feverRainItems.push({
        sprite: sp,
        baseX: bx,
        y: sy,
        vy: (118 + Math.random() * 76) * depthSpeed,
        swayAmp: 18 + Math.random() * 28,
        swayFreq: 1.4 + Math.random() * 1.6,
        rotSpd: (Math.random() - 0.5) * 3.0,
        phase: Math.random() * Math.PI * 2,
        baseAlpha: depthAlpha,
        fadeAge: -1
      });
    }

    spawnFeverCascade() {
      const count = this.lowPowerMode ? 18 : 48;
      for (let i = 0; i < count; i++) {
        this._spawnFeverBountyItem(-18 - Math.random() * 260);
      }
      this.feverBountyTimer = 0.0;
    }

    update(time, dt, feverActive, deepCurrentActive, feedBar, algaeLevel, softRays) {
      const raySpeedBoost = deepCurrentActive ? 2.1 : 1.0;
      const daylight = this._resolveDaylightState();
      if (this.daylightSprite) {
        this.daylightSprite.tint = daylight.tint;
        this.daylightSprite.alpha = daylight.alpha;
      }
      const feverTint = feverActive ? 0xffeb9e : (daylight.nightFactor > 0.6 ? 0xaad4ff : 0xeefcf4);

      const caps = this._getCaps();
      // Fever 300x pure-visual ocean bounty rain (golden pellets, seashells, kelp, starfish, pearls & stardust)
      if (feverActive) {
        this.feverBountyTimer -= dt;
        const spawnInt = this.lowPowerMode ? 0.14 : 0.045;
        let spawnsThisTick = 0;
        while (this.feverBountyTimer <= 0 && spawnsThisTick < 4) {
          this.feverBountyTimer += spawnInt;
          this._spawnFeverBountyItem();
          spawnsThisTick++;
        }
        if (this.feverBountyTimer < 0) this.feverBountyTimer = spawnInt;

        this.feverRainTimer -= dt;
        const rainCap = Math.min(caps.maxParticles, this.lowPowerMode ? 48 : 110);
        if (this.feverRainTimer <= 0 && this.particles.length < rainCap) {
          this.feverRainTimer = this.lowPowerMode ? 0.24 : 0.11;
          const sp = new PIXI.Sprite(this.texStarGold);
          sp.anchor.set(0.5);
          sp.blendMode = PIXI.BLEND_MODES.ADD;
          const sz = 9 + Math.random() * 10;
          sp.width = sz;
          sp.height = sz;
          sp.position.set(Math.random() * this.width, -12);
          this.fxLayer.addChild(sp);
          this.particles.push({
            sprite: sp,
            vx: (Math.random() - 0.5) * 32,
            vy: 120 + Math.random() * 72,
            age: 0,
            life: 2.3,
            baseSize: sz
          });
        }
      }

      // Advance ocean bounty rain items even after Fever ends so they settle cleanly
      for (let i = this.feverRainItems.length - 1; i >= 0; i--) {
        const it = this.feverRainItems[i];
        const floorY = (root.LuminaAquascape && root.LuminaAquascape.getSandY)
          ? root.LuminaAquascape.getSandY(it.baseX, this.width, this.height, this.monitors) - 8
          : this.height * 0.88;
        if (it.fadeAge < 0) {
          it.y += it.vy * dt;
          const px = it.baseX + Math.sin(time * it.swayFreq + it.phase) * it.swayAmp;
          it.sprite.position.set(px, it.y);
          it.sprite.rotation += it.rotSpd * dt;
          if (it.y >= floorY) {
            it.y = floorY;
            it.fadeAge = 0;
            if (Math.random() < 0.22) {
              this.spawnBubble(px, floorY - 4, true, 0.45);
            }
          }
        } else {
          it.fadeAge += dt;
          const rem = 1 - it.fadeAge / 0.45;
          it.sprite.alpha = Math.max(0, it.baseAlpha * rem);
          if (it.fadeAge >= 0.45) {
            this.feverRainLayer.removeChild(it.sprite);
            it.sprite.destroy();
            this.feverRainItems.splice(i, 1);
          }
        }
      }

      // Seasonal & theme-specific ambient drifting particles
      const effSeason = this._resolveEffectiveSeason();
      const maxSeasonItems = caps.maxSeasonItems;
      this.seasonSpawnTimer -= dt;
      if (this.seasonSpawnTimer <= 0 && this.seasonItems.length < maxSeasonItems) {
        let tex = null;
        let isSlowFall = true;
        if (effSeason === "spring") {
          tex = this.texSakura;
          this.seasonSpawnTimer = 0.55;
        } else if (effSeason === "autumn") {
          tex = this.texMaple;
          this.seasonSpawnTimer = 0.72;
        } else if (effSeason === "winter") {
          tex = this.texSnow;
          this.seasonSpawnTimer = 0.45;
        } else if (this.activeTankId === "tank02_abyss" || this.activeTankId === "tank05_nebula") {
          tex = this.activeTankId === "tank05_nebula" ? this.texStarGold : this.texStarAqua;
          this.seasonSpawnTimer = 0.58;
          isSlowFall = false;
        } else {
          this.seasonSpawnTimer = 1.6;
        }
        if (tex) {
          const sp = new PIXI.Sprite(tex);
          sp.anchor.set(0.5);
          if (!isSlowFall) sp.blendMode = PIXI.BLEND_MODES.ADD;
          const sz = isSlowFall ? (10 + Math.random() * 9) : (5 + Math.random() * 6);
          sp.width = sz;
          sp.height = sz;
          sp.alpha = isSlowFall ? 0.72 : 0.48;
          sp.position.set(Math.random() * this.width, isSlowFall ? -16 : this.height * Math.random());
          this.seasonLayer.addChild(sp);
          this.seasonItems.push({
            sprite: sp,
            baseX: sp.position.x,
            y: sp.position.y,
            vy: isSlowFall ? (22 + Math.random() * 20) : (-12 - Math.random() * 14),
            swayAmp: isSlowFall ? (22 + Math.random() * 24) : 14,
            freq: 0.9 + Math.random() * 0.9,
            rotSpd: isSlowFall ? ((Math.random() - 0.5) * 1.4) : 0.6,
            phase: Math.random() * Math.PI * 2,
            isSlowFall
          });
        }
      }
      for (let i = this.seasonItems.length - 1; i >= 0; i--) {
        const it = this.seasonItems[i];
        it.y += it.vy * dt;
        it.sprite.position.set(
          it.baseX + Math.sin(time * it.freq + it.phase) * it.swayAmp,
          it.y
        );
        it.sprite.rotation += it.rotSpd * dt;
        if ((it.isSlowFall && it.y > this.height + 24) || (!it.isSlowFall && it.y < -20)) {
          this.seasonLayer.removeChild(it.sprite);
          it.sprite.destroy();
          this.seasonItems.splice(i, 1);
        }
      }

      // Subtle translucent watercolor moss corners tracking algae_level
      const mossAlpha = clamp(((algaeLevel || 0) - 10) / 90, 0, 0.72);
      for (const mc of this.mossCorners) {
        mc.sprite.alpha = mossAlpha;
      }

      // Subtle bottom-center typing charge filament anchored to Primary Monitor
      const chargeRatio = feverActive ? 1.0 : clamp((feedBar || 0) / 30.0, 0, 1);
      if (chargeRatio <= 0.01) {
        if (this._lastChargeKey !== "empty") {
          this.chargeGfx.clear();
          this._lastChargeKey = "empty";
        }
      } else {
        const pm = this.primaryRect || { left: 0, top: 0, width: this.width, height: this.height };
        const barW = Math.min(380, pm.width * 0.26);
        const x0 = pm.left + (pm.width - barW) * 0.5;
        const y0 = pm.top + pm.height - 10;
        const fillCol = feverActive ? 0xffe280 : 0x8cf0e4;
        const alpha = feverActive ? 0.55 + Math.sin(time * 7.0) * 0.2 : 0.42 + chargeRatio * 0.35;
        const chargeKey = feverActive
          ? `fever:${Math.round(alpha * 20)}:${Math.round(x0)}:${Math.round(y0)}:${Math.round(barW)}`
          : `bar:${Math.round(chargeRatio * 100)}:${Math.round(x0)}:${Math.round(y0)}:${Math.round(barW)}`;
        if (chargeKey !== this._lastChargeKey) {
          this._lastChargeKey = chargeKey;
          this.chargeGfx.clear();
          this.chargeGfx.beginFill(0xeefcf8, 0.12);
          this.chargeGfx.drawRoundedRect(x0, y0, barW, 4, 2);
          this.chargeGfx.endFill();
          this.chargeGfx.beginFill(fillCol, alpha);
          this.chargeGfx.drawRoundedRect(x0, y0, Math.max(4, barW * chargeRatio), 4, 2);
          this.chargeGfx.endFill();
        }
      }

      for (const r of this.rays) {
        const d = r.def;
        r.sprite.position.x = d.xn * this.width + Math.sin(time * d.sp * raySpeedBoost + d.ph) * 42;
        const breathe = 0.72 + Math.sin(time * 0.65 + d.ph) * 0.25;
        const baseRayAlpha = (softRays ? (feverActive ? 0.22 : 0.12) : (feverActive ? 0.32 : 0.2)) * (1 - daylight.nightFactor * 0.45);
        r.sprite.alpha = clamp(baseRayAlpha * d.mul * breathe, 0.03, 0.48);
        r.sprite.tint = feverTint;
      }

      // Soft refracted water-surface shimmer ribbon along each monitor top edge
      if (this.surfaceGfx) {
        this.surfaceGfx.clear();
        const mons = (this.monitors && this.monitors.length > 0)
          ? this.monitors
          : [{ left: 0, top: 0, width: this.width }];
        const surfTint = feverActive ? 0xffe07d : (daylight.nightFactor > 0.55 ? 0x9ed0ff : 0xcafbf6);
        const surfLineTint = feverActive ? 0xfff2ba : surfTint;
        const fillAlpha = (feverActive ? 0.18 : 0.075) * (1 - daylight.nightFactor * (feverActive ? 0.15 : 0.35));
        const lineAlpha = (feverActive ? 0.42 : 0.18) * (1 - daylight.nightFactor * (feverActive ? 0.15 : 0.35));
        const freq = feverActive ? 2.15 : (deepCurrentActive ? 2.6 : 1.35);
        const amp = feverActive ? 5.8 : 4.2;
        for (const m of mons) {
          const x0 = m.left;
          const topY = m.top;
          const mw = m.width;
          const segs = 18;
          this.surfaceGfx.beginFill(surfTint, fillAlpha);
          this.surfaceGfx.moveTo(x0, topY);
          for (let i = 0; i <= segs; i++) {
            const t = i / segs;
            const px = x0 + t * mw;
            const wy = topY + (feverActive ? 15 : 12) + Math.sin(time * freq + t * Math.PI * 3.6) * amp + Math.cos(time * (freq * 0.7) + t * Math.PI * 6.0) * (feverActive ? 2.4 : 1.8);
            this.surfaceGfx.lineTo(px, wy);
          }
          this.surfaceGfx.lineTo(x0 + mw, topY);
          this.surfaceGfx.closePath();
          this.surfaceGfx.endFill();

          this.surfaceGfx.lineStyle(feverActive ? 2.2 : 1.6, surfLineTint, lineAlpha);
          for (let i = 0; i <= segs; i++) {
            const t = i / segs;
            const px = x0 + t * mw;
            const wy = topY + (feverActive ? 15 : 12) + Math.sin(time * freq + t * Math.PI * 3.6) * amp + Math.cos(time * (freq * 0.7) + t * Math.PI * 6.0) * (feverActive ? 2.4 : 1.8);
            if (i === 0) this.surfaceGfx.moveTo(px, wy);
            else this.surfaceGfx.lineTo(px, wy);
          }
        }
      }

      for (const m of this.motes) {
        if (!m.sprite.visible) continue;
        m.y -= m.speed * dt;
        if (m.y < -12) m.y = this.height * 0.86;
        m.sprite.position.set(
          m.xn * this.width + Math.sin(time * 0.75 + m.phase) * m.drift,
          m.y
        );
        const nightBoost = 1 + daylight.nightFactor * 0.65;
        m.sprite.alpha = clamp((0.14 + (0.5 + 0.5 * Math.sin(time * 2.1 + m.phase)) * 0.26) * nightBoost, 0.1, 0.72);
      }

      this.ambientTimer -= dt;
      if (this.ambientTimer <= 0) {
        const ultraWide = (this.width / Math.max(1, this.height)) > 2.2;
        const baseInt = ultraWide ? 0.32 + Math.random() * 0.45 : 0.55 + Math.random() * 0.75;
        this.ambientTimer = this.lowPowerMode ? baseInt * 2.0 : baseInt;
        const bx = Math.random() * this.width * 0.94 + this.width * 0.03;
        const by = root.LuminaAquascape && root.LuminaAquascape.getSandY
          ? root.LuminaAquascape.getSandY(bx, this.width, this.height, this.monitors) - 4
          : this.height * 0.86;
        this.spawnBubble(bx, by, false);
      }

      for (let i = this.bubbles.length - 1; i >= 0; i--) {
        const b = this.bubbles[i];
        b.age += dt;
        b.speed = Math.min(b.maxSpeed, b.speed + 10 * dt);
        b.y -= b.speed * dt;
        b.x = b.baseX + Math.sin(time * b.wobbleFreq + b.phase) * b.wobbleAmp;
        const fadeIn = Math.min(1, b.age / 0.25);
        const topLim = (root.LuminaAquascape && root.LuminaAquascape.getLocalTop)
          ? root.LuminaAquascape.getLocalTop(b.x, this.monitors) + 14
          : 14;
        const fadeOut = b.y < topLim + 38 ? clamp((b.y - topLim) / 38, 0, 1) : 1;
        b.sprite.alpha = b.targetAlpha * fadeIn * fadeOut;
        const sh = 1 + Math.sin(time * 5.2 + b.phase) * 0.04;
        b.sprite.width = b.baseSize * sh;
        b.sprite.height = b.baseSize / sh;
        b.sprite.position.set(b.x, b.y);
        if (b.y < topLim) {
          this.bubbleLayer.removeChild(b.sprite);
          b.sprite.destroy();
          this.bubbles.splice(i, 1);
        }
      }

      for (let i = this.bubbleRings.length - 1; i >= 0; i--) {
        const br = this.bubbleRings[i];
        br.age += dt;
        const topLim = (root.LuminaAquascape && root.LuminaAquascape.getLocalTop)
          ? root.LuminaAquascape.getLocalTop(br.baseX, this.monitors) + 12
          : 12;
        if (br.age >= br.life || br.y < topLim) {
          this.bubbleLayer.removeChild(br.sprite);
          br.sprite.destroy();
          this.bubbleRings.splice(i, 1);
          continue;
        }
        const p = br.age / br.life;
        br.y -= br.vy * dt;
        br.sprite.position.set(
          br.baseX + Math.sin(time * 1.45 + br.phase) * br.swayAmp,
          br.y
        );
        const radius = 0.35 + p * 1.5;
        br.sprite.scale.set(radius, radius * (0.58 + 0.14 * Math.sin(time * 2.4 + br.phase)));
        br.sprite.rotation += br.rotSpd * dt;
        br.sprite.alpha = p < 0.12 ? (p / 0.12) * 0.85 : (1 - p) * 0.85;
      }

      for (let i = this.planktonMotes.length - 1; i >= 0; i--) {
        const pm = this.planktonMotes[i];
        pm.age += dt;
        if (pm.age >= pm.life) {
          this.fxLayer.removeChild(pm.sprite);
          pm.sprite.destroy();
          this.planktonMotes.splice(i, 1);
          continue;
        }
        const p = pm.age / pm.life;
        pm.sprite.position.x += (pm.vx + Math.sin(time * 1.6 + pm.phase) * 8) * dt;
        pm.sprite.position.y += pm.vy * dt;
        const tw = 0.68 + 0.32 * Math.sin(time * 4.5 + pm.phase);
        pm.sprite.alpha = (p < 0.18 ? p / 0.18 : (1 - p)) * 0.62 * tw;
        const sz = pm.baseSize * (0.85 + 0.35 * (1 - p));
        pm.sprite.width = sz;
        pm.sprite.height = sz;
      }

      for (let i = this.particles.length - 1; i >= 0; i--) {
        const p = this.particles[i];
        p.age += dt;
        if (p.age >= p.life) {
          this.fxLayer.removeChild(p.sprite);
          p.sprite.destroy();
          this.particles.splice(i, 1);
          continue;
        }
        const k = 1 - p.age / p.life;
        const drag = typeof p.drag === "number" ? p.drag : 0.94;
        const grav = typeof p.gravity === "number" ? p.gravity : 28;
        p.sprite.position.x += p.vx * dt;
        p.sprite.position.y += p.vy * dt;
        p.vx *= drag;
        p.vy = p.vy * drag + grav * dt;
        p.sprite.alpha = Math.min(1, k * 1.15);
        if (p.scaleStretch && p.baseW && p.baseH) {
          const speedRatio = Math.min(1.2, Math.max(0.35, Math.hypot(p.vx, p.vy) / 160));
          p.sprite.width = p.baseW * (0.4 + k * 0.6) * speedRatio;
          p.sprite.height = p.baseH * (0.45 + k * 0.55);
        } else {
          p.sprite.width = p.baseSize * k;
          p.sprite.height = p.baseSize * k;
        }
        if (p.orientToVel) {
          p.sprite.rotation = Math.atan2(p.vy, p.vx);
        } else {
          p.sprite.rotation += dt * 3.0;
        }
      }

      for (let i = this.shockwaves.length - 1; i >= 0; i--) {
        const sw = this.shockwaves[i];
        sw.age += dt;
        if (sw.age >= sw.life) {
          this.fxLayer.removeChild(sw.sprite);
          sw.sprite.destroy();
          this.shockwaves.splice(i, 1);
          continue;
        }
        const p = sw.age / sw.life;
        sw.sprite.scale.set(0.2 + p * (sw.maxScale || 4.6));
        sw.sprite.alpha = (1 - p) * 0.82;
      }

      for (let i = this.floatingTexts.length - 1; i >= 0; i--) {
        const ft = this.floatingTexts[i];
        ft.age += dt;
        if (ft.age >= ft.life) {
          this.fxLayer.removeChild(ft.sprite);
          ft.sprite.destroy();
          this.floatingTexts.splice(i, 1);
          continue;
        }
        const p = ft.age / ft.life;
        ft.sprite.position.y -= ft.vy * dt * (1 - p * 0.45);
        ft.sprite.alpha = p < 0.2 ? p / 0.2 : Math.max(0, 1 - (p - 0.2) / 0.8);
        const pop = p < 0.14 ? 0.85 + (p / 0.14) * 0.3 : 1.05;
        ft.sprite.scale.set(pop);
      }
    }
  }

  root.LuminaParticles = {
    EffectsSystem
  };
})(typeof globalThis !== "undefined" ? globalThis : this);
