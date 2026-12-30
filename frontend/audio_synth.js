/* Lumina Wallpaper Tank v3.2 - Optional Procedural Web Audio Chime Synth
 * OFF by default (zero CPU/AudioContext overhead until explicitly enabled in Settings).
 */
(function (root) {
  "use strict";

  class LuminaAudioSynth {
    constructor() {
      this.enabled = false;
      this.ctx = null;
    }

    setEnabled(next) {
      this.enabled = Boolean(next);
    }

    _ensureCtx() {
      if (!this.enabled) return null;
      const AC = root.AudioContext || root.webkitAudioContext;
      if (!AC) return null;
      if (!this.ctx) {
        try {
          this.ctx = new AC();
        } catch (_e) {
          return null;
        }
      }
      if (this.ctx.state === "suspended") {
        this.ctx.resume().catch(() => {});
      }
      return this.ctx;
    }

    _tone(freq, endFreq, dur, gainPeak, type) {
      const ctx = this._ensureCtx();
      if (!ctx) return;
      try {
        const now = ctx.currentTime;
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = type || "sine";
        osc.frequency.setValueAtTime(freq, now);
        if (endFreq && endFreq !== freq) {
          osc.frequency.exponentialRampToValueAtTime(Math.max(40, endFreq), now + dur);
        }
        gain.gain.setValueAtTime(0.0001, now);
        gain.gain.linearRampToValueAtTime(gainPeak || 0.04, now + 0.02);
        gain.gain.exponentialRampToValueAtTime(0.0001, now + dur);
        osc.connect(gain);
        gain.connect(ctx.destination);
        osc.start(now);
        osc.stop(now + dur + 0.02);
      } catch (_e) {}
    }

    playClick() {
      this._tone(520, 620, 0.07, 0.025, "sine");
    }

    playFeedDrop() {
      this._tone(420, 260, 0.14, 0.035, "sine");
    }

    playPearlCollect(isStar) {
      if (isStar) {
        this._tone(659, 659, 0.16, 0.04, "triangle");
        setTimeout(() => this._tone(988, 1174, 0.24, 0.038, "sine"), 75);
      } else {
        this._tone(587, 880, 0.14, 0.032, "sine");
      }
    }

    playFusionReady() {
      this._tone(523, 523, 0.14, 0.035, "sine");
      setTimeout(() => this._tone(659, 659, 0.16, 0.035, "sine"), 90);
      setTimeout(() => this._tone(784, 1046, 0.28, 0.04, "triangle"), 180);
    }

    playFever() {
      const notes = [523, 659, 784, 1046];
      notes.forEach((n, i) => {
        setTimeout(() => this._tone(n, n * 1.01, 0.22, 0.038, "triangle"), i * 65);
      });
    }

    playLevelUp() {
      const notes = [440, 554, 659, 880];
      notes.forEach((n, i) => {
        setTimeout(() => this._tone(n, n, 0.26, 0.042, "sine"), i * 80);
      });
    }
  }

  root.LuminaAudio = new LuminaAudioSynth();
})(typeof globalThis !== "undefined" ? globalThis : this);
