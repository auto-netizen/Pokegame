import streamlit as st
from game_engine import (
    GOAL,
    GRID_SIZE,
    STARTERS,
    WILD_TYPES,
    ZONE_STYLES,
    cheer_hint,
    move_player,
    nearby_wild_positions,
    new_journey_state,
    sprite_url,
    train_nearby,
    zone_at,
)

st.set_page_config(page_title="Pocket Journey", page_icon="🌿", layout="centered")


def init_state():
    if "journey" not in st.session_state:
        st.session_state.journey = new_journey_state()


def render_starter_picker(game: dict):
    st.markdown("### 🗺️ Choose Your Buddy")
    st.caption("Tap a button under a Pokémon to start your journey.")
    cols = st.columns(4, gap="small")
    for col, (name, info) in zip(cols, STARTERS.items()):
        with col:
            st.markdown(
                f"""
                <div style="background:#f8fafc;border:2px solid {info['color']};border-radius:14px;
                padding:8px 6px;text-align:center;margin-bottom:6px;">
                    <img src="{sprite_url(info['id'])}" style="width:100%;max-width:96px;height:96px;object-fit:contain;display:block;margin:0 auto;">
                    <div style="font-weight:800;font-size:14px;color:#0f172a;margin-top:4px;">{info['emoji']} {name}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(f"Pick {name}", key=f"pick_{name}", use_container_width=True):
                fresh = new_journey_state()
                fresh["starter"] = name
                fresh["started"] = True
                fresh["msg"] = f"Find 3 🕊️, 1 🪨, 2 🐟, and 1 ⚡ to evolve {name}!"
                st.session_state.journey = fresh
                st.rerun()


def render_map(game: dict, player_sprite: str, starter_emoji: str, evo_anim: bool):
    pr, pc = game["pos"]
    nearby = set(nearby_wild_positions(game))

    cells_html = []
    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            zone = ZONE_STYLES[zone_at((r, c))]
            is_player = (r, c) == (pr, pc)
            wild_kind = game["wild"].get((r, c))

            if is_player:
                cls = "player-sprite evo-burst" if evo_anim else "player-sprite"
                content = (
                    f'<img src="{player_sprite}" class="{cls}" '
                    f'style="width:46px;height:46px;object-fit:contain;">'
                )
                border = "2.5px solid #2563eb"
                bg = "#eff6ff"
            elif wild_kind:
                w = WILD_TYPES[wild_kind]
                ring = "box-shadow:0 0 0 2px #ef4444 inset;" if (r, c) in nearby else ""
                content = (
                    f'<img src="{sprite_url(w["id"])}" '
                    f'style="width:36px;height:36px;object-fit:contain;opacity:0.95;">'
                    f'<span style="position:absolute;top:1px;right:2px;font-size:11px;">{w["emoji"]}</span>'
                )
                border = f"1.5px solid {zone['border']}"
                bg = zone["bg"]
                cells_html.append(
                    f'<div style="position:relative;background:{bg};border:{border};{ring}'
                    f'border-radius:10px;aspect-ratio:1/1;display:flex;align-items:center;justify-content:center;">'
                    f"{content}</div>"
                )
                continue
            else:
                content = ""
                border = f"1px solid {zone['border']}"
                bg = zone["bg"]

            cells_html.append(
                f'<div style="position:relative;background:{bg};border:{border};'
                f'border-radius:10px;aspect-ratio:1/1;display:flex;align-items:center;justify-content:center;">'
                f"{content}</div>"
            )

    st.markdown(
        f"""
        <div style="display:grid;grid-template-columns:repeat({GRID_SIZE},1fr);gap:4px;
        max-width:460px;margin:6px auto 8px auto;padding:8px;background:#ffffff;
        border:2px solid #cbd5e1;border-radius:16px;">
            {"".join(cells_html)}
        </div>
        <div style="text-align:center;font-size:12px;color:#475569;margin-bottom:6px;">
            {starter_emoji} <b>You</b> (blue border) • 🪨 Rocky Hill • 💧 Pond • ⚡ Storm Peak • 🌿 Meadow
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_compact_dpad(game: dict):
    """Keeps all 4 arrow buttons in one compact touch cluster."""
    st.markdown('<div class="dpad-wrap">', unsafe_allow_html=True)

    r1_l, r1_u, r1_r = st.columns([1, 1, 1], gap="small")
    with r1_u:
        if st.button("⬆️", key="go_up", use_container_width=True):
            move_player(game, -1, 0)
            st.rerun()

    r2_l, r2_d, r2_r = st.columns([1, 1, 1], gap="small")
    with r2_l:
        if st.button("⬅️", key="go_left", use_container_width=True):
            move_player(game, 0, -1)
            st.rerun()
    with r2_d:
        if st.button("⬇️", key="go_down", use_container_width=True):
            move_player(game, 1, 0)
            st.rerun()
    with r2_r:
        if st.button("➡️", key="go_right", use_container_width=True):
            move_player(game, 0, 1)
            st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)


def main():
    init_state()
    game = st.session_state.journey

    st.markdown(
        """
        <style>
        @keyframes evoGlow {
            0%   { transform: scale(0.75); filter: brightness(2.5) drop-shadow(0 0 18px #fde047); }
            35%  { transform: scale(1.28) rotate(-8deg); filter: brightness(1.8) drop-shadow(0 0 28px #4ade80); }
            70%  { transform: scale(0.92) rotate(8deg); filter: brightness(2.2) drop-shadow(0 0 24px #60a5fa); }
            100% { transform: scale(1); filter: brightness(1) drop-shadow(0 0 0 transparent); }
        }
        @keyframes stepHop {
            0%   { transform: scale(0.84) translateY(3px); }
            60%  { transform: scale(1.08) translateY(-2px); }
            100% { transform: scale(1) translateY(0); }
        }
        .player-sprite { animation: stepHop 0.25s ease-out; }
        .evo-burst     { animation: evoGlow 1.15s ease-in-out 2; }
        .dpad-wrap { max-width: 240px; margin: 4px auto 8px auto; }
        .dpad-wrap div.stButton > button {
            min-height: 54px !important;
            font-size: 24px !important;
            padding: 4px !important;
            border-radius: 12px !important;
        }
        div.stButton > button.btn-red  { background:#dc2626 !important; color:#ffffff !important; border:none !important; font-weight:800 !important; min-height: 50px !important; }
        div.stButton > button.btn-blue { background:#2563eb !important; color:#ffffff !important; border:none !important; font-weight:800 !important; min-height: 50px !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    if not game["started"]:
        render_starter_picker(game)
        return

    starter = STARTERS[game["starter"]]
    is_evo = game["evolved"]
    cur_id = starter["evo_id"] if is_evo else starter["id"]
    cur_name = starter["evo_name"] if is_evo else game["starter"]
    evo_anim = bool(game["evo_anim"])
    game["evo_anim"] = False

    if evo_anim:
        st.balloons()

    top_l, top_r = st.columns([1, 2.4], gap="small")
    with top_l:
        cls = "evo-burst" if evo_anim else ""
        st.markdown(
            f'<div style="text-align:center;background:#f8fafc;border:2px solid {starter["color"]};'
            f'border-radius:14px;padding:6px;">'
            f'<img src="{sprite_url(cur_id)}" class="{cls}" style="width:92px;height:92px;object-fit:contain;">'
            f'<div style="font-weight:800;font-size:14px;">{starter["emoji"]} {cur_name}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    with top_r:
        st.info(f"💬 {game['msg']}")
        q_cols = st.columns(4, gap="small")
        for col, (kind, target) in zip(q_cols, GOAL.items()):
            w = WILD_TYPES[kind]
            col.metric(f"{w['emoji']} {w['name']}", f"{game['counts'][kind]}/{target}")

    render_map(game, sprite_url(cur_id), starter["emoji"], evo_anim)
    render_compact_dpad(game)

    red_col, blue_col = st.columns(2, gap="small")
    with red_col:
        st.markdown('<span class="btn-red"></span>', unsafe_allow_html=True)
        if st.button("🔴 Train", key="btn_train", use_container_width=True):
            train_nearby(game)
            st.rerun()
    with blue_col:
        st.markdown('<span class="btn-blue"></span>', unsafe_allow_html=True)
        if st.button("🔵 Cheer / Hint", key="btn_cheer", use_container_width=True):
            cheer_hint(game)
            st.rerun()

    if st.button("🔄 Pick Another Pokémon", key="reset_journey", use_container_width=True):
        st.session_state.journey = new_journey_state()
        st.rerun()


if __name__ == "__main__":
    main()
