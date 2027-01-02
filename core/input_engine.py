"""Privacy-first global input weights, Combo/Fever state machine, and pynput listener.

Privacy guarantee: ONLY event types, timestamps, and rates are processed.
Key characters and IME text are NEVER recorded, logged, or transmitted.
"""

from __future__ import annotations

import math
import threading
import time
from collections import deque
from typing import Any, Callable

from pynput import keyboard, mouse

VK_H = 0x48
SHORTCUT_VKS = {
    0x43: "ctrl_c",
    0x56: "ctrl_v",
    0x53: "ctrl_s",
    0x5A: "ctrl_z",
}

COMBO_TIMEOUT_SEC = 2.5
FEVER_DURATION_SEC = 15.0
FEVER_COOLDOWN_SEC = 90.0
DEEP_CURRENT_SEC = 5.0
FEED_BAR_GOAL = 30.0
MOUSE_TRAVEL_CHUNK_PX = 3000.0
MOUSE_TRAVEL_COOLDOWN_SEC = 5.0
SHORTCUT_COOLDOWN_SEC = 3.0


def get_combo_multiplier(combo: int) -> float:
    if combo >= 100:
        return 3.0
    if combo >= 60:
        return 2.0
    if combo >= 30:
        return 1.5
    if combo >= 10:
        return 1.2
    return 1.0


class InputProcessor:
    """Pure-Python deterministic state machine for input weights, Combo, and Fever."""

    def __init__(self) -> None:
        self.combo = 0
        self.last_key_time = -100.0
        self.feed_bar = 0.0
        self.fever_remaining = 0.0
        self.fever_cooldown = 0.0
        self.deep_current_remaining = 0.0
        self.scroll_accum = 0
        self.mouse_travel_px = 0.0
        self.last_travel_reward = -100.0
        self._shortcut_last: dict[str, float] = {}

        # Per-second soft caps (sliding 1.0s timestamp deques)
        self._key_times: deque[float] = deque()
        self._backspace_times: deque[float] = deque()
        self._click_times: deque[float] = deque()
        self._volt_combo_fired = False

    def _within_cap(self, bucket: deque[float], now: float, limit_per_sec: int) -> bool:
        while bucket and (now - bucket[0]) > 1.0:
            bucket.popleft()
        if len(bucket) >= limit_per_sec:
            return False
        bucket.append(now)
        return True

    def tick(self, dt: float) -> None:
        step = max(0.0, float(dt))
        if self.fever_remaining > 0.0:
            self.fever_remaining = max(0.0, self.fever_remaining - step)
        if self.fever_cooldown > 0.0:
            self.fever_cooldown = max(0.0, self.fever_cooldown - step)
        if self.deep_current_remaining > 0.0:
            self.deep_current_remaining = max(0.0, self.deep_current_remaining - step)

    def _check_combo_timeout(self, now: float, combo_timeout_bonus: float = 0.0) -> None:
        timeout = COMBO_TIMEOUT_SEC + max(0.0, float(combo_timeout_bonus or 0.0))
        if self.combo > 0 and (now - self.last_key_time) > timeout:
            self.combo = 0
            self._volt_combo_fired = False

    def process_event(
        self,
        event_type: str,
        now: float,
        value: float = 1.0,
        shortcut_id: str = "",
        volt_bonus_sec: float = 0.0,
        combo_timeout_bonus: float = 0.0,
        key_cdr_mult: float = 1.0,
        deep_current_mult: float = 1.0,
    ) -> dict[str, Any]:
        """Process one anonymous input event and return simulation deltas."""
        self._check_combo_timeout(now, combo_timeout_bonus=combo_timeout_bonus)
        out: dict[str, Any] = {
            "accepted": False,
            "ie": 0.0,
            "cdr_sec": 0.0,
            "auto_feed_count": 0,
            "trigger_fever": False,
            "trigger_enter_finisher": False,
            "enter_combo": 0,
            "purify_power": 0.0,
            "trigger_deep_current": False,
            "trigger_volt_lightning": False,
            "artisan_points": 0.0,
            "combo": self.combo,
            "combo_mult": get_combo_multiplier(self.combo),
            "feed_bar": self.feed_bar,
            "fever_active": self.fever_remaining > 0.0,
            "deep_current_active": self.deep_current_remaining > 0.0,
            "event_type": event_type,
        }

        if event_type == "key":
            if not self._within_cap(self._key_times, now, 12):
                return out
            out["accepted"] = True
            self.combo += 1
            self.last_key_time = now
            mult = get_combo_multiplier(self.combo)
            fever_mult = 3.0 if self.fever_remaining > 0.0 else 1.0
            current_mult = 1.2 if self.deep_current_remaining > 0.0 else 1.0
            out["ie"] = 1.0 * mult * current_mult
            out["cdr_sec"] = 1.5 * mult * fever_mult * current_mult * max(1.0, float(key_cdr_mult or 1.0))
            self.feed_bar += 1.0

            if self.combo == 30:
                out["auto_feed_count"] += 1

            if self.combo >= 50 and not self._volt_combo_fired:
                self._volt_combo_fired = True
                out["trigger_volt_lightning"] = True

            if self.combo >= 100 and self.fever_cooldown <= 0.0 and self.fever_remaining <= 0.0:
                self.fever_remaining = FEVER_DURATION_SEC + max(0.0, volt_bonus_sec)
                self.fever_cooldown = FEVER_COOLDOWN_SEC
                out["trigger_fever"] = True

        elif event_type == "enter":
            if self.combo >= 5:
                out["accepted"] = True
                out["trigger_enter_finisher"] = True
                out["enter_combo"] = self.combo
                self.combo = 0
                self._volt_combo_fired = False
            else:
                out["accepted"] = True
                out["ie"] = 0.5
                out["cdr_sec"] = 0.8

        elif event_type == "backspace":
            if not self._within_cap(self._backspace_times, now, 6):
                return out
            out["accepted"] = True
            out["ie"] = 0.6
            out["purify_power"] = 1.8

        elif event_type == "shortcut":
            sid = shortcut_id or "shortcut"
            last = self._shortcut_last.get(sid, -100.0)
            if (now - last) < SHORTCUT_COOLDOWN_SEC:
                return out
            self._shortcut_last[sid] = now
            out["accepted"] = True
            out["ie"] = 2.5
            out["cdr_sec"] = 3.5 * (3.0 if self.fever_remaining > 0.0 else 1.0)
            out["artisan_points"] = 1.0

        elif event_type == "click":
            if not self._within_cap(self._click_times, now, 8):
                return out
            out["accepted"] = True
            mult = get_combo_multiplier(self.combo)
            fever_mult = 3.0 if self.fever_remaining > 0.0 else 1.0
            out["ie"] = 0.8 * mult
            out["cdr_sec"] = 1.0 * mult * fever_mult
            self.feed_bar += 0.8

        elif event_type == "scroll":
            out["accepted"] = True
            self.scroll_accum += max(1, int(abs(value)))
            if self.scroll_accum >= 5:
                self.scroll_accum %= 5
                self.deep_current_remaining = DEEP_CURRENT_SEC * max(1.0, float(deep_current_mult or 1.0))
                out["trigger_deep_current"] = True

        elif event_type == "mouse_move":
            self.mouse_travel_px += max(0.0, float(value))
            if (
                self.mouse_travel_px >= MOUSE_TRAVEL_CHUNK_PX
                and (now - self.last_travel_reward) >= MOUSE_TRAVEL_COOLDOWN_SEC
            ):
                self.mouse_travel_px -= MOUSE_TRAVEL_CHUNK_PX
                self.last_travel_reward = now
                out["accepted"] = True
                out["ie"] = 2.0
                out["cdr_sec"] = 2.0

        while self.feed_bar >= FEED_BAR_GOAL:
            self.feed_bar -= FEED_BAR_GOAL
            out["auto_feed_count"] += 1

        out["combo"] = self.combo
        out["combo_mult"] = get_combo_multiplier(self.combo)
        out["feed_bar"] = self.feed_bar
        out["fever_active"] = self.fever_remaining > 0.0
        out["deep_current_active"] = self.deep_current_remaining > 0.0
        return out


class GlobalInputListener:
    """Daemon pynput hook queueing anonymous events + debounced Alt+H toggle."""

    def __init__(
        self,
        on_toggle_mode: Callable[[], None],
        on_mouse_event: Callable[[str, int, int, int], None] | None = None,
    ) -> None:
        self._on_toggle_mode = on_toggle_mode
        self._on_mouse_event = on_mouse_event
        self._last_forward_move_ts = 0.0
        self._last_queue_move_ts = 0.0
        self._lock = threading.Lock()
        self._queue: list[tuple[str, float, float, str]] = []
        self._interactive_mouse_q: list[tuple[str, int, int, int]] = []
        self._alt_pressed: set[str] = set()
        self._ctrl_pressed: set[str] = set()
        self._alt_h_held = False
        self._toggle_pending = False
        self._escape_pending = False
        self._tab_held = False
        self._tab_pending = False
        self._last_mouse_pos: tuple[float, float] | None = None
        self._mouse_accum_px = 0.0

        self._kb_listener: keyboard.Listener | None = None
        self._mouse_listener: mouse.Listener | None = None
        self._started = False

    @staticmethod
    def _is_alt(key: Any) -> bool:
        return key in (keyboard.Key.alt, keyboard.Key.alt_l, keyboard.Key.alt_r, keyboard.Key.alt_gr)

    @staticmethod
    def _is_ctrl(key: Any) -> bool:
        return key in (keyboard.Key.ctrl, keyboard.Key.ctrl_l, keyboard.Key.ctrl_r)

    @staticmethod
    def _is_h(key: Any) -> bool:
        vk = getattr(key, "vk", None)
        if vk == VK_H:
            return True
        char = getattr(key, "char", None)
        return isinstance(char, str) and char.lower() == "h"

    def _on_key_press(self, key: Any) -> None:
        now = time.monotonic()
        with self._lock:
            if self._is_alt(key):
                self._alt_pressed.add(str(key))
                return
            if self._is_ctrl(key):
                self._ctrl_pressed.add(str(key))
                return

            if self._alt_pressed and self._is_h(key):
                if not self._alt_h_held:
                    self._alt_h_held = True
                    self._toggle_pending = True
                return

            if self._alt_pressed and key == keyboard.Key.tab:
                self._queue.append(("shortcut", now, 1.0, "alt_tab"))
                return

            if self._ctrl_pressed:
                vk = getattr(key, "vk", None)
                if vk in SHORTCUT_VKS:
                    self._queue.append(("shortcut", now, 1.0, SHORTCUT_VKS[vk]))
                    return

            if key == keyboard.Key.esc:
                self._escape_pending = True
                return

            if key == keyboard.Key.tab and not self._ctrl_pressed:
                if not self._tab_held:
                    self._tab_held = True
                    self._tab_pending = True
                return

            if key == keyboard.Key.enter:
                self._queue.append(("enter", now, 1.0, ""))
            elif key in (keyboard.Key.backspace, keyboard.Key.delete):
                self._queue.append(("backspace", now, 1.0, ""))
            elif key not in (
                keyboard.Key.shift,
                keyboard.Key.shift_l,
                keyboard.Key.shift_r,
                keyboard.Key.caps_lock,
            ):
                # Never store key character or vk!
                self._queue.append(("key", now, 1.0, ""))

    def _on_key_release(self, key: Any) -> None:
        with self._lock:
            if self._is_alt(key):
                self._alt_pressed.discard(str(key))
                if not self._alt_pressed:
                    self._alt_h_held = False
                return
            if self._is_ctrl(key):
                self._ctrl_pressed.discard(str(key))
                return
            if self._is_h(key):
                self._alt_h_held = False
                return
            if key == keyboard.Key.tab:
                self._tab_held = False

    def _on_mouse_click(self, x: int, y: int, button: Any, pressed: bool) -> None:
        if self._on_mouse_event is not None and button == mouse.Button.left:
            try:
                self._on_mouse_event("down" if pressed else "up", int(x), int(y), 0)
            except Exception:
                pass
        with self._lock:
            if button == mouse.Button.left:
                self._interactive_mouse_q.append(("down" if pressed else "click", int(x), int(y), 0))
            if pressed:
                self._queue.append(("click", time.monotonic(), 1.0, ""))

    def _on_mouse_scroll(self, x: int, y: int, _dx: int, dy: int) -> None:
        if dy == 0:
            return
        if self._on_mouse_event is not None:
            try:
                self._on_mouse_event("wheel", int(x), int(y), int(dy))
            except Exception:
                pass
        with self._lock:
            self._interactive_mouse_q.append(("wheel", int(x), int(y), int(dy)))
            self._queue.append(("scroll", time.monotonic(), float(abs(dy)), ""))

    def _on_mouse_move(self, x: int, y: int) -> None:
        now = time.monotonic()
        if self._on_mouse_event is not None and (now - self._last_forward_move_ts) >= 0.016:
            self._last_forward_move_ts = now
            try:
                self._on_mouse_event("move", int(x), int(y), 0)
            except Exception:
                pass
        with self._lock:
            if (now - self._last_queue_move_ts) >= 0.025:
                self._last_queue_move_ts = now
                if self._interactive_mouse_q and self._interactive_mouse_q[-1][0] == "move":
                    self._interactive_mouse_q[-1] = ("move", int(x), int(y), 0)
                else:
                    self._interactive_mouse_q.append(("move", int(x), int(y), 0))
            if self._last_mouse_pos is None:
                self._last_mouse_pos = (float(x), float(y))
                return
            lx, ly = self._last_mouse_pos
            self._last_mouse_pos = (float(x), float(y))
            dist = math.hypot(x - lx, y - ly)
            if 0 < dist < 800:
                self._mouse_accum_px += dist
                if self._mouse_accum_px >= 600.0:
                    self._queue.append(("mouse_move", time.monotonic(), self._mouse_accum_px, ""))
                    self._mouse_accum_px = 0.0

    def drain(self) -> tuple[bool, list[tuple[str, float, float, str]]]:
        with self._lock:
            toggle = self._toggle_pending
            self._toggle_pending = False
            events = self._queue
            self._queue = []
        return toggle, events

    def drain_escape(self) -> bool:
        with self._lock:
            val = self._escape_pending
            self._escape_pending = False
        return val

    def drain_tab(self) -> bool:
        with self._lock:
            val = self._tab_pending
            self._tab_pending = False
        return val

    def drain_interactive_mouse(self) -> list[tuple[str, int, int, int]]:
        with self._lock:
            items = self._interactive_mouse_q
            self._interactive_mouse_q = []
        return items

    def start(self) -> None:
        if self._started:
            return
        self._started = True
        try:
            self._kb_listener = keyboard.Listener(
                on_press=self._on_key_press,
                on_release=self._on_key_release,
            )
            self._kb_listener.daemon = True
            self._kb_listener.start()
        except Exception:
            self._kb_listener = None

        try:
            self._mouse_listener = mouse.Listener(
                on_click=self._on_mouse_click,
                on_scroll=self._on_mouse_scroll,
                on_move=self._on_mouse_move,
            )
            self._mouse_listener.daemon = True
            self._mouse_listener.start()
        except Exception:
            self._mouse_listener = None

    def stop(self) -> None:
        self._started = False
        for listener in (self._kb_listener, self._mouse_listener):
            if listener is None:
                continue
            try:
                listener.stop()
            except Exception:
                pass
        self._kb_listener = None
        self._mouse_listener = None
