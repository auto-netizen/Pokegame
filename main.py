import streamlit as st
from game_engine import (
    ALL_151,
    BADGE_ORDER,
    GYM_DATA,
    POKEMON_TYPES,
    apply_attack,
    apply_eat,
    apply_silly_face,
    award_sequential_badge,
    build_gym_leader_team,
    build_starter_ash_team,
    fetch_pokemon_record,
    next_alive_idx,
    pick_random_pokemon_by_type,
)

st.set_page_config(page_title="Ash's Kanto Gym Challenge", page_icon="⚡", layout="wide")


@st.cache_data(show_spinner="Loading the 151 original Pokémon...")
def load_all_gen1() -> list[dict]:
    return [fetch_pokemon_record(p["id"], p["name"]) for p in ALL_151]


def init_state(catalog: list[dict]):
    if "badges" not in st.session_state:
        st.session_state.badges = {"Ash": []}
    if "game" not in st.session_state:
        default_badge = BADGE_ORDER[0]
        st.session_state.game = {
            "phase": "select_badge",  # "select_badge", "pick_team", "battle", "won"
            "badge_key": default_badge,
            "turn": "Ash",
            "ash_team": build_starter_ash_team(catalog, default_badge),
            "leader_team": build_gym_leader_team(catalog, default_badge),
            "ash_idx": 0,
            "leader_idx": 0,
            "winner": None,
            "anim": None,
            "banner": "Pick a Kanto Badge to enter its Gym and choose Pokémon types for Ash!",
        }


def check_winner(game: dict) -> str | None:
    ash_cur = game["ash_team"][game["ash_idx"]]
    leader_cur = game["leader_team"][game["leader_idx"]]
    leader_name = GYM_DATA[game["badge_key"]]["leader"]
    ko = False

    if leader_cur["hp"] == 0:
        nxt = next_alive_idx(game["leader_team"], game["leader_idx"])
        if nxt is None:
            return "Ash"
        game["leader_idx"] = nxt
        ko = True
        game["banner"] += f" {leader_cur['name']} fainted! {leader_name} sends #{nxt + 1} {game['leader_team'][nxt]['name']}!"

    if ash_cur["hp"] == 0:
        nxt = next_alive_idx(game["ash_team"], game["ash_idx"])
        if nxt is None:
            return leader_name
        game["ash_idx"] = nxt
        ko = True
        game["banner"] += f" {ash_cur['name']} fainted! Ash sends #{nxt + 1} {game['ash_team'][nxt]['name']}!"

    if ko:
        game["anim"] = "ko"
    return None


def counting_hp_markup(fighter: dict) -> str:
    max_hp = max(1, fighter["max_hp"])
    hp = max(0, min(max_hp, fighter["hp"]))
    pct = int((hp / max_hp) * 100)
    lit = round((hp / max_hp) * 10)
    if hp > 0 and lit == 0:
        lit = 1
    color = "#22c55e" if pct > 50 else ("#eab308" if pct > 25 else "#ef4444")
    pips = "".join(
        f'<span style="display:inline-block;width:8px;height:8px;border-radius:2px;margin:0 1px;'
        f'background:{color if i < lit else "#cbd5e1"};"></span>'
        for i in range(10)
    )
    return (
        f'<div style="margin-top:4px;">{pips}</div>'
        f'<div style="background:#e2e8f0;height:8px;border-radius:6px;overflow:hidden;margin-top:3px;">'
        f'<div style="background:{color};width:{pct}%;height:100%;"></div></div>'
        f'<div style="font-size:11px;font-weight:700;margin-top:2px;">HP {hp}/{max_hp} ({lit}/10)</div>'
    )


def render_gym_banner(badge_key: str):
    gym = GYM_DATA[badge_key]
    st.markdown(
        f"""
        <div style="background:{gym['bg']};border:2px solid {gym['border']};border-radius:12px;
        padding:8px 12px;margin-bottom:8px;color:#0f172a;">
            <div style="font-size:14px;font-weight:900;">{gym['icon']} {gym['gym_name']} — Leader: {gym['leader']}</div>
            <div style="font-size:12px;font-weight:600;">{gym['advantage_hint']}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_active_matchup(
    ash_fighter: dict, leader_fighter: dict, leader_name: str, turn_key: str, anim_cls: str
):
    ash_border = "3px solid #2563eb" if turn_key == "Ash" else "2px solid #93c5fd"
    leader_border = "3px solid #dc2626" if turn_key == leader_name else "2px solid #fca5a5"
    ash_types = ", ".join(t.title() for t in ash_fighter["types"])
    leader_types = ", ".join(t.title() for t in leader_fighter["types"])

    st.markdown(
        f"""
        <div style="display:flex;flex-direction:row;gap:8px;align-items:stretch;width:100%;margin-bottom:8px;">
            <div class="{anim_cls}" style="flex:1;min-width:0;border:{ash_border};border-radius:12px;padding:8px;background:#ffffff;color:#0f172a;text-align:center;">
                <div style="font-size:11px;font-weight:700;color:#2563eb;">🧢 ASH</div>
                <img src="{ash_fighter['sprite']}" style="width:74px;height:74px;object-fit:contain;display:block;margin:2px auto;">
                <div style="font-size:14px;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{ash_fighter['name']}</div>
                <div style="font-size:10px;color:#334155;font-weight:700;">Type: {ash_types}</div>
                <div style="font-size:10px;color:#475569;">{ash_fighter['moves'][0]} / {ash_fighter['moves'][1]}</div>
                {counting_hp_markup(ash_fighter)}
                <div style="font-size:11px;margin-top:2px;">🍓 {ash_fighter['berries']}</div>
            </div>
            <div class="{anim_cls}" style="flex:1;min-width:0;border:{leader_border};border-radius:12px;padding:8px;background:#ffffff;color:#0f172a;text-align:center;">
                <div style="font-size:11px;font-weight:700;color:#dc2626;">🏅 {leader_name.upper()}</div>
                <img src="{leader_fighter['sprite']}" style="width:74px;height:74px;object-fit:contain;display:block;margin:2px auto;">
                <div style="font-size:14px;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{leader_fighter['name']}</div>
                <div style="font-size:10px;color:#334155;font-weight:700;">Type: {leader_types}</div>
                <div style="font-size:10px;color:#475569;">{leader_fighter['moves'][0]} / {leader_fighter['moves'][1]}</div>
                {counting_hp_markup(leader_fighter)}
                <div style="font-size:11px;margin-top:2px;">🍓 {leader_fighter['berries']}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_team_row(label: str, team: list[dict], active_idx: int, is_turn: bool, show_types: bool = False):
    alive = sum(1 for m in team if m["hp"] > 0)
    turn_label = " • ACTIVE TURN" if is_turn else ""
    st.markdown(f"**{label} ({alive}/6){turn_label}**")

    cols = st.columns(6, gap="small")
    for i, m in enumerate(team):
        with cols[i]:
            marker = "★" if i == active_idx else ("💤" if m["hp"] == 0 else f"{i+1}.")
            if m["sprite"]:
                st.image(m["sprite"], use_container_width=True)
            t_txt = f" [{m['types'][0].title()}]" if show_types and m.get("types") else ""
            st.caption(f"{marker} {m['name']}{t_txt} ({m['hp']})")


def main():
    catalog = load_all_gen1()
    init_state(catalog)
    game = st.session_state.game

    st.markdown(
        """
        <style>
        @media (max-width: 640px) {
            [data-testid="stHorizontalBlock"] {
                flex-direction: row !important;
                gap: 4px !important;
            }
            [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
                min-width: 0 !important;
            }
        }
        @keyframes pokePop {
            0% { transform: scale(0.94); opacity: 0.5; }
            50% { transform: scale(1.03); opacity: 1; }
            100% { transform: scale(1); opacity: 1; }
        }
        @keyframes pokeShake {
            0%, 100% { transform: translateX(0); }
            25% { transform: translateX(-5px); }
            75% { transform: translateX(5px); }
        }
        .anim-start { animation: pokePop 0.6s ease-out; }
        .anim-ko { animation: pokeShake 0.4s ease-in-out 2; }
        .anim-win { animation: pokePop 0.7s ease-out; }
        div.stButton > button.btn-blue { background-color: #2563eb !important; color: white !important; border: none !important; font-weight: 700 !important; }
        div.stButton > button.btn-red { background-color: #dc2626 !important; color: white !important; border: none !important; font-weight: 700 !important; }
        div.stButton > button.btn-green { background-color: #16a34a !important; color: white !important; border: none !important; font-weight: 700 !important; }
        div.stButton > button.btn-yellow { background-color: #eab308 !important; color: #111827 !important; border: none !important; font-weight: 800 !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    ash_badges = " ".join(st.session_state.badges["Ash"]) or "0/8"
    st.caption(f"🧢 Ash Badges: {ash_badges}")

    anim_mode = game.get("anim")
    anim_cls = ""
    if anim_mode == "start":
        anim_cls = "anim-start"
    elif anim_mode == "ko":
        anim_cls = "anim-ko"
    elif anim_mode == "win":
        anim_cls = "anim-win"
        st.ball
