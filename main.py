import json
import streamlit as st
import streamlit.components.v1 as components

from game_engine import (
    GOAL,
    GRID_SIZE,
    SLEEP_TRAPS,
    STARTERS,
    TYPE_META,
    WILD_TYPES,
    ZONE_STYLES,
    new_journey_state,
    sprite_url,
    total_maps_for,
    zone_at,
)

st.set_page_config(page_title="Holiday Pocket Journey", page_icon="🎄", layout="centered")

LEVEL_WILD_POOLS = [
    {
        "pidgey": {"name": "Pidgey", "emoji": "🕊️", "id": 16, "zone": "meadow"},
        "geodude": {"name": "Geodude", "emoji": "🪨", "id": 74, "zone": "rock"},
        "magikarp": {"name": "Magikarp", "emoji": "🐟", "id": 129, "zone": "water"},
        "zapdos": {"name": "Zapdos", "emoji": "⚡", "id": 145, "zone": "storm"},
    },
    {
        "beedrill": {"name": "Beedrill", "emoji": "🐝", "id": 15, "zone": "meadow"},
        "graveler": {"name": "Graveler", "emoji": "⛰️", "id": 75, "zone": "rock"},
        "goldeen": {"name": "Goldeen", "emoji": "🐠", "id": 118, "zone": "water"},
        "electabuzz": {"name": "Electabuzz", "emoji": "🔌", "id": 125, "zone": "storm"},
    },
]

LEVEL_GOALS = [
    [("pidgey", 2), ("geodude", 1), ("magikarp", 1), ("zapdos", 1)],
    [("beedrill", 2), ("graveler", 1), ("goldeen", 1), ("electabuzz", 1)],
]


def init_state() -> dict:
    journey = st.session_state.get("journey")
    if not isinstance(journey, dict) or journey.get("starter") not in STARTERS:
        journey = new_journey_state(starter="Bulbasaur", started=False)
        st.session_state.journey = journey
    st.session_state.setdefault("selected_type", "grass")
    return journey


def starters_by_type() -> dict[str, list[str]]:
    grouped: dict[str, list[str]] = {}
    for name, info in STARTERS.items():
        grouped.setdefault(info["type_key"], []).append(name)
    return grouped


def render_home_screen() -> None:
    st.markdown("### 🎄 Holiday Pocket Journey")
    st.caption("❄️ Tap a type emoji, then pick any Gen 1 Pokémon to evolve twice before Christmas!")

    grouped = starters_by_type()
    type_keys = [k for k in TYPE_META if k in grouped]

    cols = st.columns(7, gap="small")
    for idx, t_key in enumerate(type_keys):
        meta = TYPE_META[t_key]
        with cols[idx % 7]:
            if st.button(meta["emoji"], key=f"type_{t_key}", help=meta["label"], use_container_width=True):
                st.session_state.selected_type = t_key
                st.rerun()

    active_type = st.session_state.get("selected_type", "grass")
    if active_type not in grouped:
        active_type = type_keys[0]
    meta = TYPE_META[active_type]

    st.markdown(f"#### 🎁 {meta['emoji']} {meta['label']} Evolvers ({len(grouped[active_type])})")
    names = grouped[active_type]
    for i in range(0, len(names), 3):
        row_names = names[i : i + 3]
        row_cols = st.columns(len(row_names), gap="small")
        for col, name in zip(row_cols, row_names):
            info = STARTERS[name]
            s0, s1, s2 = info["stages"][0], info["stages"][1], info["stages"][2]
            with col:
                st.image(sprite_url(s0["id"]), use_container_width=True)
                st.markdown(f"**{name}**")
                st.caption(f"🎄 {s0['name']} → {s1['name']} → {s2['name']}")
                if st.button(f"Pick {name}", key=f"pick_{name}", use_container_width=True):
                    st.session_state.journey = new_journey_state(starter=name, started=True)
                    st.rerun()


def build_canvas_payload(starter_name: str) -> dict:
    info = STARTERS[starter_name]
    stages = [
        {
            "id": stage["id"],
            "name": stage["name"],
            "sprite": sprite_url(stage["id"]),
            "map_index": min(idx, max(0, len(info["stages"]) - 2)),
        }
        for idx, stage in enumerate(info["stages"])
    ]

    zone_grid = [[zone_at((r, c)) for c in range(GRID_SIZE)] for r in range(GRID_SIZE)]
    wild_pools = [
        {k: {**v, "sprite": sprite_url(v["id"])} for k, v in pool.items()}
        for pool in LEVEL_WILD_POOLS
    ]
    fallback_wild = {k: {**v, "sprite": sprite_url(v["id"])} for k, v in WILD_TYPES.items()}
    trap_payload = {k: {**v, "sprite": sprite_url(v["id"])} for k, v in SLEEP_TRAPS.items()}

    clamped_goal = []
    total_cap = 0
    for k, v in GOAL.items():
        allowed = max(0, min(5, int(v), 5 - total_cap))
        if allowed > 0:
            clamped_goal.append([k, allowed])
            total_cap += allowed

    return {
        "starter_name": starter_name,
        "type_emoji": info["type_emoji"],
        "color": info["color"],
        "grid_size": GRID_SIZE,
        "level_goals": LEVEL_GOALS,
        "fallback_goal": clamped_goal or [["pidgey", 2], ["magikarp", 1]],
        "maps_total": total_maps_for(starter_name),
        "stages": stages,
        "zone_grid": zone_grid,
        "zone_styles": ZONE_STYLES,
        "wild_pools": wild_pools,
        "fallback_wild": fallback_wild,
        "sleep_traps": trap_payload,
    }


def render_canvas_game(starter_name: str) -> None:
    payload_json = json.dumps(build_canvas_payload(starter_name))

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
      <style>
        * {{ box-sizing: border-box; touch-action: manipulation; }}
        body {{ margin: 0; padding: 4px; font-family: system-ui, -apple-system, sans-serif; background: transparent; color: #0f172a; }}
        .hud {{
          background: linear-gradient(180deg, #ffffff 0%, #f0fdf4 100%);
          border: 3px solid #16a34a;
          border-radius: 16px;
          padding: 8px 10px;
          margin-bottom: 8px;
          box-shadow: 0 3px 12px rgba(22, 101, 52, 0.14);
        }}
        .hud-top {{ display: flex; align-items: center; gap: 8px; margin-bottom: 6px; }}
        .hud-sprite {{ width: 44px; height: 44px; object-fit: contain; flex-shrink: 0; }}
        .hud-title {{ font-weight: 900; font-size: 14px; color: #14532d; }}
        .hud-msg {{ font-size: 12px; color: #334155; }}
        .goals {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(64px, 1fr)); gap: 6px; }}
        .goal-chip {{ background: #fef2f2; border: 1.5px solid #fca5a5; border-radius: 10px; text-align: center; padding: 4px 2px; font-size: 12px; font-weight: 800; }}
        .goal-chip.done {{ background: #bbf7d0; border-color: #16a34a; }}
        .canvas-wrap {{
          position: relative;
          width: 100%;
          max-width: 520px;
          margin: 0 auto 10px auto;
          border-radius: 18px;
          overflow: hidden;
          border: 4px solid #dc2626;
          box-shadow: 0 0 0 3px #16a34a;
          background: #fff;
        }}
        canvas {{ display: block; width: 100%; height: auto; }}
        .evo-overlay {{
          display: none;
          position: absolute;
          inset: 0;
          background: radial-gradient(circle, #14532d 0%, #0f172a 65%, #020617 100%);
          z-index: 20;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          color: #fff;
          text-align: center;
          padding: 18px;
        }}
        .evo-overlay.active {{ display: flex; }}
        .evo-stage {{ position: relative; width: 220px; height: 220px; display: flex; align-items: center; justify-content: center; margin-bottom: 12px; }}
        .evo-rings {{
          position: absolute;
          inset: 8px;
          border-radius: 50%;
          background: repeating-conic-gradient(
            from 0deg,
            rgba(250,204,21,0.38) 0deg 12deg,
            rgba(220,38,38,0.28) 12deg 24deg,
            transparent 24deg 36deg
          );
          animation: spinRays 2.4s linear infinite;
        }}
        .evo-sprite {{ position: relative; z-index: 2; width: 170px; height: 170px; object-fit: contain; transition: transform 0.25s ease, filter 0.25s ease; }}
        .evo-sprite.silhouette {{ filter: brightness(0) invert(1) drop-shadow(0 0 18px #fef08a); }}
        .evo-sprite.pulse {{ transform: scale(1.18); filter: brightness(2.6) drop-shadow(0 0 28px #fde047); }}
        .evo-sprite.revealed {{ transform: scale(1.08); filter: brightness(1) drop-shadow(0 0 26px #4ade80); }}
        .evo-caption {{ font-size: 20px; font-weight: 900; }}
        .evo-sub {{ font-size: 13px; color: #fde047; margin-top: 6px; min-height: 18px; }}
        @keyframes spinRays {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
        .dpad {{ display: grid; grid-template-columns: repeat(3, 68px); grid-template-rows: repeat(2, 60px); gap: 8px; justify-content: center; margin: 6px auto; }}
        .dpad button {{
          border: 2px solid #16a34a;
          border-radius: 14px;
          background: #fef2f2;
          font-size: 24px;
          font-weight: 800;
          cursor: pointer;
          box-shadow: 0 3px 0 #dc2626;
        }}
        .empty {{ visibility: hidden; pointer-events: none; }}
      </style>
    </head>
    <body>
      <div class="hud" id="hud">
        <div class="hud-top">
          <img id="hudImg" class="hud-sprite" alt="buddy">
          <div>
            <div class="hud-title" id="hudTitle"></div>
            <div class="hud-msg" id="hudMsg"></div>
          </div>
        </div>
        <div class="goals" id="goals"></div>
      </div>
      <div class="canvas-wrap">
        <canvas id="gameCanvas" width="550" height="550"></canvas>
        <div class="evo-overlay" id="evoOverlay">
          <div class="evo-stage"><div class="evo-rings"></div><img id="evoImg" class="evo-sprite silhouette" alt="evolving"></div>
          <div class="evo-caption" id="evoCaption"></div>
          <div class="evo-sub" id="evoSub"></div>
        </div>
      </div>
      <div class="dpad" id="dpad">
        <button class="empty"></button><button id="btnUp">⬆️</button><button class="empty"></button>
        <button id="btnLeft">⬅️</button><button id="btnDown">⬇️</button><button id="btn
