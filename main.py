import random
import streamlit as st
from game_engine import (
    ALL_151,
    TRAINERS,
    apply_attack,
    apply_eat,
    apply_silly_face,
    fetch_pokemon_record,
    make_fighter,
    next_alive_idx,
)

st.set_page_config(page_title="Evan vs Lola Pokémon Battle", page_icon="⚡", layout="wide")


@st.cache_data(show_spinner="Loading the 151 original Pokémon...")
def load_all_gen1() -> list[dict]:
    return [fetch_pokemon_record(p["id"], p["name"]) for p in ALL_151]


def deal_random_6v6(catalog: list[dict]):
    picked = random.sample(catalog, 12)
    evan_team = [make_fighter(rec) for rec in picked[:6]]
    lola_team = [make_fighter(rec) for rec in picked[6:]]
    return evan_team, lola_team


def init_state(catalog: list[dict]):
    if "game" not in st.session_state:
        evan_team, lola_team = deal_random_6v6(catalog)
        st.session_state.game = {
            "phase": "prep",  # "prep" or "battle"
            "turn": "Evan",   # "Evan" or "Lola"
            "kid_player": "Evan",
            "evan_team": evan_team,
            "lola_team": lola_team,
            "evan_idx": 0,
            "lola_idx": 0,
            "banner": "Random teams of 6 dealt for Evan and Lola! Swap any Pokémon or start the battle.",
        }


def check_winner(game: dict) -> str | None:
    evan_cur = game["evan_team"][game["evan_idx"]]
    lola_cur = game["lola_team"][game["lola_idx"]]

    if lola_cur["hp"] == 0:
        nxt = next_alive_idx(game["lola_team"], game["lola_idx"])
        if nxt is None:
            return "Evan"
        game["lola_idx"] = nxt
        game["banner"] += f" {lola_cur['name']} fainted! Lola sends out {game['lola_team'][nxt]['name']}!"

    if evan_cur["hp"] == 0:
        nxt = next_alive_idx(game["evan_team"], game["evan_idx"])
        if nxt is None:
            return "Lola"
        game["evan_idx"] = nxt
        game["banner"] += f" {evan_cur['name']} fainted! Evan sends out {game['evan_team'][nxt]['name']}!"

    return None


def hp_bar_markup(fighter: dict) -> str:
    pct = max(0, min(100, int((fighter["hp"] / fighter["max_hp"]) * 100)))
    color = "#22c55e" if pct > 50 else ("#eab308" if pct > 25 else "#ef4444")
    return (
        f'<div style="background:#e2e8f0;height:10px;border-radius:6px;overflow:hidden;margin-top:4px;">'
        f'<div style="background:{color};width:{pct}%;height:100%;"></div></div>'
        f'<div style="font-size:11px;font-weight:700;margin-top:2px;">HP {fighter["hp"]}/{fighter["max_hp"]}</div>'
    )


def render_six_row_html(team: list[dict], active_idx: int, accent: str) -> str:
    """Renders all 6 Pokémon in a single horizontal row even on narrow phone screens, with name under image."""
    tiles = []
    for i, m in enumerate(team):
        is_active = i == active_idx
        fainted = m["hp"] == 0
        border = f"2px solid {accent}" if is_active else "1px solid #cbd5e1"
        bg = "#fef9c3" if is_active else "#ffffff"
        opacity = "0.35" if fainted else "1.0"
        pointer = "★ " if is_active else ""
        tiles.append(
            f'<div style="flex:1 1 0;min-width:0;text-align:center;background:{bg};'
            f'border:{border};border-radius:8px;padding:4px 2px;opacity:{opacity};color:#0f172a;">'
            f'<img src="{m["sprite"]}" style="width:100%;max-width:52px;height:auto;aspect-ratio:1/1;object-fit:contain;display:block;margin:0 auto;">'
            f'<div style="font-size:10px;font-weight:700;line-height:1.15;margin-top:3px;'
            f'white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{pointer}{m["name"]}</div>'
            f'</div>'
        )
    return (
        f'<div style="display:flex;flex-direction:row;flex-wrap:nowrap;gap:4px;width:100%;margin-top:6px;">'
        f'{"".join(tiles)}</div>'
    )


def render_team_panel(player_key: str, team: list[dict], idx: int, is_turn: bool):
    info = TRAINERS[player_key]
    turn_tag = '<span style="background:#fef08a;color:#111827;padding:2px 8px;border-radius:999px;font-size:11px;font-weight:700;">TURN</span>' if is_turn else ""
    st.markdown(
        f"""
        <div style="border:2px solid {info['color']};border-radius:12px;padding:8px;background:#f8fafc;color:#0f172a;margin-bottom:6px;">
            <div style="display:flex;justify-content:space-between;align-items:center;">
                <span style="font-size:15px;font-weight:800;">{info['badge']} {info['label']}</span>
                {turn_tag}
            </div>
            {render_six_row_html(team, idx, info['color'])}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_active_matchup(evan_fighter: dict, lola_fighter: dict, turn_key: str):
    """Shows the 2 battling Pokémon side by side so damage and HP changes are clear on mobile."""
    evan_border = "3px solid #2563eb" if turn_key == "Evan" else "2px solid #93c5fd"
    lola_border = "3px solid #dc2626" if turn_key == "Lola" else "2px solid #fca5a5"
    st.markdown(
        f"""
        <div style="display:flex;flex-direction:row;gap:8px;align-items:stretch;width:100%;margin-bottom:8px;">
            <div style="flex:1;min-width:0;border:{evan_border};border-radius:12px;padding:8px;background:#ffffff;color:#0f172a;text-align:center;">
                <div style="font-size:11px;font-weight:700;color:#2563eb;">👦 EVAN</div>
                <img src="{evan_fighter['sprite']}" style="width:74px;height:74px;object-fit:contain;display:block;margin:2px auto;">
                <div style="font-size:14px;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{evan_fighter['name']}</div>
                <div style="font-size:10px;color:#475569;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">
                    {evan_fighter['moves'][0]} / {evan_fighter['moves'][1]}
                </div>
                {hp_bar_markup(evan_fighter)}
                <div style="font-size:11px;margin-top:2px;">🍓 {evan_fighter['berries']}</div>
            </div>
            <div style="flex:1;min-width:0;border:{lola_border};border-radius:12px;padding:8px;background:#ffffff;color:#0f172a;text-align:center;">
                <div style="font-size:11px;font-weight:700;color:#dc2626;">👧 LOLA</div>
                <img src="{lola_fighter['sprite']}" style="width:74px;height:74px;object-fit:contain;display:block;margin:2px auto;">
                <div style="font-size:14px;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{lola_fighter['name']}</div>
                <div style="font-size:10px;color:#475569;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">
                    {lola_fighter['moves'][0]} / {lola_fighter['moves'][1]}
                </div>
                {hp_bar_markup(lola_fighter)}
                <div style="font-size:11px;margin-top:2px;">🍓 {lola_fighter['berries']}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main():
    catalog = load_all_gen1()
    init_state(catalog)
    game = st.session_state.game

    # Keep Streamlit columns horizontal even on small mobile screens + style Blue, Red, Green, Yellow buttons
    st.markdown(
        """
        <style>
        @media (max-width: 640px) {
            [data-testid="stHorizontalBlock"] {
                flex-direction: row !important;
                flex-wrap: wrap !important;
                gap: 6px !important;
            }
            [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
                flex: 1 1 45% !important;
                min-width: 0 !important;
            }
        }
        div.stButton > button.btn-blue { background-color: #2563eb !important; color: white !important; border: none !important; font-weight: 700 !important; }
        div.stButton > button.btn-red { background-color: #dc2626 !important; color: white !important; border: none !important; font-weight: 700 !important; }
        div.stButton > button.btn-green { background-color: #16a34a !important; color: white !important; border: none !important; font-weight: 700 !important; }
        div.stButton > button.btn-yellow { background-color: #eab308 !important; color: #111827 !important; border: none !important; font-weight: 800 !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.info(f"💬 {game['banner']}")

    evan_fighter = game["evan_team"][game["evan_idx"]]
    lola_fighter = game["lola_team"][game["lola_idx"]]

    # Show active battling Pokémon + damage/HP right up top so it stays visible during turns on mobile
    render_active_matchup(evan_fighter, lola_fighter, game["turn"] if game["phase"] == "battle" else "")

    if game["phase"] == "prep":
        c1, c2, c3, c4 = st.columns([2, 2, 2, 2])
        with c1:
            game["evan_idx"] = st.selectbox(
                "Evan picks from 6:",
                range(6),
                index=game["evan_idx"],
                format_func=lambda i: f"{i+1}. {game['evan_team'][i]['name']}",
            )
        with c2:
            game["lola_idx"] = st.selectbox(
                "Lola picks from 6:",
                range(6),
                index=game["lola_idx"],
                format_func=lambda i: f"{i+1}. {game['lola_team'][i]['name']}",
            )
        with c3:
            game["kid_player"] = st.selectbox(
                "Kid helper favors:",
                ["Evan", "Lola"],
                index=0 if game["kid_player"] == "Evan" else 1,
            )
            if st.button("🔁 Swap Selected Pokémon", use_container_width=True):
                e_i, l_i = game["evan_idx"], game["lola_idx"]
                e_name, l_name = game["evan_team"][e_i]["name"], game["lola_team"][l_i]["name"]
                e_rec = next(r for r in catalog if r["name"].replace("-", " ").title() == e_name)
                l_rec = next(r for r in catalog if r["name"].replace("-", " ").title() == l_name)
                game["evan_team"][e_i] = make_fighter(l_rec)
                game["lola_team"][l_i] = make_fighter(e_rec)
                game["banner"] = f"Swapped {e_name} and {l_name} between Evan and Lola!"
                st.rerun()
        with c4:
            if st.button("🎲 New Random 6v6", use_container_width=True):
                evan_team, lola_team = deal_random_6v6(catalog)
                game["evan_team"], game["lola_team"] = evan_team, lola_team
                game["evan_idx"], game["lola_idx"] = 0, 0
                game["banner"] = "Dealt 6 new random Pokémon to Evan and Lola!"
                st.rerun()
            if st.button("⚔️ Start Battle", type="primary", use_container_width=True):
                game["phase"] = "battle"
                game["turn"] = "Evan"
                game["banner"] = f"Battle on! {game['evan_team'][game['evan_idx']]['name']} is ready for Evan!"
                st.rerun()
    else:
        active_key = game["turn"]
        defender_key = "Lola" if active_key == "Evan" else "Evan"
        attacker = evan_fighter if active_key == "Evan" else lola_fighter
        defender = lola_fighter if active_key == "Evan" else evan_fighter
        active_team = game["evan_team"] if active_key == "Evan" else game["lola_team"]
        idx_field = "evan_idx" if active_key == "Evan" else "lola_idx"

        st.markdown(f"**{TRAINERS[active_key]['badge']} {active_key}'s Turn ({attacker['name']})**")

        # 4 Color-Coded Action Buttons: Blue, Red, Green, Yellow
        b1, b2, b3, b4 = st.columns(4)
        kid_assist_active = active_key == game["kid_player"]

        with b1:
            st.markdown('<span class="btn-blue"></span>', unsafe_allow_html=True)
            blue_clicked = st.button(f"🔵 {attacker['moves'][0]}", key="btn_blue_move", use_container_width=True)
        with b2:
            st.markdown('<span class="btn-red"></span>', unsafe_allow_html=True)
            red_clicked = st.button(f"🔴 {attacker['moves'][1]}", key="btn_red_move", use_container_width=True)
        with b3:
            st.markdown('<span class="btn-green"></span>', unsafe_allow_html=True)
            green_clicked = st.button(f"🟢 Eat Berry ({attacker['berries']})", key="btn_green_eat", use_container_width=True)
        with b4:
            st.markdown('<span class="btn-yellow"></span>', unsafe_allow_html=True)
            yellow_clicked = st.button("🟡 🤪 Silly Face", key="btn_yellow_silly", use_container_width=True)

        action_taken = False
        if blue_clicked:
            game["banner"] = apply_attack(attacker, defender, 0, kid_win_assist=kid_assist_active)
            action_taken = True
        elif red_clicked:
            game["banner"] = apply_attack(attacker, defender, 1, kid_win_assist=kid_assist_active)
            action_taken = True
        elif green_clicked:
            game["banner"] = apply_eat(attacker)
            action_taken = True
        elif yellow_clicked:
            game["banner"] = apply_silly_face(active_key, game)
            action_taken = True

        if action_taken:
            winner = check_winner(game)
            if winner:
                game["banner"] = f"🏆🎉 {winner} wins the Pokémon battle!"
            else:
                game["turn"] = defender_key
            st.rerun()

        s1, s2, s3 = st.columns([3, 1, 1])
        alive_options = [i for i, m in enumerate(active_team) if m["hp"] > 0]
        with s1:
            chosen_switch = st.selectbox(
                f"Pick from {active_key}'s 6 Pokémon:",
                alive_options,
                index=alive_options.index(game[idx_field]) if game[idx_field] in alive_options else 0,
                format_func=lambda i: f"{i+1}. {active_team[i]['name']} ({active_team[i]['hp']} HP)",
            )
        with s2:
            if st.button("🔄 Switch", use_container_width=True):
                if chosen_switch != game[idx_field]:
                    game[idx_field] = chosen_switch
                    game["banner"] = f"{active_key} sent out {active_team[chosen_switch]['name']}!"
                    game["turn"] = defender_key
                    st.rerun()
        with s3:
            if st.button("🎲 New Game", use_container_width=True):
                del st.session_state.game
                st.rerun()

    # All 6 Pokémon per team displayed horizontally with names directly below each image
    render_team_panel("Evan", game["evan_team"], game["evan_idx"], game["phase"] == "battle" and game["turn"] == "Evan")
    render_team_panel("Lola", game["lola_team"], game["lola_idx"], game["phase"] == "battle" and game["turn"] == "Lola")


if __name__ == "__main__":
    main()
