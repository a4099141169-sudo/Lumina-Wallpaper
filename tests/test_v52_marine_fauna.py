"""Phase 1 & 2 test suite for v5.2 Marine Fauna DLC (schema v17 -> v18)."""

from __future__ import annotations

import json
import re
from pathlib import Path

from core.save_manager import (
    BENTHIC_SLOTS_DEFAULT,
    BENTHIC_SLOTS_MAX,
    PELAGIC_SHOW_SLOTS_DEFAULT,
    PELAGIC_SHOW_SLOTS_MAX,
    SCHEMA_VERSION,
    SaveManager,
    migrate_v17_to_v18,
)
from core.simulation_engine import SimulationEngine
from tools.validate_catalog import validate_all

BASE_DIR = Path(__file__).resolve().parent.parent

_EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001F6FF"
    "\U0001F700-\U0001FAFF"
    "\U00002600-\U000027BF"
    "]+"
)


def _read_json(rel: str) -> dict:
    return json.loads((BASE_DIR / rel).read_text(encoding="utf-8"))


def test_v52_marine_fauna_pack_schema_and_non_pet_isolation() -> None:
    pack_path = BASE_DIR / "data" / "fish_packs" / "v52_marine_fauna.json"
    raw = pack_path.read_text(encoding="utf-8")
    assert "#000000" not in raw.lower()
    assert not _EMOJI_RE.search(raw)

    pack = json.loads(raw)
    items = pack["fish"]
    assert len(items) == 34

    valid_layers = {"benthic", "mid_glider", "pelagic_show"}
    valid_motions = {
        "crab_walk",
        "shrimp_hop",
        "garden_eel",
        "slow_glide",
        "beluga_cruise",
        "deep_whale",
    }
    valid_base_sprites = {
        "assets/fish/mf_base_shrimp.png",
        "assets/fish/mf_base_crab.png",
        "assets/fish/mf_base_garden_eel.png",
        "assets/fish/mf_base_turtle.png",
        "assets/fish/mf_base_manta.png",
        "assets/fish/mf_base_beluga.png",
        "assets/fish/mf_base_whale.png",
        "assets/fish/mf_base_dolphin.png",
    }

    shop_items = [x for x in items if not x.get("fusion_only")]
    fusion_items = [x for x in items if x.get("fusion_only")]
    assert len(shop_items) == 18
    assert len(fusion_items) == 16

    for it in items:
        assert it["pavilion"] == "marine_fauna"
        assert it["ecology_layer"] in valid_layers
        assert it["motion_profile"] in valid_motions
        assert it["base_sprite"] in valid_base_sprites
        tp = it["tint_palette"]
        assert isinstance(tp, dict) and tp.get("tint_hex", "").startswith("#")
        assert tp["tint_hex"].lower() != "#000000"
        assert it["drop"]["item_id"] and it["drop"]["item_name"]

    # Strictly separate from the 42 special pets
    pets_doc = _read_json("data/pets_catalog.json")
    pet_ids = {p["id"] for p in pets_doc["pets"]}
    assert len(pet_ids) == 42
    mf_ids = {x["id"] for x in items}
    assert mf_ids.isdisjoint(pet_ids)

    ok, errs, stats = validate_all(BASE_DIR)
    assert ok is True, errs
    assert stats["fish"] == 3534
    assert stats["pets"] == 42
    assert stats["recipes"] == 31


def test_v52_shop_vs_fusion_acquisition_and_full_lifecycle() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    sim.state["level"] = 150
    sim.state["shells"] = 100_000_000
    sim.state["star_pearls"] = 2000

    # Shop marine fauna buyable directly
    ok_buy, msg_buy, shrimp = sim.buy_fish("mf_t1_cherry_shrimp")
    assert ok_buy is True and shrimp is not None, msg_buy
    assert shrimp["quality"] is None and shrimp["quality_revealed"] is False

    # Fusion-only marine fauna blocked in shop
    ok_blk, msg_blk, _ = sim.buy_fish("mf_t4_smiling_beluga")
    assert ok_blk is False and "融合" in msg_blk

    # Fusion lab recipe crafts the smiling beluga
    rec = next(r for r in sim.fusion.recipes if r["result_species_id"] == "mf_t4_smiling_beluga")
    for iid in rec["ingredients"]:
        sim.state["inventory"][iid] = sim.state["inventory"].get(iid, 0) + 1
    ok_start, msg_start = sim.start_fusion(rec["id"])
    assert ok_start is True, msg_start
    pod = sim.state["fusion_pods"][-1]
    pod["remain_sec"] = 0.0
    pod["ready"] = True
    ok_claim, msg_claim, beluga = sim.claim_fusion(pod["pod_id"])
    assert ok_claim is True and beluga is not None, msg_claim
    assert beluga["species_id"] == "mf_t4_smiling_beluga"

    # Full blind-raise -> crown -> codex_v2 -> Mstar workshop -> reserve pool
    sim.rng.random = lambda: 0.01  # type: ignore[method-assign]
    shrimp["growth_exp"] = 99
    shrimp["feeding_cd_until"] = 0.0
    feed_res = sim.feed_fish(shrimp["uid"])
    assert feed_res["ok"] is True and feed_res["stage"] == 1
    assert shrimp["quality_revealed"] is True

    shrimp["drops_produced"] = 99
    shrimp["feeding_cd_until"] = 0.0
    sim.feed_fish(shrimp["uid"])
    assert shrimp["stage"] == 2
    assert shrimp["quality"] in sim.state["codex_v2"]["mf_t1_cherry_shrimp"]["crowned_qualities"]

    drop_id = sim.fish_by_id["mf_t1_cherry_shrimp"]["drop"]["item_id"]
    sim.state["inventory"][drop_id] = 10
    shrimp["upgrade_pity"] = 100
    ok_up, _msg_up, detail = sim.upgrade_fish_workshop(shrimp["uid"], mode="quality")
    assert ok_up is True and detail["success"] is True and shrimp["quality"] == "jade"

    assert sim.store_fish_in_reserve(shrimp["uid"])[0] is True
    assert any(f["uid"] == shrimp["uid"] for f in sim.state["reserve_pool"])
    assert sim.retrieve_fish_from_reserve(shrimp["uid"])[0] is True
    assert any(f["uid"] == shrimp["uid"] for f in sim.state["fish"])


def test_v52_independent_slots_expansion_and_all_four_guards() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    sim.state["level"] = 150
    sim.state["shells"] = 100_000_000
    sim.state["star_pearls"] = 500
    assert sim.unlock_tank("tank02_abyss")[0] is True
    assert sim.switch_tank("tank01_reef")[0] is True

    tid = "tank01_reef"
    assert sim.get_effective_benthic_cap(tid) == BENTHIC_SLOTS_DEFAULT == 3
    assert sim.get_effective_pelagic_show_cap(tid) == PELAGIC_SHOW_SLOTS_DEFAULT == 1
    base_fish_count = sim.count_tank_slots(tid)["fish"]

    # Fill 3 benthic slots without consuming regular fish slots
    for sid in ("mf_t1_cherry_shrimp", "mf_t1_crystal_red_shrimp", "mf_t1_fiddler_crab"):
        ok, msg, _ = sim.buy_fish(sid)
        assert ok is True, msg
    assert sim.count_tank_slots(tid)["fish"] == base_fish_count
    assert sim.count_tank_slots(tid)["benthic"] == 3

    # 4th benthic blocked until expanded
    ok_full, msg_full, _ = sim.buy_fish("mf_t1_spotted_garden_eel")
    assert ok_full is False and "底棲" in msg_full

    # Expand benthic 3 -> 4 -> 5 -> 6 (shells only), 7th rejected
    pearls_before = sim.state["star_pearls"]
    for expected in (4, 5, 6):
        sh_before = sim.state["shells"]
        ok_ex, _ = sim.expand_tank_capacity(tid, "benthic")
        assert ok_ex is True
        assert sim.get_effective_benthic_cap(tid) == expected
        assert sim.state["shells"] < sh_before
    assert sim.state["star_pearls"] == pearls_before
    assert sim.expand_tank_capacity(tid, "benthic")[0] is False

    # Now 4th benthic fits
    assert sim.buy_fish("mf_t1_spotted_garden_eel")[0] is True
    assert sim.count_tank_slots(tid)["benthic"] == 4

    # Fill 1 pelagic_show slot (dugong), does not consume fish slots
    assert sim.buy_fish("mf_t4_dugong")[0] is True
    assert sim.count_tank_slots(tid)["pelagic_show"] == 1
    assert sim.count_tank_slots(tid)["fish"] == base_fish_count
    ok_pfull, msg_pfull, _ = sim.buy_fish("mf_t5_bottlenose_dolphin")
    assert ok_pfull is False and "巡遊" in msg_pfull

    # Claim fusion guard MUST preserve ready pod when target slot is full
    rec = next(r for r in sim.fusion.recipes if r["result_species_id"] == "mf_t4_smiling_beluga")
    for iid in rec["ingredients"]:
        sim.state["inventory"][iid] = sim.state["inventory"].get(iid, 0) + 1
    assert sim.start_fusion(rec["id"])[0] is True
    pod = sim.state["fusion_pods"][-1]
    pod["remain_sec"] = 0.0
    pod["ready"] = True
    ok_cf_full, msg_cf_full, _ = sim.claim_fusion(pod["pod_id"])
    assert ok_cf_full is False and "巡遊" in msg_cf_full
    assert any(p["pod_id"] == pod["pod_id"] for p in sim.state["fusion_pods"])

    # Transfer guard respects destination pelagic_show_slots
    assert sim.switch_tank("tank02_abyss")[0] is True
    assert sim.buy_fish("mf_t6_humpback_calf")[0] is True
    assert sim.switch_tank("tank01_reef")[0] is True
    dugong_uid = next(f["uid"] for f in sim.state["fish"] if f["species_id"] == "mf_t4_dugong")
    ok_tr_full, msg_tr_full = sim.transfer_fish(dugong_uid, "tank02_abyss")
    assert ok_tr_full is False and "巡遊" in msg_tr_full

    # Reserve retrieve guard respects destination pelagic_show_slots
    assert sim.store_fish_in_reserve(dugong_uid)[0] is True
    ok_ret_full, msg_ret_full = sim.retrieve_fish_from_reserve(dugong_uid, "tank02_abyss")
    assert ok_ret_full is False and "巡遊" in msg_ret_full

    # Expand pelagic_show 1 -> 2 (shells + star_pearls), max 2
    sh_b, pr_b = sim.state["shells"], sim.state["star_pearls"]
    ok_pex, _ = sim.expand_tank_capacity("tank01_reef", "pelagic_show")
    assert ok_pex is True
    assert sim.get_effective_pelagic_show_cap("tank01_reef") == PELAGIC_SHOW_SLOTS_MAX == 2
    assert sim.state["shells"] < sh_b and sim.state["star_pearls"] < pr_b
    assert sim.expand_tank_capacity("tank01_reef", "pelagic_show")[0] is False

    # Now dugong returns and fusion beluga claims cleanly
    assert sim.retrieve_fish_from_reserve(dugong_uid, "tank01_reef")[0] is True
    assert sim.claim_fusion(pod["pod_id"])[0] is True
    assert sim.count_tank_slots("tank01_reef")["pelagic_show"] == 2

    # Mid-glider uses regular fish slot (not benthic or pelagic_show)
    before_fish = sim.count_tank_slots("tank01_reef")["fish"]
    assert sim.buy_fish("mf_t2_green_sea_turtle")[0] is True
    assert sim.count_tank_slots("tank01_reef")["fish"] == before_fish + 1


def test_v17_to_v18_migration_and_permanent_snapshot(tmp_path: Path) -> None:
    raw_v17 = {
        "schema_version": 17,
        "level": 35,
        "shells": 88888,
        "star_pearls": 12,
        "active_tank": "tank01_reef",
        "unlocked_tanks": ["tank01_reef", "tank02_abyss"],
        "tanks": {
            "tank01_reef": {
                "fish": [
                    {"uid": "f_1", "species_id": "t1_guppy_sun", "stage": 2, "quality": "prism", "quality_revealed": True}
                ],
                "equipped_pets": [],
                "equipped_decor": [],
                "water_quality": 98.0,
                "algae_level": 0.0,
                "pending_drops": [],
            },
            "tank02_abyss": {
                "fish": [
                    {"uid": "f_2", "species_id": "t2_clownfish_apricot", "stage": 1, "quality": "jade", "quality_revealed": True}
                ],
                "equipped_pets": [],
                "equipped_decor": [],
                "water_quality": 95.0,
                "algae_level": 1.0,
                "pending_drops": [],
            },
        },
        "reserve_pool": [
            {"uid": "r_1", "species_id": "t1_neon_tetra", "nickname": "阿霓", "stage": 2, "quality": "azure", "quality_revealed": True}
        ],
        "reserve_pool_cap": 50,
    }

    migrated_mem = migrate_v17_to_v18(raw_v17)
    assert migrated_mem["schema_version"] == 18
    assert migrated_mem["tanks"]["tank01_reef"]["benthic_slots"] == 3
    assert migrated_mem["tanks"]["tank01_reef"]["pelagic_show_slots"] == 1
    assert migrated_mem["tanks"]["tank02_abyss"]["benthic_slots"] == 3
    assert migrated_mem["tanks"]["tank02_abyss"]["pelagic_show_slots"] == 1
    assert migrated_mem["tanks"]["tank01_reef"]["fish"][0]["quality"] == "prism"
    assert migrated_mem["reserve_pool"][0]["nickname"] == "阿霓"

    save_path = tmp_path / "save.json"
    bdir = tmp_path / "backups"
    save_path.write_text(json.dumps(raw_v17, ensure_ascii=False), encoding="utf-8")

    mgr = SaveManager(save_path, backup_dir=bdir)
    loaded, src = mgr.load()
    assert src == "save.json" and loaded is not None
    assert loaded["schema_version"] == SCHEMA_VERSION == 18
    snaps = list(bdir.glob("save_pre_v18_snapshot_*.json"))
    assert len(snaps) == 1
    assert json.loads(snaps[0].read_text(encoding="utf-8"))["schema_version"] == 17

    # Permanent snapshot survives rolling backup rotation
    for i in range(8):
        loaded["shells"] = 5000 + i
        assert mgr.backup_to_appdata(loaded, backup_dir=bdir, max_keep=5)[0] is True
    assert snaps[0].is_file()
    assert len(list(bdir.glob("save_backup_*.json"))) <= 5


def test_v52_phase2_rendering_motions_recolor_and_ui() -> None:
    renderer = (BASE_DIR / "frontend" / "renderer.js").read_text(encoding="utf-8")
    mesh = (BASE_DIR / "frontend" / "pixi_mesh_animator.js").read_text(encoding="utf-8")
    particles = (BASE_DIR / "frontend" / "particles.js").read_text(encoding="utf-8")
    ui = (BASE_DIR / "frontend" / "ui_overlay.js").read_text(encoding="utf-8")
    css = (BASE_DIR / "frontend" / "style.css").read_text(encoding="utf-8")
    bridge = (BASE_DIR / "core" / "bridge_api.py").read_text(encoding="utf-8")

    # 1) Three-layer ecological stage & depth ordering
    assert "this.pelagicBgLayer = new PIXI.Container();" in renderer
    assert "this.benthicLayer = new PIXI.Container();" in renderer
    assert renderer.index("addChild(this.aquascape.backdropLayer)") < renderer.index("addChild(this.pelagicBgLayer)")
    assert renderer.index("addChild(this.pelagicBgLayer)") < renderer.index("addChild(this.fishLayer)")

    # 2) Six specialized motion profiles & DPI logical-height locks
    for token in ("shrimp_hop", "crab_walk", "garden_eel", "slow_glide", "beluga_cruise", "deep_whale"):
        assert token in mesh
        assert token in renderer
    assert "wagMul = s.float_bob ? 0.52 : 0.45" in mesh
    assert "ent.eelHideTimer = 1.5;" in renderer
    assert "25.0 + Math.random() * 15.0" in renderer
    assert "Math.max(36, Math.min(54" in mesh
    assert "Math.max(88, Math.min(118" in mesh
    assert "Math.max(72, Math.min(105" in mesh
    assert "isDeepWhale ? 0.78" in mesh

    # 3) Bubble ring, plankton motes, and passthrough pointer hover bridge
    assert "spawnBubbleRing(" in particles
    assert "spawnPlanktonMote(" in particles
    assert "onPointerHover" in bridge and "onPointerHover" in ui

    # 4) 7 base sprites soft-light recolor + gouache silhouette fallback
    assert "function buildMarineFaunaFallbackCanvas(" in renderer
    assert "_tintCanvasFromTexture(" in renderer
    assert "_getBaseSpriteStem(" in renderer

    # 5) UI ecology tags & 3-slot balance readouts
    for label in ("底棲", "慢活", "巡遊主秀", "海洋珍靈"):
        assert label in ui
    assert 'data-exp-kind="benthic"' in ui
    assert 'data-exp-kind="pelagic_show"' in ui
    assert ".eco-tag.eco-benthic" in css
    assert ".eco-tag.eco-mid-glider" in css
    assert ".eco-tag.eco-pelagic" in css

    # 6) Zero pure-black & zero shadowBlur code usage across modified frontend files
    for src in (renderer, mesh, particles, ui, css):
        assert "#000000" not in src.lower()
        assert ".shadowBlur" not in src

    assert (BASE_DIR / "version.txt").read_text(encoding="utf-8").strip() == "5.2.2"


def test_v52_archived_ocean_10_sprites_quality_and_manifest() -> None:
    from PIL import Image
    from core.bridge_api import AppCoordinator
    from tools.check_assets import inspect_image

    required_stems = (
        "mf_base_shrimp",
        "mf_base_crab",
        "mf_base_garden_eel",
        "mf_base_turtle",
        "mf_base_manta",
        "mf_base_beluga",
        "mf_base_whale",
        "mf_base_dolphin",
        "mf_t3_peacock_mantis_shrimp",
        "mf_t3_pink_dumbo_octopus",
    )
    fish_dir = BASE_DIR / "assets" / "fish"
    for stem in required_stems:
        p = fish_dir / f"{stem}.png"
        assert p.is_file(), f"Missing archived sprite: {p}"
        with Image.open(p) as im:
            assert im.mode == "RGBA", f"{stem} must be RGBA"
        warns = inspect_image(p, requires_alpha=True)
        assert not warns, f"Quality warnings on {stem}: {warns}"

    # Verify dolphin species point to mf_base_dolphin.png
    pack = _read_json("data/fish_packs/v52_marine_fauna.json")
    by_id = {f["id"]: f for f in pack["fish"]}
    assert by_id["mf_t5_bottlenose_dolphin"]["base_sprite"] == "assets/fish/mf_base_dolphin.png"
    assert by_id["mf_t4_amazon_pink_dolphin"]["base_sprite"] == "assets/fish/mf_base_dolphin.png"
    assert by_id["mf_t5_pygmy_orca"]["base_sprite"] == "assets/fish/mf_base_dolphin.png"
    assert not by_id["mf_t3_pink_dumbo_octopus"].get("prefer_fallback_when_base_only")

    # Verify asset scanner discovers all 10 marine fauna sprites & renderer preloads mf_base_*
    coord = AppCoordinator(
        BASE_DIR,
        {"vx": 0, "vy": 0, "vw": 1920, "vh": 1080, "safeBottom": 64},
        asset_base_url="http://127.0.0.1:0",
    )
    manifest = coord.scan_asset_manifest()
    for stem in required_stems:
        assert stem in manifest, f"{stem} missing from scan_asset_manifest()"

    renderer = (BASE_DIR / "frontend" / "renderer.js").read_text(encoding="utf-8")
    assert 'if (key.startsWith("mf_base_")) rawTargets.push(key);' in renderer
    assert "const isIdentity = Boolean(tp.identity)" in renderer


def test_v52_all_24_derived_variant_sprites_quality_and_manifest() -> None:
    from PIL import Image
    from core.bridge_api import AppCoordinator
    from tools.check_assets import inspect_image

    variant_ids = (
        "mf_t1_cherry_shrimp",
        "mf_t1_crystal_red_shrimp",
        "mf_t1_golden_shrimp",
        "mf_t2_blue_bolt_shrimp",
        "mf_t2_sulawesi_shrimp",
        "mf_t5_ornate_spiny_lobster",
        "mf_t1_pink_hermit_shell",
        "mf_t3_mini_coconut_crab",
        "mf_t4_sakura_spider_crab",
        "mf_t5_crystal_king_crab",
        "mf_t2_splendid_garden_eel",
        "mf_t2_starback_turtle",
        "mf_t3_hawksbill_turtle",
        "mf_t4_albino_gold_turtle",
        "mf_t6_coral_guardian_turtle",
        "mf_t3_spotted_eagle_ray",
        "mf_t5_aurora_manta",
        "mf_t4_dugong",
        "mf_t5_arctic_narwhal",
        "mf_t6_starlight_beluga",
        "mf_t4_amazon_pink_dolphin",
        "mf_t5_pygmy_orca",
        "mf_t6_deep_blue_whale",
        "mf_t6_nebula_narwhal",
    )
    fish_dir = BASE_DIR / "assets" / "fish"
    for sid in variant_ids:
        p = fish_dir / f"{sid}.png"
        assert p.is_file(), f"Missing variant sprite: {p}"
        with Image.open(p) as im:
            assert im.mode == "RGBA", f"{sid} must be RGBA"
        warns = inspect_image(p, requires_alpha=True)
        assert not warns, f"Quality warnings on {sid}: {warns}"

    coord = AppCoordinator(
        BASE_DIR,
        {"vx": 0, "vy": 0, "vw": 1920, "vh": 1080, "safeBottom": 64},
        asset_base_url="http://127.0.0.1:0",
    )
    manifest = coord.scan_asset_manifest()
    for sid in variant_ids:
        assert sid in manifest, f"{sid} missing from scan_asset_manifest()"


def test_v52_modals_anchored_to_primary_monitor() -> None:
    css = (BASE_DIR / "frontend" / "style.css").read_text(encoding="utf-8")
    ui = (BASE_DIR / "frontend" / "ui_overlay.js").read_text(encoding="utf-8")

    update_match = re.search(r"#update-modal\s*\{([^}]+)\}", css)
    assert update_match, "#update-modal block missing"
    update_block = update_match.group(1)
    assert "inset: 0" not in update_block
    for prop in ("var(--pm-left)", "var(--pm-top)", "var(--pm-width)", "var(--pm-height)"):
        assert prop in update_block, f"{prop} missing from #update-modal"

    offline_match = re.search(r"#offline-modal\s*,\s*#v51-welcome-modal\s*\{([^}]+)\}", css)
    assert offline_match, "#offline-modal, #v51-welcome-modal block missing"
    offline_block = offline_match.group(1)
    assert "inset: 0" not in offline_block
    for prop in ("var(--pm-left)", "var(--pm-top)", "var(--pm-width)", "var(--pm-height)"):
        assert prop in offline_block, f"{prop} missing from #offline-modal, #v51-welcome-modal"

    open_fn_match = re.search(r"function openUpdateModal\(info(?:,\s*mode)?\)\s*\{([\s\S]*?)\n    \}", ui)
    assert open_fn_match, "openUpdateModal missing"
    assert "if (lastEnv) applyScreenLayout(lastEnv);" in open_fn_match.group(1)


def test_v52_all_34_marine_fauna_runtime_update_visual_in_node() -> None:
    """Actually execute FishMeshEntity.updateVisual() in Node.js for all 34 fauna species."""
    import subprocess

    js_script = r"""
const fs = require("fs");
const vm = require("vm");
const path = require("path");

function makePoint(x, y) { return { x: x || 0, y: y || 0, set(a, b) { this.x = a; this.y = b; } }; }
function makeScale() { return { x: 1, y: 1, set(a, b) { this.x = a; this.y = b === undefined ? a : b; } }; }
function makeTex(w, h) {
  return {
    width: w || 256,
    height: h || 192,
    valid: true,
    baseTexture: { destroyed: false, width: w || 256, height: h || 192 }
  };
}
class Container {
  constructor() { this.children = []; this.position = makePoint(); this.scale = makeScale(); this.visible = true; this.alpha = 1; }
  addChild(c) { this.children.push(c); return c; }
  addChildAt(c, idx) { this.children.splice(idx, 0, c); return c; }
  getChildIndex(c) { return this.children.indexOf(c); }
  destroy() {}
}
class Sprite extends Container {
  constructor(tex) {
    super();
    this.texture = tex || makeTex();
    this.anchor = makePoint();
    this.rotation = 0;
    this.tint = 0xffffff;
    this.width = this.texture.width;
    this.height = this.texture.height;
    this.mask = null;
  }
}
class SimpleRope extends Container {
  constructor(tex, pts) {
    super();
    this.texture = tex || makeTex();
    this.points = pts || [];
    this.rotation = 0;
    this.tint = 0xffffff;
    this.autoUpdate = true;
    this.shader = { uniforms: { uSampler: this.texture }, uvMatrix: { texture: this.texture }, _colorDirty: false };
    this.geometry = { _width: this.texture.height, update() {}, invalidate() {} };
  }
}
class Graphics extends Container {
  clear() { return this; }
  beginFill() { return this; }
  endFill() { return this; }
  drawRect() { return this; }
}
const mockCanvas = {
  width: 0, height: 0,
  getContext() {
    const grad = { addColorStop() {} };
    return {
      save() {}, restore() {}, clearRect() {}, fillRect() {}, strokeRect() {},
      beginPath() {}, closePath() {},
      moveTo() {}, lineTo() {}, quadraticCurveTo() {}, bezierCurveTo() {},
      arc() {}, ellipse() {}, rect() {}, roundRect() {}, fill() {}, stroke() {}, setLineDash() {},
      translate() {}, rotate() {}, scale() {},
      createLinearGradient() { return grad; }, createRadialGradient() { return grad; },
      fillStyle: "", strokeStyle: "", lineWidth: 1, lineCap: "", lineJoin: ""
    };
  }
};
const sandbox = {
  globalThis: null,
  document: { createElement() { return mockCanvas; } },
  Math, Number, Object, Array, String, Boolean, Date, console,
  PIXI: {
    Container, Sprite, SimpleRope, Graphics,
    Point: function(x, y) { return makePoint(x, y); },
    Texture: { from() { return makeTex(64, 64); } },
    BLEND_MODES: { ADD: 1, NORMAL: 0 },
    MeshGeometry: function() {},
    Filter: function() {}
  }
};
sandbox.globalThis = sandbox;
const meshCode = fs.readFileSync(path.join(process.argv[1], "frontend", "pixi_mesh_animator.js"), "utf8");
vm.runInNewContext(meshCode, sandbox, { filename: "pixi_mesh_animator.js" });

const pack = JSON.parse(fs.readFileSync(path.join(process.argv[1], "data", "fish_packs", "v52_marine_fauna.json"), "utf8"));
const variants = ["normal", "shiny", "crystal"];
let checks = 0;
for (const spec of pack.fish) {
  for (const variant of variants) {
    for (const stage of [0, 1, 2, 3]) {
      const ent = new sandbox.LuminaMesh.FishMeshEntity(spec.id + "_" + variant + "_" + stage, spec, makeTex(512, 512), 134, 14);
      ent.variant = variant;
      ent.stage = stage;
      ent.quality = "prism";
      ent.qualityRevealed = stage >= 1;
      ent.x = 640;
      ent.y = 520;
      ent.burrowX = 640;
      ent.burrowSandY = 980;
      ent.hungry = stage === 0;
      ent.feedingCdUntil = stage === 1 ? 9999999999 : 0;
      ent.isSelected = stage === 3;
      ent.keystrokeFlash = stage === 2 ? 0.25 : 0;
      ent.clawWaveActive = 0.4;
      ent.hopProgress = 0.5;
      ent.hopHeight = 14;
      ent.glidePhase = 1.1;
      ent.glideStroke = 0.7;
      ent.stepPhase = 2.4;
      ent.stepTilt = 0.08;
      ent.gaitState = spec.motion_profile === "shrimp_hop" ? "hop" : "scurry";
      for (const emerge of [0.0, 0.5, 1.0]) {
        ent.eelEmerge = emerge;
        ent.updateVisual(12.34, 0.016, 1.0, 1.1, 1000, emerge === 0.5);
        if (!Number.isFinite(ent.container.position.x) || !Number.isFinite(ent.container.position.y)) {
          throw new Error("Non-finite position for " + spec.id);
        }
        if (ent.eelSprite && (!Number.isFinite(ent.eelSprite.alpha) || !Number.isFinite(ent.eelSprite.scale.x))) {
          throw new Error("Non-finite eelSprite for " + spec.id);
        }
        checks++;
      }
      ent.destroy();
    }
  }
}
console.log("NODE_FAUNA_OK:" + pack.fish.length + ":" + checks);
"""
    res = subprocess.run(
        ["node", "-e", js_script, str(BASE_DIR)],
        capture_output=True,
        text=True,
        timeout=30,
        check=True,
    )
    assert "NODE_FAUNA_OK:34:1224" in res.stdout, res.stdout + res.stderr

    renderer = (BASE_DIR / "frontend" / "renderer.js").read_text(encoding="utf-8")
    assert "this.viewportScale = 1.0;" in renderer
    assert "doneExit = this._updateFishKinematics(ent, stepDt, nowSec, speedBoost, true, updateVisuals);" in renderer
    assert "catch (_fishErr)" in renderer
    assert "catch (_petErr)" in renderer
    assert "catch (_fxErr)" in renderer
    # Garden eel left/right facing & floating pet (seahorse etc.) swim-direction facing
    mesh = (BASE_DIR / "frontend" / "pixi_mesh_animator.js").read_text(encoding="utf-8")
    assert "this.eelLookTimer" in mesh
    assert "const initDir = Math.random() < 0.5 ? 1 : -1;" in mesh
    assert "ent.eelLookTimer" in renderer
    assert "const isSymmetricFloater = /^(pet_jelly_|pet_orb_spirit)/.test(pent.id);" in renderer
    assert "if (!isSymmetricFloater && Math.abs(dvx) > 2.5)" in renderer
    assert "pent.visualFacing" in renderer
    # Dedicated gaits: crab stop-go sidestep, shrimp graze+parabolic hop, turtle/ray stroke-and-glide
    assert 'if (mp === "crab_walk")' in renderer
    assert 'if (mp === "shrimp_hop")' in renderer
    assert 'if (mp === "slow_glide")' in renderer
    assert "ent.crabSidestep" in renderer
    assert "ent.glideStroke" in renderer
    assert "ent.gaitState" in renderer
    assert 'if (mp === "crab_walk")' in mesh
    assert 'else if (mp === "shrimp_hop")' in mesh
    assert 'tpl === "fauna_turtle" ? 0.14 : 1.0' in mesh


def test_tab_hotkey_cycles_unlocked_tanks_and_respects_alt_tab() -> None:
    from pynput import keyboard
    from core.bridge_api import AppCoordinator, BridgeApi
    from core.input_engine import GlobalInputListener

    listener = GlobalInputListener(on_toggle_mode=lambda: None)
    # Plain Tab queues drain_tab() once while held
    listener._on_key_press(keyboard.Key.tab)
    listener._on_key_press(keyboard.Key.tab)
    assert listener.drain_tab() is True
    assert listener.drain_tab() is False
    listener._on_key_release(keyboard.Key.tab)

    # Alt+Tab preserves shortcut and does NOT trigger tank cycle
    listener._on_key_press(keyboard.Key.alt_l)
    listener._on_key_press(keyboard.Key.tab)
    assert listener.drain_tab() is False
    _toggle, evs = listener.drain()
    assert any(ev[0] == "shortcut" and ev[3] == "alt_tab" for ev in evs)
    listener._on_key_release(keyboard.Key.tab)
    listener._on_key_release(keyboard.Key.alt_l)

    # Ctrl+Tab does NOT trigger tank cycle
    listener._on_key_press(keyboard.Key.ctrl_l)
    listener._on_key_press(keyboard.Key.tab)
    assert listener.drain_tab() is False
    listener._on_key_release(keyboard.Key.tab)
    listener._on_key_release(keyboard.Key.ctrl_l)

    # BridgeApi.cycle_tank() behavior (isolated from live save.json)
    coord = AppCoordinator(
        BASE_DIR,
        {"vx": 0, "vy": 0, "vw": 1920, "vh": 1080, "safeBottom": 64},
        asset_base_url="http://127.0.0.1:0",
    )
    coord.save_mgr.save = lambda _state: True  # type: ignore[method-assign]
    coord.sim.state["unlocked_tanks"] = ["tank01_reef"]
    coord.sim.state["active_tank"] = "tank01_reef"
    api = BridgeApi(coord)

    # Single tank unlocked -> friendly guidance
    r1 = api.cycle_tank()
    assert r1["ok"] is False and "Tab" in r1["msg"]

    # Unlock second tank -> cycles forward & backward cleanly
    coord.sim.state["level"] = 30
    coord.sim.state["shells"] = 1_000_000
    assert coord.sim.unlock_tank("tank02_abyss")[0] is True
    assert coord.sim.switch_tank("tank01_reef")[0] is True

    r2 = api.cycle_tank(1)
    assert r2["ok"] is True and r2["tank_id"] == "tank02_abyss"
    assert "2/2" in r2["msg"]
    r3 = api.cycle_tank(1)
    assert r3["ok"] is True and r3["tank_id"] == "tank01_reef"
    assert "1/2" in r3["msg"]
    r4 = api.cycle_tank(-1)
    assert r4["ok"] is True and r4["tank_id"] == "tank02_abyss"

    ui = (BASE_DIR / "frontend" / "ui_overlay.js").read_text(encoding="utf-8")
    assert "onNativeTab()" in ui
    assert "handleTabTankSwitch(" in ui
    assert '["Tab", "互動模式快速切換已解鎖水箱"]' in ui


def test_tiered_backup_retention_and_no_rescan_button(tmp_path: Path) -> None:
    from datetime import datetime

    ui = (BASE_DIR / "frontend" / "ui_overlay.js").read_text(encoding="utf-8")
    assert "btn-rescan-assets" not in ui
    assert "重掃素材" not in ui

    bdir = tmp_path / "backups"
    bdir.mkdir()
    mgr = SaveManager(tmp_path / "save.json", backup_dir=bdir)

    def _touch(name: str) -> Path:
        p = bdir / name
        p.write_text('{"ok":true}', encoding="utf-8")
        return p

    # Permanent & latest files that MUST never be deleted
    perm_v17 = _touch("save_pre_v17_snapshot_20261101_000000.json")
    perm_v18 = _touch("save_pre_v18_snapshot_20261201_000000.json")
    perm_guard = _touch("save_reserve_guard_20261115_000000.json")
    latest = _touch("save_backup.json")

    # Today (2027-01-01): 2 backups in same 5-min bucket + 1 in next 5-min bucket
    t_dup_old = _touch("save_backup_20270101_010100.json")
    t_dup_new = _touch("save_backup_20270101_010400.json")
    t_next = _touch("save_backup_20270101_010500.json")

    # Yesterday (2026-12-31): 24 hourly backups -> compact to exactly 6 (one per 4h block)
    for hh in range(24):
        _touch(f"save_backup_20261231_{hh:02d}1500.json")

    # 15 days ago (2026-12-17): 12 backups (every 2 hours) -> compact to exactly 6
    for hh in range(0, 24, 2):
        _touch(f"save_backup_20261217_{hh:02d}0000.json")

    # 30 days ago (2026-12-02): 2 backups in distinct 4h blocks -> keep both
    d30_a = _touch("save_backup_20261202_020000.json")
    d30_b = _touch("save_backup_20261202_220000.json")

    # 31 days ago (2026-12-01) & 45 days ago -> all deleted
    d31 = _touch("save_backup_20261201_235959.json")
    d45 = _touch("save_backup_20261117_120000.json")

    now_ref = datetime(2027, 1, 1, 1, 35, 0)
    res = mgr.prune_tiered_backups(backup_dir=bdir, now_dt=now_ref)
    assert res["kept"] == 2 + 6 + 6 + 2
    assert res["deleted"] == 1 + 18 + 6 + 2

    # Permanent snapshots untouched
    for p in (perm_v17, perm_v18, perm_guard, latest):
        assert p.is_file()

    # Today keeps latest per 5-min slot
    assert not t_dup_old.exists()
    assert t_dup_new.is_file()
    assert t_next.is_file()

    # Yesterday keeps exact latest hour of each 4-hour block
    y_kept = sorted(p.name for p in bdir.glob("save_backup_20261231_*.json"))
    assert y_kept == [
        "save_backup_20261231_031500.json",
        "save_backup_20261231_071500.json",
        "save_backup_20261231_111500.json",
        "save_backup_20261231_151500.json",
        "save_backup_20261231_191500.json",
        "save_backup_20261231_231500.json",
    ]
    assert len(list(bdir.glob("save_backup_20261217_*.json"))) == 6
    assert d30_a.is_file() and d30_b.is_file()
    assert not d31.exists() and not d45.exists()

    # Midnight rollover via backup_to_appdata() compacts previous day's 5-min backups to <= 6
    sample_state = {"schema_version": SCHEMA_VERSION, "level": 15, "shells": 12345}
    for mm in (0, 5, 10, 15, 20, 25, 30):
        ok, _ = mgr.backup_to_appdata(sample_state, backup_dir=bdir, now_dt=datetime(2027, 1, 1, 23, mm, 0))
        assert ok is True
    # Next day 00:05 triggers compaction of 2027-01-01 down to <= 6 (01:xx + 23:xx -> 2 blocks)
    ok_next, _ = mgr.backup_to_appdata(sample_state, backup_dir=bdir, now_dt=datetime(2027, 1, 2, 0, 5, 0))
    assert ok_next is True
    jan1_kept = sorted(p.name for p in bdir.glob("save_backup_20270101_*.json"))
    assert len(jan1_kept) == 2
    assert jan1_kept[-1] == "save_backup_20270101_233000.json"


def test_v52_dynamic_fusion_level_gate_and_tropical_calibration() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    # Lv.3 early player can NEVER pull high-level endgame fish from dynamic 3-item matrix
    sim.state["level"] = 3
    pool_low, cap_low = sim._get_dynamic_fusion_pool(["pearl_silver_mini", "pearl_silver_mini", "pearl_silver_mini"])
    assert cap_low == 18
    assert pool_low and all(int(f.get("unlock_level", 1)) <= cap_low for f in pool_low)

    sim.state["inventory"]["pearl_silver_mini"] = 3
    ok, msg = sim.start_dynamic_fusion(["pearl_silver_mini", "pearl_silver_mini", "pearl_silver_mini"])
    assert ok is True, msg
    res_sid = sim.state["fusion_pods"][-1]["result_species_id"]
    assert int(sim.fish_by_id[res_sid].get("unlock_level", 1)) <= cap_low

    # High-level player unlocks full pool
    sim.state["level"] = 120
    pool_hi, cap_hi = sim._get_dynamic_fusion_pool()
    assert cap_hi == 128
    assert len(pool_hi) > len(pool_low)

    # Tropical extended pack has zero early-level expensive outliers
    trop = _read_json("data/fish_packs/v20_tropical_extended.json")
    outliers = [
        f["id"]
        for f in trop["fish"]
        if int(f.get("unlock_level", 1)) <= 15 and int((f.get("cost") or {}).get("shells", 0)) > 20000
    ]
    assert outliers == [], f"Uncalibrated tropical outliers: {outliers}"


def test_v52_webp_asset_pipeline_and_newer_mtime_priority(tmp_path: Path) -> None:
    import os
    import time
    import urllib.request
    from PIL import Image, ImageDraw
    from core.asset_server import LocalAssetServer
    from core.bridge_api import AppCoordinator
    from tools.build_release import _copy_optimized_assets

    import shutil

    src_assets = tmp_path / "src_assets"
    dst_assets = tmp_path / "dst_assets"
    fish_src = src_assets / "fish"
    fish_src.mkdir(parents=True)
    png_path = fish_src / "sample_webp_fish.png"
    shutil.copy2(BASE_DIR / "assets" / "fish" / "mf_t1_cherry_shrimp.png", png_path)

    st = _copy_optimized_assets(src_assets, dst_assets, use_webp=True, webp_quality=90)
    assert st["converted"] == 1
    webp_out = dst_assets / "fish" / "sample_webp_fish.webp"
    assert webp_out.is_file()
    assert webp_out.stat().st_size < png_path.stat().st_size * 0.25
    with Image.open(webp_out) as wim:
        assert wim.mode == "RGBA"
        assert max(wim.size) <= 512

    # LocalAssetServer serves .webp directly with Content-Type: image/webp
    proj = tmp_path / "proj"
    (proj / "frontend").mkdir(parents=True)
    (proj / "assets" / "fish").mkdir(parents=True)
    target_webp = proj / "assets" / "fish" / "sample_webp_fish.webp"
    target_webp.write_bytes(webp_out.read_bytes())
    srv = LocalAssetServer(proj, cache_dir=tmp_path / "cache")
    port = srv.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/opt-asset/fish/sample_webp_fish.webp", timeout=3.0) as resp:
            assert resp.status == 200
            assert resp.headers.get("Content-Type") == "image/webp"
            assert resp.read() == target_webp.read_bytes()
    finally:
        srv.stop()

    # scan_asset_manifest prefers newer mtime between .png and .webp
    coord = AppCoordinator.__new__(AppCoordinator)
    coord.base_dir = proj
    coord.manifest_path = proj / "data" / "assets_manifest.json"
    coord.asset_base_url = f"http://127.0.0.1:{port}"
    target_png = proj / "assets" / "fish" / "sample_webp_fish.png"
    target_png.write_bytes(png_path.read_bytes())
    now = time.time()
    os.utime(target_png, (now - 10, now - 10))
    os.utime(target_webp, (now + 10, now + 10))
    m1 = coord.scan_asset_manifest()
    assert "sample_webp_fish.webp" in m1["sample_webp_fish"]

    os.utime(target_png, (now + 30, now + 30))
    m2 = coord.scan_asset_manifest()
    assert "sample_webp_fish.png" in m2["sample_webp_fish"]


def test_v52_recent_fish_pngs_zero_warnings() -> None:
    from tools.check_assets import inspect_image

    for fname in (
        "ocean_kingdom_084.png",
        "mf_t1_fiddler_crab.png",
        "mf_t1_spotted_garden_eel.png",
        "mf_t2_green_sea_turtle.png",
    ):
        p = BASE_DIR / "assets" / "fish" / fname
        assert p.is_file(), f"Missing {p}"
        warns = inspect_image(p, requires_alpha=True)
        assert not warns, f"Warnings on {fname}: {warns}"



