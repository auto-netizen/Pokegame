import json
from pathlib import Path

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

CANVAS_TEMPLATE_PATH = Path(__file__).with_name("christmas_canvas.html")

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
    template = CANVAS_TEMPLATE_PATH.read_text(encoding="utf-8")
    html = template.replace("__PAYLOAD_JSON__", payload_json)
    components.html(html, height=760, scrolling=False)


def main() -> None:
    game = init_state()
    if st.query_params.get("go_home") == "1":
        st.query_params.clear()
        st.session_state.journey = new_journey_state(starter=game["starter"], started=False)
        st.rerun()

    if not game.get("started"):
        render_home_screen()
        return

    starter_name = game["starter"]
    render_canvas_game(starter_name)

    if st.button("🎄 Home Screen", key="home_btn", use_container_width=True):
        st.session_state.journey = new_journey_state(starter=starter_name, started=False)
        st.rerun()


if __name__ == "__main__":
    main()
