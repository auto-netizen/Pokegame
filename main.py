import random
import streamlit as st
from game_engine import (
    ALL_151,
    TRAINERS,
    apply_attack,
    apply_eat,
    apply_silly_face,
    award_sequential_badge,
    fetch_pokemon_record,
    make_fighter,
    next_alive_idx,
)

st.set_page_config(page_title="Ash vs Gary Pokémon Battle", page_icon="⚡", layout="wide")


@st.cache_data(show_spinner="Loading the 151 original Pokémon...")
def load_all_gen1() -> list[dict]:
    return [fetch_pokemon_record(p["id"], p["name"]) for p in ALL_151]


def deal_random_6v6(catalog: list[dict]):
    picked = random.sample(catalog, 12)
    ash_team = [make_fighter(rec) for rec in picked[:6]]
    gary_team = [make_fighter(rec) for rec in picked[6:]]
    return ash_team, gary_team


def init_state(catalog: list[dict]):
    if "badges" not in st.session_state:
        st.session_state.badges = {"Ash": [], "Gary": []}
    if "game" not in st.session_state:
        ash_team, gary_team = deal_random_6v6(catalog)
        st.session_state.game = {
            "phase": "prep",  # "prep", "battle", "won"
            "turn": "Ash",    # "Ash" or "Gary"
            "ash_team": ash_team,
            "gary_team": gary_team,
            "ash_idx": 0,
            "gary_idx": 0,
            "winner": None,
            "anim": None,     # None, "start", "ko", "win"
            "banner": "Count 1 to 6! Random teams of 6 dealt for Ash and Gary.",
        }


def check_winner(game: dict) -> str | None:
    ash_cur = game["ash_team"][game["ash_idx"]]
    gary_cur = game["gary_team"][game["gary_idx"]]
    ko = False

    if gary_cur["hp"] == 0:
        nxt = next_alive_idx(game["gary_team"], game["gary_idx"])
        if nxt is None:
            return "Ash"
        game["gary_idx"] = nxt
        ko = True
        game["banner"] += f" {gary_cur['name']} fainted! Gary sends #{nxt + 1} {game['gary_team'][nxt]['name']}!"

    if ash_cur["hp"] == 0:
        nxt = next_alive_idx(game["ash_team"], game["ash_idx"])
        if nxt is None:
            return "Gary"
        game["ash_idx"] = nxt
        ko = True
        game["banner"] += f" {ash_cur['name']} fainted! Ash sends #{nxt + 1} {game['ash_team'][nxt]['name']}!"

    if ko:
        game["anim"] = "ko"
    return None


def hp_bar_markup(fighter: dict) -> str:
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


def render_active_matchup(ash_fighter: dict, gary_fighter: dict, turn_key: str, anim_cls: str):
    ash_border = "3px solid #2563eb" if turn_key == "Ash" else "2px solid #93c5fd"
    gary_border = "3px solid #dc2626" if turn_key == "Gary" else "2px solid #fca5a5"
    st.markdown(
        f"""
        <div style="display:flex;flex-direction:row;gap:8px;align-items:stretch;width:100%;margin-bottom:8px;">
            <div class="{anim_cls}" style="flex:1;min-width:0;border:{ash_border};border-radius:12px;padding:8px;background:#ffffff;color:#0f172a;text-align:center;">
                <div style="font-size:11px;font-weight:700;color:#2563eb;">🧢 ASH</div>
                <img src="{ash_fighter['sprite']}" style="width:74px;height:74px;object-fit:contain;display:block;margin:2px auto;">
                <div style="font-size:14px;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{ash_fighter['name']}</div>
                <div style="font-size:10px;color:#475569;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">
                    {ash_fighter['moves'][0]} / {ash_fighter['moves'][1]}
                </div>
                {hp_bar_markup(ash_fighter)}
                <div style="font-size:11px;margin-top:2px;">🍓 {ash_fighter['berries']}</div>
            </div>
            <div class="{anim_cls}" style="flex:1;min-width:0;border:{gary_border};border-radius:12px;padding:8px;background:#ffffff;color:#0f172a;text-align:center;">
                <div style="font-size:11px;font-weight:700;color:#dc2626;">😎 GARY</div>
                <img src="{gary_fighter['sprite']}" style="width:74px;height:74px;object-fit:contain;display:block;margin:2px auto;">
                <div style="font-size:14px;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{gary_fighter['name']}</div>
                <div style="font-size:10px;color:#475569;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">
                    {gary_fighter['moves'][0]} / {gary_fighter['moves'][1]}
                </div>
                {hp_bar_markup(gary_fighter)}
                <div style="font-size:11px;margin-top:2px;">🍓 {gary_fighter['berries']}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_team_row(player_key: str, team: list[dict], active_idx: int, is_turn: bool):
    info = TRAINERS[player_key]
    alive = sum(1 for m in team if m["hp"] > 0)
    turn_label = " • ACTIVE TURN" if is_turn else ""
    st.markdown(f"**{info['badge']} {info['label']}'s Team ({alive}/6){turn_label}**")

    cols = st.columns(6, gap="small")
    for i, m in enumerate(team):
        with cols[i]:
            marker = "★" if i == active_idx else ("💤" if m["hp"] == 0 else f"{i+1}.")
            if m["sprite"]:
                st.image(m["sprite"], use_container_width=True)
            st.caption(f"{marker} {m['name']} ({m['hp']})")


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
    gary_badges = " ".join(st.session_state.badges["Gary"]) or "0/8"
    st.caption(f"🧢 Ash Badges: {ash_badges}  |  😎 Gary Badges: {gary_badges}")

    anim_mode = game.get("anim")
    anim_cls = ""
    if anim_mode == "start":
        anim_cls = "anim-start"
    elif anim_mode == "ko":
        anim_cls = "anim-ko"
    elif anim_mode == "win":
        anim_cls = "anim-win"
        st.balloons()
    game["anim"] = None

    st.info(f"💬 {game['banner']}")

    ash_fighter = game["ash_team"][game["ash_idx"]]
    gary_fighter = game["gary_team"][game["gary_idx"]]

    render_active_matchup(
        ash_fighter,
        gary_fighter,
        game["turn"] if game["phase"] == "battle" else "",
        anim_cls,
    )

    if game["phase"] == "prep":
        c1, c2, c3 = st.columns([2, 2, 2])
        with c1:
            game["ash_idx"] = st.selectbox(
                "Ash picks from 6:",
                range(6),
                index=game["ash_idx"],
                format_func=lambda i: f"{i+1}. {game['ash_team'][i]['name']}",
            )
        with c2:
            game["gary_idx"] = st.selectbox(
                "Gary picks from 6:",
                range(6),
                index=game["gary_idx"],
                format_func=lambda i: f"{i+1}. {game['gary_team'][i]['name']}",
            )
        with c3:
            if st.button("🔁 Swap Selected Pokémon", use_container_width=True):
                a_i, g_i = game["ash_idx"], game["gary_idx"]
                a_name, g_name = game["ash_team"][a_i]["name"], game["gary_team"][g_i]["name"]
                a_rec = next(r for r in catalog if r["name"].replace("-", " ").title() == a_name)
                g_rec = next(r for r in catalog if r["name"].replace("-", " ").title() == g_name)
                game["ash_team"][a_i] = make_fighter(g_rec)
                game["gary_team"][g_i] = make_fighter(a_rec)
                game["banner"] = f"Swapped {a_name} and {g_name} between Ash and Gary!"
                st.rerun()
            if st.button("🎲 New Random 6v6", use_container_width=True):
                ash_team, gary_team = deal_random_6v6(catalog)
                game["ash_team"], game["gary_team"] = ash_team, gary_team
                game["ash_idx"], game["gary_idx"] = 0, 0
                game["banner"] = "Dealt 6 new random Pokémon to Ash and Gary!"
                st.rerun()
            if st.button("⚔️ Start Battle", type="primary", use_container_width=True):
                game["phase"] = "battle"
                game["turn"] = "Ash"
                game["anim"] = "start"
                game["banner"] = f"Battle on! {game['ash_team'][game['ash_idx']]['name']} is ready for Ash!"
                st.rerun()
    elif game["phase"] == "battle":
        active_key = game["turn"]
        defender_key = "Gary" if active_key == "Ash" else "Ash"
        attacker = ash_fighter if active_key == "Ash" else gary_fighter
        defender = gary_fighter if active_key == "Ash" else ash_fighter
        active_team = game["ash_team"] if active_key == "Ash" else game["gary_team"]
        idx_field = "ash_idx" if active_key == "Ash" else "gary_idx"

        st.markdown(f"**{TRAINERS[active_key]['badge']} {active_key}'s Turn ({attacker['name']})**")

        b1, b2, b3, b4 = st.columns(4)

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
            yellow_clicked = st.button("🟡 🤪", key="btn_yellow_silly", use_container_width=True)

        action_taken = False
        if blue_clicked:
            game["banner"] = apply_attack(attacker, defender, 0)
            action_taken = True
        elif red_clicked:
            game["banner"] = apply_attack(attacker, defender, 1)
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
                badge = award_sequential_badge(st.session_state.badges, winner)
                game["winner"] = winner
                game["phase"] = "won"
                game["anim"] = "win"
                game["banner"] = f"🏆🎉 {winner} wins and earns the {badge} Badge!"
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
    else:
        if st.button("🎲 Play Next Battle", type="primary", use_container_width=True):
            del st.session_state.game
            st.rerun()

    render_team_row("Ash", game["ash_team"], game["ash_idx"], game["phase"] == "battle" and game["turn"] == "Ash")
    render_team_row("Gary", game["gary_team"], game["gary_idx"], game["phase"] == "battle" and game["turn"] == "Gary")


if __name__ == "__main__":
    main()
