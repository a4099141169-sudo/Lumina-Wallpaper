/* Lumina Wallpaper Tank - Single-Canvas Multi-Monitor Panoramic Aquascape
 * Renders per-monitor full-bleed cover backgrounds with clip masks & per-monitor
 * zero-FBO additive caustics meshes so asymmetric dual-monitor setups (e.g.
 * 2560x1440 + 1920x1080) show complete uncropped compositions on BOTH displays.
 */
(function (root) {
  "use strict";

  function clamp(v, lo, hi) {
    return Math.max(lo, Math.min(hi, v));
  }

  function getLocalBounds(x, w, h, monitors) {
    if (!Array.isArray(monitors) || monitors.length === 0) {
      return { top: 0, bottom: h };
    }
    let idx = 0;
    for (let i = 0; i < monitors.length; i++) {
      if (x >= monitors[i].left) idx = i;
    }
    const cur = monitors[idx];
    const curTop = typeof cur.top === "number" ? cur.top : 0;
    const curBottom = typeof cur.bottom === "number" ? cur.bottom : h;

    const blendHalf = Math.min(180, Math.max(60, w * 0.04));
    if (idx + 1 < monitors.length) {
      const nxt = monitors[idx + 1];
      const nxtTop = typeof nxt.top === "number" ? nxt.top : 0;
      const nxtBottom = typeof nxt.bottom === "number" ? nxt.bottom : h;
      if ((Math.abs(curBottom - nxtBottom) > 4 || Math.abs(curTop - nxtTop) > 4) && x > cur.right - blendHalf) {
        const t = clamp((x - (cur.right - blendHalf)) / (blendHalf * 2), 0, 1);
        const s = 0.5 - 0.5 * Math.cos(t * Math.PI);
        return {
          top: curTop + (nxtTop - curTop) * s,
          bottom: curBottom + (nxtBottom - curBottom) * s
        };
      }
    }
    if (idx - 1 >= 0) {
      const prv = monitors[idx - 1];
      const prvTop = typeof prv.top === "number" ? prv.top : 0;
      const prvBottom = typeof prv.bottom === "number" ? prv.bottom : h;
      if ((Math.abs(curBottom - prvBottom) > 4 || Math.abs(curTop - prvTop) > 4) && x < cur.left + blendHalf) {
        const t = clamp((x - (cur.left - blendHalf)) / (blendHalf * 2), 0, 1);
        const s = 0.5 - 0.5 * Math.cos(t * Math.PI);
        return {
          top: prvTop + (curTop - prvTop) * s,
          bottom: prvBottom + (curBottom - prvBottom) * s
        };
      }
    }
    return { top: curTop, bottom: curBottom };
  }

  function getLocalBottom(x, w, h, monitors) {
    return getLocalBounds(x, w, h, monitors).bottom;
  }

  function getSandY(x, w, h, monitors) {
    const W = Math.max(1, w || 1920);
    const H = Math.max(1, h || 1080);
    const t = clamp(x, 0, W) / W;
    const bounds = getLocalBounds(x, W, H, monitors);
    const spanH = Math.max(120, bounds.bottom - bounds.top);
    const wave =
      Math.sin(t * Math.PI * 2.4 + 0.55) * (spanH * 0.028) +
      Math.sin(t * Math.PI * 4.8 - 0.7) * (spanH * 0.01);
    return bounds.top + spanH * 0.855 + wave;
  }

  function getLocalTop(x, monitors) {
    if (!Array.isArray(monitors) || monitors.length === 0) return 0;
    for (const m of monitors) {
      if (x >= m.left && x <= m.right) return Math.max(0, m.top || 0);
    }
    return 0;
  }

  class AquascapeController {
    constructor(width, height, textureProvider, hasOverrideFn) {
      this.width = width || 1920;
      this.height = height || 1080;
      this.getTex = textureProvider;
      this.hasOverride = typeof hasOverrideFn === "function" ? hasOverrideFn : () => false;
      this.usingRealTankBg = false;
      this.monitors = [];

      this.bgLayer = new PIXI.Container();
      this.backdropLayer = new PIXI.Container();
      this.backdropLayer.eventMode = "none";
      this.causticsLayer = new PIXI.Container();
      this.substrateLayer = new PIXI.Container();
      this.midLayer = new PIXI.Container();
      this.fgLayer = new PIXI.Container();
      this.filterLayer = new PIXI.Container();
      this.filterLayer.eventMode = "none";

      this.causticsMeshes = [];
      this.bgSprites = [];
      this.bgSprite = null;
      this.backdropSprites = [];
      this.sandSprite = null;
      this.filterSprites = [];
      this.decorSprites = [];
      this._layerMasks = [];
      this.lastKey = "";
      this.tankSpec = null;
      this.equippedIds = [];
      this.placedDecor = null;
      this.decorById = {};
      this.lowPowerMode = false;

      this._buildCausticsMeshes();
    }

    setLowPowerMode(enabled) {
      this.lowPowerMode = Boolean(enabled);
      if (this.causticsLayer) {
        this.causticsLayer.visible = !this.lowPowerMode;
      }
    }

    _getViewports() {
      if (Array.isArray(this.monitors) && this.monitors.length > 0) {
        return this.monitors.map((m) => ({
          left: Number(m.left || 0),
          top: Number(m.top || 0),
          width: Math.max(1, Number(m.width || this.width)),
          height: Math.max(1, Number(m.height || this.height)),
          primary: Boolean(m.primary)
        }));
      }
      return [{ left: 0, top: 0, width: Math.max(1, this.width), height: Math.max(1, this.height), primary: true }];
    }

    _getOrderedMonitors() {
      const viewports = this._getViewports();
      const primaryIdx = viewports.findIndex((m) => m.primary);
      if (primaryIdx >= 0) {
        const primaryMon = viewports[primaryIdx];
        const others = viewports
          .filter((_, idx) => idx !== primaryIdx)
          .sort((a, b) => (a.left - b.left) || (a.top - b.top));
        return [primaryMon, ...others];
      }
      return viewports.slice().sort((a, b) => (a.left - b.left) || (a.top - b.top));
    }

    _findMonitorForPoint(px, py) {
      const ordered = this._getOrderedMonitors();
      for (let i = 0; i < ordered.length; i++) {
        const m = ordered[i];
        if (px >= m.left && px <= m.left + m.width && py >= m.top && py <= m.top + m.height) {
          return { index: i, monitor: m };
        }
      }
      let bestIdx = 0;
      let bestDist = Infinity;
      for (let i = 0; i < ordered.length; i++) {
        const m = ordered[i];
        const cx = clamp(px, m.left, m.left + m.width);
        const cy = clamp(py, m.top, m.top + m.height);
        const dist = Math.hypot(px - cx, py - cy);
        if (dist < bestDist) {
          bestDist = dist;
          bestIdx = i;
        }
      }
      return { index: bestIdx, monitor: ordered[bestIdx] };
    }

    _clearMasks() {
      for (const mask of this._layerMasks) {
        try {
          if (mask && !mask.destroyed) mask.destroy();
        } catch (_e) {}
      }
      this._layerMasks = [];
    }

    _addPerMonitorCover(layer, tex, opts) {
      const options = opts || {};
      const overscan = Number(options.overscan || 0);
      const alpha = typeof options.alpha === "number" ? options.alpha : 1.0;
      const blendMode = options.blendMode;
      const tw = Math.max(32, tex.width || 1280);
      const th = Math.max(32, tex.height || 720);
      const created = [];

      for (const m of this._getViewports()) {
        const sp = new PIXI.Sprite(tex);
        sp.anchor.set(0.5, 0.5);
        const sc = Math.max((m.width + overscan * 2) / tw, (m.height + overscan * 2) / th);
        sp.scale.set(sc);
        const baseX = m.left + m.width * 0.5;
        const baseY = m.top + m.height * 0.5;
        sp.position.set(baseX, baseY);
        sp.alpha = alpha;
        if (blendMode !== undefined) sp.blendMode = blendMode;

        const mask = new PIXI.Graphics();
        mask.beginFill(0xffffff);
        mask.drawRect(m.left, m.top, m.width, m.height);
        mask.endFill();
        layer.addChild(mask);
        layer.addChild(sp);
        sp.mask = mask;
        this._layerMasks.push(mask);
        created.push({ sprite: sp, baseX, baseY, baseAlpha: alpha });
      }
      return created;
    }

    _buildCausticsMeshes() {
      for (const mesh of this.causticsMeshes) {
        this.causticsLayer.removeChild(mesh);
        try {
          mesh.destroy({ children: false, texture: false, baseTexture: false });
        } catch (_e) {}
      }
      this.causticsMeshes = [];
      if (!root.LuminaMesh || typeof root.LuminaMesh.createCausticsMesh !== "function") return;
      for (const m of this._getViewports()) {
        const ch = Math.max(120, m.height * 0.50);
        const mesh = root.LuminaMesh.createCausticsMesh(m.width, ch);
        if (mesh) {
          mesh.position.set(m.left, m.top + m.height * 0.50);
          this.causticsLayer.addChild(mesh);
          this.causticsMeshes.push(mesh);
        }
      }
    }

    getActiveBgId() {
      return (this.tankSpec && this.tankSpec.id) ? `${this.tankSpec.id}_bg` : "tank01_reef_bg";
    }

    setLayout(monitors) {
      this.monitors = Array.isArray(monitors)
        ? monitors.slice().sort((a, b) => a.left - b.left)
        : [];
      this.lastKey = "";
      this._buildCausticsMeshes();
    }

    setBackdropParallax(dx, dy) {
      for (const item of this.backdropSprites) {
        item.sprite.position.set(item.baseX + dx, item.baseY + dy);
      }
    }

    sync(tankSpec, decorList, equippedIds, force, placedDecor) {
      this.tankSpec = tankSpec;
      this.equippedIds = equippedIds || [];
      if (Array.isArray(placedDecor)) {
        this.placedDecor = placedDecor.map((p) => Object.assign({}, p));
      }
      this.decorById = {};
      for (const d of decorList || []) {
        this.decorById[d.id] = d;
      }
      const monSig = this.monitors.map((m) => `${Math.round(m.left)}:${Math.round(m.top)}:${Math.round(m.width)}x${Math.round(m.height)}:${m.primary ? 1 : 0}`).join(";");
      const placedSig = Array.isArray(this.placedDecor)
        ? this.placedDecor.map((p) => `${p.uid}:${p.decor_id}:${Number(p.monitor_index || 0)}:${Number(p.x_norm || 0).toFixed(3)}:${Number(p.y_norm || 0).toFixed(3)}:${Number(p.scale || 1).toFixed(2)}:${p.flip_x ? 1 : 0}`).join(";")
        : "";
      const key = `${this.width}x${this.height}|${monSig}|${(tankSpec && tankSpec.id) || ""}|${this.equippedIds.slice().sort().join(",")}|${placedSig}`;
      if (!force && key === this.lastKey) return;
      this.lastKey = key;
      this.rebuild();
    }

    rebuild() {
      const W = this.width;
      const H = this.height;
      const viewports = this._getViewports();
      const refH = Math.min(...viewports.map((m) => m.height || H));
      // v5.1 Cross-DPI normalized height scaling:
      // viewportScale = clamp(logicalH / 1080, 0.55, 1.8) — CSS logical height ONLY (never devicePixelRatio).
      // Verified consistent across 768p, 1080p(100%~150% DPI), 2K, and 4K displays.
      const unitScale = clamp(refH / 1080, 0.55, 1.8);

      this.bgLayer.removeChildren();
      this.backdropLayer.removeChildren();
      this.substrateLayer.removeChildren();
      this.midLayer.removeChildren();
      this.fgLayer.removeChildren();
      this.filterLayer.removeChildren();
      this._clearMasks();
      this.bgSprites = [];
      this.backdropSprites = [];
      this.filterSprites = [];
      this.decorSprites = [];

      const bgId = this.getActiveBgId();
      const hasRealBg = Boolean(this.hasOverride(bgId));
      this.usingRealTankBg = hasRealBg;

      const bgTex = this.getTex(bgId, "tank", this.tankSpec);
      const createdBgs = this._addPerMonitorCover(this.bgLayer, bgTex, { overscan: 0, alpha: 1.0 });
      this.bgSprites = createdBgs.map((c) => c.sprite);
      this.bgSprite = this.bgSprites[0] || null;

      const tintMap = {
        tank01_reef: [0.82, 0.98, 0.94],
        tank02_abyss: [0.46, 0.86, 1.0],
        tank03_atlantis: [0.58, 0.98, 0.84],
        tank04_sakura: [1.0, 0.86, 0.92],
        tank05_nebula: [0.82, 0.72, 1.0]
      };
      const tid = (this.tankSpec && this.tankSpec.id) || "tank01_reef";
      const tint = tintMap[tid] || tintMap.tank01_reef;
      for (const mesh of this.causticsMeshes) {
        if (mesh && mesh.shader && mesh.shader.uniforms) {
          mesh.shader.uniforms.uIntensity = hasRealBg ? 0.14 : 0.22;
          mesh.shader.uniforms.uTint = tint;
        }
      }

      if (hasRealBg) {
        // Pure real-PNG panoramic tank mode: zero fake procedural sand or fake corals
        this.sandSprite = null;
      } else {
        const sandId = this.equippedIds.find((id) => {
          const d = this.decorById[id];
          return d && d.slot_layer === "substrate";
        }) || "dec_sand_dune";
        const sandSpec = this.decorById[sandId];
        const sandTex = this.getTex(sandId, "decor", sandSpec);
        for (const m of viewports) {
          const sand = new PIXI.Sprite(sandTex);
          sand.width = m.width + 16;
          sand.height = m.height * 0.28;
          sand.position.set(m.left - 8, m.top + m.height * 0.74);
          this.substrateLayer.addChild(sand);
          if (!this.sandSprite) this.sandSprite = sand;
        }
      }

      const midXNorms = [0.16, 0.5, 0.84];
      const fgXNorms = [0.09, 0.31, 0.69, 0.91, 0.23];

      for (const did of this.equippedIds) {
        const d = this.decorById[did];
        if (!d || d.slot_layer === "substrate") continue;

        if (d.slot_layer === "backdrop") {
          const btex = this.getTex(did, "decor", d);
          const alpha = this.hasOverride(did) ? 0.52 : 0.34;
          const items = this._addPerMonitorCover(this.backdropLayer, btex, { overscan: 18, alpha });
          this.backdropSprites.push(...items);
          continue;
        }

        if (d.slot_layer === "filter") {
          const ftex = this.getTex(did, "decor", d);
          const items = this._addPerMonitorCover(this.filterLayer, ftex, {
            overscan: 32,
            alpha: 0.24,
            blendMode: PIXI.BLEND_MODES.ADD
          });
          this.filterSprites.push(...items);
          continue;
        }

        if (Array.isArray(this.placedDecor)) continue;
        if (hasRealBg && !this.hasOverride(did)) continue;
        const tex = this.getTex(did, "decor", d);
        const sp = new PIXI.Sprite(tex);
        sp.anchor.set(0.5, 0.92);

        const isMid = d.slot_layer === "midground";
        const norms = isMid ? midXNorms : fgXNorms;
        const slotIdx = Math.max(0, Math.min(norms.length - 1, d.slot_index || 0));
        const px = norms[slotIdx] * W;
        const py = getSandY(px, W, H, this.monitors) + (isMid ? 12 : 24) * unitScale;

        const targetH = (isMid ? 235 : 165) * unitScale;
        const sc = targetH / Math.max(32, tex.height || 256);
        sp.scale.set(sc);
        sp.position.set(px, py);

        const targetLayer = isMid ? this.midLayer : this.fgLayer;
        targetLayer.addChild(sp);
        this.decorSprites.push({
          sprite: sp,
          uid: did,
          id: did,
          layer: d.slot_layer,
          baseX: px,
          baseY: py,
          baseScaleX: sc,
          baseScaleY: sc,
          flipX: false,
          userScale: 1.0,
          sway: did.includes("kelp") || did.includes("bamboo") || did.includes("seaweed"),
          breathe: did.includes("anemone") || did.includes("conch") || did.includes("lantern")
        });
      }

      // Free-placement multi-instance midground & foreground decor rendering (independent per monitor)
      if (Array.isArray(this.placedDecor)) {
        const orderedMonitors = this._getOrderedMonitors();
        for (const inst of this.placedDecor) {
          const did = inst && inst.decor_id;
          const d = did ? this.decorById[did] : null;
          if (!d || (d.slot_layer !== "midground" && d.slot_layer !== "foreground")) continue;
          const monIdx = Math.max(0, Math.floor(Number(inst.monitor_index || 0)));
          const mon = orderedMonitors[monIdx];
          // If Monitor 2+ is disconnected, keep its decor intact in save.json without rendering on Monitor 1
          if (!mon) continue;

          const tex = this.getTex(did, "decor", d);
          const sp = new PIXI.Sprite(tex);
          sp.anchor.set(0.5, 0.92);

          const isMid = d.slot_layer === "midground";
          const xNorm = clamp(Number(inst.x_norm !== undefined ? inst.x_norm : 0.5), 0.02, 0.98);
          const yNorm = clamp(Number(inst.y_norm !== undefined ? inst.y_norm : (isMid ? 0.87 : 0.90)), 0.14, 0.99);
          const px = mon.left + xNorm * mon.width;
          const py = mon.top + yNorm * mon.height;

          const userScale = clamp(Number(inst.scale || 1.0), 0.55, 1.65);
          const flipX = Boolean(inst.flip_x);
          const monScale = clamp(mon.height / 1080, 0.55, 1.8);
          const targetH = (isMid ? 235 : 165) * monScale * userScale;
          const texH = Math.max(32, tex.height || 256);
          const sc = targetH / texH;
          sp.scale.set((flipX ? -1 : 1) * sc, sc);
          sp.position.set(px, py);

          const targetLayer = isMid ? this.midLayer : this.fgLayer;
          targetLayer.addChild(sp);
          this.decorSprites.push({
            sprite: sp,
            uid: inst.uid,
            id: did,
            layer: d.slot_layer,
            monitorIndex: monIdx,
            texHeight: texH,
            baseX: px,
            baseY: py,
            baseScaleX: sc,
            baseScaleY: sc,
            flipX,
            userScale,
            xNorm,
            yNorm,
            sway: did.includes("kelp") || did.includes("bamboo") || did.includes("seaweed"),
            breathe: did.includes("anemone") || did.includes("conch") || did.includes("lantern")
          });
        }
        this.midLayer.children.sort((a, b) => a.y - b.y);
        this.fgLayer.children.sort((a, b) => a.y - b.y);
      }
    }

    getDecorItem(uid) {
      if (!uid) return null;
      return this.decorSprites.find((item) => item.uid === uid) || null;
    }

    hitTestDecor(x, y) {
      // Check foreground first, then midground, newest on top
      const ordered = this.decorSprites.slice().sort((a, b) => {
        const la = a.layer === "foreground" ? 1 : 0;
        const lb = b.layer === "foreground" ? 1 : 0;
        if (la !== lb) return lb - la;
        return b.baseY - a.baseY;
      });
      for (const item of ordered) {
        const sp = item.sprite;
        if (!sp) continue;
        const hw = Math.max(28, Math.abs(sp.width || 64) * 0.52);
        const h = Math.max(36, Math.abs(sp.height || 64));
        const left = sp.x - hw;
        const right = sp.x + hw;
        const bottom = sp.y + h * 0.08;
        const top = sp.y - h * 0.96;
        if (x >= left && x <= right && y >= top && y <= bottom) {
          return item;
        }
      }
      return null;
    }

    previewMoveDecor(uid, px, py) {
      const item = this.getDecorItem(uid);
      if (!item) return null;
      const found = this._findMonitorForPoint(px, py);
      const monIdx = found.index;
      const mon = found.monitor;
      const clampedX = clamp(px, mon.left + mon.width * 0.02, mon.left + mon.width * 0.98);
      const clampedY = clamp(py, mon.top + mon.height * 0.14, mon.top + mon.height * 0.99);
      item.baseX = clampedX;
      item.baseY = clampedY;
      item.monitorIndex = monIdx;
      item.xNorm = clamp((clampedX - mon.left) / mon.width, 0.02, 0.98);
      item.yNorm = clamp((clampedY - mon.top) / mon.height, 0.14, 0.99);
      const isMid = item.layer === "midground";
      const monScale = clamp(mon.height / 1080, 0.55, 1.8);
      const targetH = (isMid ? 235 : 165) * monScale * clamp(Number(item.userScale || 1.0), 0.55, 1.65);
      const sc = targetH / Math.max(32, item.texHeight || 256);
      item.baseScaleX = sc;
      item.baseScaleY = sc;
      item.sprite.scale.set((item.flipX ? -1 : 1) * sc, sc);
      item.sprite.position.set(clampedX, clampedY);
      const targetLayer = isMid ? this.midLayer : this.fgLayer;
      targetLayer.children.sort((a, b) => a.y - b.y);
      return { x_norm: item.xNorm, y_norm: item.yNorm, monitor_index: monIdx };
    }

    getBubbleEmitterPoints() {
      const pts = [];
      for (const item of this.decorSprites) {
        if (/(chest|clam|chimney|grotto|lamp|lantern|volcano)/.test(item.id || "")) {
          pts.push({ x: item.baseX, y: item.baseY - 46 });
        }
      }
      return pts;
    }

    resize(w, h) {
      this.width = w;
      this.height = h;
      this._buildCausticsMeshes();
      this.rebuild();
    }

    update(time, deepCurrentActive) {
      const tVal = time * (deepCurrentActive ? 1.55 : 1.0);
      if (!this.lowPowerMode) {
        for (const mesh of this.causticsMeshes) {
          if (mesh && mesh.shader && mesh.shader.uniforms) {
            mesh.shader.uniforms.uTime = tVal;
          }
        }
      }
      for (const fs of this.filterSprites) {
        fs.sprite.alpha = fs.baseAlpha * (0.78 + Math.sin(time * 0.65) * 0.22);
        fs.sprite.position.x = fs.baseX + Math.sin(time * 0.22) * 28;
      }
      const swayMult = deepCurrentActive ? 2.2 : 1.0;
      for (const item of this.decorSprites) {
        if (item.sway) {
          item.sprite.rotation = Math.sin(time * 1.45 * swayMult + item.baseX * 0.01) * 0.065;
        } else if (item.breathe) {
          const b = 1 + Math.sin(time * 2.1 + item.baseX * 0.02) * 0.04;
          const sign = item.flipX ? -1 : 1;
          item.sprite.scale.set(sign * item.baseScaleX * b, item.baseScaleY / b);
        }
      }
    }
  }

  root.LuminaAquascape = {
    AquascapeController,
    getSandY,
    getLocalTop,
    getLocalBottom,
    getLocalBounds
  };
})(typeof globalThis !== "undefined" ? globalThis : this);
