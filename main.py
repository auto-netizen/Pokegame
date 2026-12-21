import streamlit as st
from game_engine import (
    GOAL,
    GRID_SIZE,
    SLEEP_TRAPS,
    STARTERS,
    WILD_TYPES,
    ZONE_STYLES,
    move_player,
    new_journey_state,
    sprite_url,
    total_maps_for,
)

st.set_page_config(page_title="Pocket Journey", page_icon="🌿", layout="centered")


def is_valid_journey(state: object) -> bool:
    if not isinstance(state, dict):
        return False
    required = {"starter", "started", "stage_idx", "maps_total", "completed", "pos", "counts", "wild", "traps"}
    return required.issubset(state.keys()) and state.get("starter") in STARTERS


def init_state():
    if not is_valid_journey(st.session_state.get("journey")):
        st.session_state.journey = new_journey_state(starter="Bulbasaur", started=False)


def start_journey(starter_name: str) -> None:
    fresh = new_journey_state(starter=starter_name, started=True)
    fresh["starter"] = starter_name
    fresh["started"] = True
    fresh["stage_idx"] = 0
    fresh["completed"] = False
    st.session_state.picked_starter = starter_name
    st.session_state.journey = fresh


def return_home(starter_name: str) -> None:
    st.session_state.journey = new_journey_state(starter=starter_name, started=False)


def render_home_screen():
    st.markdown("### 🗺️ Choose Your Pokémon")
    st.caption("Tap under a Pokémon to start at its base form and evolve through its maps.")
    cols = st.columns(4, gap="small")
    for col, (name, info) in zip(cols, STARTERS.items()):
        base = info["stages"][0]
        final = info["stages"][-1]
        maps_count = total_maps_for(name)
        map_word = "1 map" if maps_count == 1 else f"{maps_count} maps"
        with col:
            st.markdown(
                f"""
                <div style="background:#f8fafc;border:2px solid {info['color']};border-radius:14px;
                padding:8px 4px;text-align:center;margin-bottom:6px;">
                    <div style="font-size:18px;line-height:1.1;">{info['type_emoji']}</div>
                    <img src="{sprite_url(base['id'])}" style="width:100%;max-width:88px;height:88px;object-fit:contain;display:block;margin:2px auto;">
                    <div style="font-weight:900;font-size:13px;color:#0f172a;">{name}</div>
                    <div style="font-size:10px;color:#475569;font-weight:700;">→ {final['name']} ({map_word})</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(f"{info['type_emoji']} Pick {name}", key=f"pick_{name}", use_container_width=True):
                start_journey(name)
                st.rerun()


def render_hud(game: dict, stage: dict, starter_info: dict, evo_anim: bool, sleep_anim: bool):
    cls = "evo-burst" if evo_anim else ("sleep-shake" if sleep_anim else "")
    chips = []
    for kind, target in GOAL.items():
        w = WILD_TYPES[kind]
        got = game["counts"][kind]
        done_bg = "#bbf7d0" if got >= target else "#f1f5f9"
        chips.append(
            f'<div style="background:{done_bg};border:1.5px solid #cbd5e1;border-radius:10px;'
            f'padding:4px 6px;text-align:center;min-width:62px;flex:1;">'
            f'<div style="font-size:14px;line-height:1.1;">{w["emoji"]}</div>'
            f'<div style="font-size:12px;font-weight:900;color:#0f172a;">{got}/{target}</div>'
            f'</div>'
        )

    map_num = min(game["stage_idx"] + 1, max(1, game["maps_total"]))
    st.markdown(
        f"""
        <div class="hud-sticky" style="background:#ffffff;border:2px solid {starter_info['color']};border-radius:14px;
        padding:6px 8px;margin-bottom:6px;box-shadow:0 4px 12px rgba(15,23,42,0.08);">
            <div style="display:flex;align-items:center;gap:8px;">
                <img src="{sprite_url(stage['id'])}" class="{cls}" style="width:46px;height:46px;object-fit:contain;flex-shrink:0;">
                <div style="flex:1;min-width:0;">
                    <div style="font-size:13px;font-weight:900;color:#0f172a;">
                        {starter_info['type_emoji']} {stage['name']} • Map {map_num}/{game['maps_total']}
                    </div>
                    <div style="font-size:11px;color:#334155;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{game['msg']}</div>
                </div>
            </div>
            <div style="display:flex;gap:4px;margin-top:6px;">{"".join(chips)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_map(game: dict, player_sprite: str, evo_anim: bool, sleep_anim: bool):
    pr, pc = game["pos"]
    rocks = game["rocks"]
    waters = game["waters"]
    wild = game["wild"]
    traps = game["traps"]

    cells = []
    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            pos = (r, c)
            zone = ZONE_STYLES[zone_at(pos)]
            bg = zone["bg"]
            border = f"1px solid {zone['border']}"

            if pos == (pr, pc):
                cls = "evo-burst" if evo_anim else ("sleep-shake" if sleep_anim else "player-hop")
                inner = f'<img src="{player_sprite}" class="{cls}" style="width:92%;height:92%;object-fit:contain;">'
                bg = "#eff6ff"
                border = "2px solid #2563eb"
            elif pos in traps:
                t = SLEEP_TRAPS[traps[pos]]
                inner = (
                    f'<img src="{sprite_url(t["id"])}" style="width:86%;height:86%;object-fit:contain;">'
                    f'<span class="cell-badge">{t["emoji"]}</span>'
                )
                bg = "#fae8ff"
                border = "1.5px solid #c026d3"
            elif pos in wild:
                w = WILD_TYPES[wild[pos]]
                inner = (
                    f'<img src="{sprite_url(w["id"])}" style="width:82%;height:82%;object-fit:contain;">'
                    f'<span class="cell-badge">{w["emoji"]}</span>'
                )
            elif pos in rocks:
                inner = '<span style="font-size:16px;">🪨</span>'
                bg = "#d6d3d1"
                border = "1px solid #a8a29e"
            elif pos in waters:
                inner = '<span style="font-size:15px;">💧</span>'
                bg = "#bae6fd"
                border = "1px solid #38bdf8"
            else:
                inner = ""

            cells.append(f'<div class="map-cell" style="background:{bg};border:{border};">{inner}</div>')

    st.markdown(
        f"""
        <div class="map-grid">{"".join(cells)}</div>
        <div style="text-align:center;font-size:11px;color:#475569;margin:4px 0 8px 0;">
            Walk over 🕊️ 🪨 🐟 ⚡ to evolve • Dodge 💤 Snorlax &amp; 👻 Gengar
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_dpad(game: dict):
    st.markdown('<div class="dpad-box">', unsafe_allow_html=True)

    _, c_u, _ = st.columns([1, 1, 1], gap="small")
    with c_u:
        if st.button("⬆️", key="dpad_up", use_container_width=True):
            move_player(game, -1, 0)
            st.rerun()

    c1, c2, c3 = st.columns([1, 1, 1], gap="small")
    with c1:
        if st.button("⬅️", key="dpad_left", use_container_width=True):
            move_player(game, 0, -1)
            st.rerun()
    with c2:
        if st.button("⬇️", key="dpad_down", use_container_width=True):
            move_player(game, 1, 0)
            st.rerun()
    with c3:
        if st.button("➡️", key="dpad_right", use_container_width=True):
            move_player(game, 0, 1)
            st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)


def main():
    init_state()
    game = st.session_state.journey

    st.markdown(
        """
        <style>
        .block-container { padding-top: 0.75rem !important; padding-bottom: 1.5rem !important; max-width: 560px !important; }
        .hud-sticky { position: sticky; top: 0.25rem; z-index: 30; }
        .map-grid {
            display: grid;
            grid-template-columns: repeat(11, minmax(0, 1fr));
            gap: 2px;
            width: 100%;
            padding: 6px;
            background: #ffffff;
            border: 2px solid #cbd5e1;
            border-radius: 14px;
        }
        .map-cell {
            position: relative;
            aspect-ratio: 1 / 1;
            border-radius: 6px;
            display: flex;
            align-items: center;
            justify-content: center;
            overflow: hidden;
        }
        .cell-badge {
            position: absolute;
            top: 0px;
            right: 1px;
            font-size: 9px;
            line-height: 1;
        }
        .dpad-box {
            max-width: 252px;
            margin: 4px auto 8px auto;
            background: #f1f5f9;
            padding: 8px;
            border-radius: 20px;
            border: 2px solid #cbd5e1;
        }
        .dpad-box div.stButton > button {
            min-height: 58px !important;
            font-size: 26px !important;
            border-radius: 14px !important;
            background: #ffffff !important;
            border: 2px solid #94a3b8 !important;
            padding: 0 !important;
        }
        [data-testid="stHorizontalBlock"] {
            flex-direction: row !important;
            gap: 6px !important;
        }
        [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
            min-width: 0 !important;
            flex: 1 1 0 !important;
        }
        @keyframes evoGlow {
            0%   { transform: scale(0.75); filter: brightness(2.5) drop-shadow(0 0 16px #fde047); }
            50%  { transform: scale(1.25) rotate(-6deg); filter: brightness(1.8) drop-shadow(0 0 24px #4ade80); }
            100% { transform: scale(1); filter: brightness(1); }
        }
        @keyframes playerHop {
            0%   { transform: scale(0.85); }
            60%  { transform: scale(1.1); }
            100% { transform: scale(1); }
        }
        @keyframes sleepShake {
            0%, 100% { transform: translateX(0); }
            25% { transform: translateX(-5px); }
            75% { transform: translateX(5px); }
        }
        .player-hop  { animation: playerHop 0.2s ease-out; }
        .evo-burst   { animation: evoGlow 1.1s ease-in-out 2; }
        .sleep-shake { animation: sleepShake 0.35s ease-in-out 2; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    if not game["started"]:
        render_home_screen()
        return

    starter_info = STARTERS[game["starter"]]
    stage_idx = min(game["stage_idx"], len(starter_info["stages"]) - 1)
    stage = starter_info["stages"][stage_idx]

    evo_anim = bool(game["evo_anim"])
    sleep_anim = bool(game["sleep_anim"])
    game["evo_anim"] = False
    game["sleep_anim"] = False

    if evo_anim:
        st.balloons()

    render_hud(game, stage, starter_info, evo_anim, sleep_anim)
    render_map(game, sprite_url(stage["id"]), evo_anim, sleep_anim)

    if game["completed"]:
        st.success(f"🎉 {stage['name']} finished all {game['maps_total']} evolution map(s)!")
        if st.button("🏠 Back to Home Screen", type="primary", use_container_width=True):
            return_home(game["starter"])
            st.rerun()
    else:
        render_dpad(game)
        if st.button("🏠 Home Screen", key="home_btn", use_container_width=True):
            return_home(game["starter"])
            st.rerun()


if __name__ == "__main__":
    main()
