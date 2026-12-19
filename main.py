import streamlit as st
import streamlit.components.v1 as components
from game_engine import (
    BADGE_ORDER,
    GYM_DATA,
    POKEMON_TYPES,
    apply_attack,
    apply_eat,
    apply_silly_face,
    award_sequential_badge,
    build_gym_leader_team,
    fetch_all_151_fast,
    format_type_label,
    next_alive_idx,
    pick_random_pokemon_by_type,
)

st.set_page_config(page_title="Ash's Kanto Gym Challenge", page_icon="⚡", layout="wide")


@st.cache_data(show_spinner="Loading the 151 original Pokémon...")
def load_all_gen1() -> list[dict]:
    return fetch_all_151_fast()


def init_state(catalog: list[dict]):
    if "badges" not in st.session_state:
        st.session_state.badges = {"Ash": []}
    if "game" not in st.session_state:
        default_badge = BADGE_ORDER[0]
        st.session_state.game = {
            "phase": "select_badge",  # "select_badge", "pick_team", "battle", "won"
            "badge_key": default_badge,
            "turn": "Ash",
            "ash_team": [],           # Filled 1-by-1 up to 6 slots
            "draft_slot": 0,          # Active slot 0..5 being picked or re-rolled
            "leader_team": build_gym_leader_team(catalog, default_badge),
            "ash_idx": 0,
            "leader_idx": 0,
            "winner": None,
            "anim": None,
            "banner": "Pick a Badge to enter its Gym, then pick a Pokémon type for slots 1 to 6!",
        }


def prevent_selectbox_keypad():
    """Best-effort hint to keep mobile keyboards closed on Streamlit selectboxes."""
    components.html(
        """
        <script>
        (function() {
            const doc = window.parent ? window.parent.document : document;
            const lockInputs = () => {
                doc.querySelectorAll('[data-baseweb="select"] input').forEach((inp) => {
                    inp.setAttribute("inputmode", "none");
                    inp.setAttribute("readonly", "readonly");
                });
            };
            lockInputs();
            const obs = new MutationObserver(lockInputs);
            obs.observe(doc.body, { childList: true, subtree: true });
            setTimeout(() => obs.disconnect(), 8000);
        })();
        </script>
        """,
        height=0,
    )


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


def render_draft_six_row(team: list[dict], current_slot: int):
    picked_count = len(team)
    st.markdown(f"**🧢 Ash's Team ({picked_count}/6 Picked)**")
    cols = st.columns(6, gap="small")
    for i in range(6):
        with cols[i]:
            if i < len(team):
                m = team[i]
                badge_mark = "👉" if i == current_slot else f"#{i+1}"
                if m["sprite"]:
                    st.image(m["sprite"], use_container_width=True)
                t_txt = format_type_label(m["types"][0]) if m.get("types") else ""
                st.caption(f"{badge_mark} {m['name']} ({t_txt})")
            else:
                focus = "👉 " if i == current_slot else ""
                st.markdown(
                    f'<div style="border:2px dashed #94a3b8;border-radius:10px;padding:18px 4px;'
                    f'text-align:center;font-size:12px;font-weight:800;color:#64748b;">'
                    f'{focus}Slot {i+1}<br>Empty</div>',
                    unsafe_allow_html=True,
                )


def render_active_matchup(
    ash_fighter: dict, leader_fighter: dict, leader_name: str, turn_key: str, anim_cls: str
):
    ash_border = "3px solid #2563eb" if turn_key == "Ash" else "2px solid #93c5fd"
    leader_border = "3px solid #dc2626" if turn_key == leader_name else "2px solid #fca5a5"
    ash_types = ", ".join(format_type_label(t) for t in ash_fighter["types"])
    leader_types = ", ".join(format_type_label(t) for t in leader_fighter["types"])

    st.markdown(
        f"""
        <div style="display:flex;flex-direction:row;gap:8px;align-items:stretch;width:100%;margin-bottom:8px;">
            <div class="{anim_cls}" style="flex:1;min-width:0;border:{ash_border};border-radius:12px;padding:8px;background:#ffffff;color:#0f172a;text-align:center;">
                <div style="font-size:11px;font-weight:700;color:#2563eb;">🧢 ASH</div>
                <img src="{ash_fighter['sprite']}" style="width:74px;height:74px;object-fit:contain;display:block;margin:2px auto;">
                <div style="font-size:14px;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{ash_fighter['name']}</div>
                <div style="font-size:11px;color:#334155;font-weight:700;">{ash_types}</div>
                <div style="font-size:10px;color:#475569;">{ash_fighter['moves'][0]} / {ash_fighter['moves'][1]}</div>
                {counting_hp_markup(ash_fighter)}
                <div style="font-size:11px;margin-top:2px;">🍓 {ash_fighter['berries']}</div>
            </div>
            <div class="{anim_cls}" style="flex:1;min-width:0;border:{leader_border};border-radius:12px;padding:8px;background:#ffffff;color:#0f172a;text-align:center;">
                <div style="font-size:11px;font-weight:700;color:#dc2626;">🏅 {leader_name.upper()}</div>
                <img src="{leader_fighter['sprite']}" style="width:74px;height:74px;object-fit:contain;display:block;margin:2px auto;">
                <div style="font-size:14px;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{leader_fighter['name']}</div>
                <div style="font-size:11px;color:#334155;font-weight:700;">{leader_types}</div>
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
            t_txt = f" [{format_type_label(m['types'][0])}]" if show_types and m.get("types") else ""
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
        st.balloons()
    game["anim"] = None

    badge_key = game["badge_key"]
    gym = GYM_DATA[badge_key]
    leader_name = gym["leader"]

    render_gym_banner(badge_key)
    st.info(f"💬 {game['banner']}")

    if game["phase"] == "select_badge":
        prevent_selectbox_keypad()
        chosen_badge = st.selectbox(
            "Choose a Kanto Badge to challenge:",
            BADGE_ORDER,
            index=BADGE_ORDER.index(badge_key),
            format_func=lambda k: f"{GYM_DATA[k]['icon']} {k} Badge — {GYM_DATA[k]['leader']} ({format_type_label(GYM_DATA[k]['gym_type'])})",
        )
        if st.button("🏅 Select Badge & Pick 6 Pokémon", type="primary", use_container_width=True):
            game["badge_key"] = chosen_badge
            game["leader_team"] = build_gym_leader_team(catalog, chosen_badge)
            game["ash_team"] = []
            game["draft_slot"] = 0
            game["ash_idx"] = 0
            game["leader_idx"] = 0
            game["phase"] = "pick_team"
            game["banner"] = (
                f"Welcome to {GYM_DATA[chosen_badge]['gym_name']}! "
                f"Pick a type for Slot 1 of 6 and hit Confirm."
            )
            st.rerun()

    elif game["phase"] == "pick_team":
        prevent_selectbox_keypad()
        picked_count = len(game["ash_team"])
        active_slot = min(picked_count, 5) if picked_count < 6 else game["draft_slot"]

        render_draft_six_row(game["ash_team"], active_slot)

        if picked_count < 6:
            st.markdown(f"**Picking Slot {picked_count + 1} of 6** — {gym['advantage_hint']}")
            default_type = gym["strong_types"][picked_count % len(gym["strong_types"])]
            chosen_type = st.selectbox(
                f"Type for Slot {picked_count + 1}:",
                POKEMON_TYPES,
                index=POKEMON_TYPES.index(default_type) if default_type in POKEMON_TYPES else 0,
                format_func=format_type_label,
                key=f"draft_type_{picked_count}",
            )
            c_ok, c_clear = st.columns([3, 1])
            with c_ok:
                st.markdown('<span class="btn-red"></span>', unsafe_allow_html=True)
                confirm_clicked = st.button(
                    f"🔴 Confirm {format_type_label(chosen_type)}",
                    key=f"confirm_slot_{picked_count}",
                    use_container_width=True,
                )
            with c_clear:
                clear_clicked = st.button("✖ Clear", key="clear_draft_mid", use_container_width=True)

            if confirm_clicked:
                used_ids = {m["id"] for m in game["ash_team"]}
                poke = pick_random_pokemon_by_type(catalog, chosen_type, used_ids)
                game["ash_team"].append(poke)
                new_count = len(game["ash_team"])
                if new_count < 6:
                    game["draft_slot"] = new_count
                    game["banner"] = (
                        f"Slot {picked_count + 1} got {poke['name']} ({format_type_label(chosen_type)})! "
                        f"Pick a type for Slot {new_count + 1} of 6."
                    )
                else:
                    game["draft_slot"] = 0
                    game["banner"] = (
                        f"Slot 6 got {poke['name']}! All 6 picked — "
                        f"reselect any slot or start the Gym Battle."
                    )
                st.rerun()

            if clear_clicked:
                game["ash_team"] = []
                game["draft_slot"] = 0
                game["banner"] = "Cleared team! Pick a type for Slot 1 of 6."
                st.rerun()
        else:
            st.markdown("**All 6 slots filled! Pick a slot & type to reselect, or start the Gym Battle:**")
            c_slot, c_type = st.columns(2)
            with c_slot:
                reroll_slot = st.selectbox(
                    "Slot to reselect:",
                    range(6),
                    index=game["draft_slot"],
                    format_func=lambda i: f"Slot {i+1}: {game['ash_team'][i]['name']}",
                    key="reroll_slot_select",
                )
                game["draft_slot"] = reroll_slot
            with c_type:
                cur_type = game["ash_team"][reroll_slot]["types"][0]
                reroll_type = st.selectbox(
                    "New type:",
                    POKEMON_TYPES,
                    index=POKEMON_TYPES.index(cur_type) if cur_type in POKEMON_TYPES else 0,
                    format_func=format_type_label,
                    key="reroll_type_select",
                )

            c_ok, c_clear = st.columns([3, 1])
            with c_ok:
                st.markdown('<span class="btn-red"></span>', unsafe_allow_html=True)
                if st.button(
                    f"🔴 Confirm {format_type_label(reroll_type)} for Slot {reroll_slot + 1}",
                    key="confirm_reroll",
                    use_container_width=True,
                ):
                    used_ids = {m["id"] for idx, m in enumerate(game["ash_team"]) if idx != reroll_slot}
                    cur_id = game["ash_team"][reroll_slot]["id"]
                    new_poke = pick_random_pokemon_by_type(catalog, reroll_type, used_ids, cur_id)
                    game["ash_team"][reroll_slot] = new_poke
                    game["banner"] = (
                        f"Slot {reroll_slot + 1} changed to {new_poke['name']} ({format_type_label(reroll_type)})!"
                    )
                    st.rerun()
            with c_clear:
                if st.button("✖ Clear All", key="clear_draft_full", use_container_width=True):
                    game["ash_team"] = []
                    game["draft_slot"] = 0
                    game["banner"] = "Cleared team! Pick a type for Slot 1 of 6."
                    st.rerun()

            if st.button("⚔️ Start Gym Battle", type="primary", use_container_width=True):
                game["ash_idx"] = 0
                game["leader_idx"] = 0
                game["turn"] = "Ash"
                game["winner"] = None
                game["phase"] = "battle"
                game["anim"] = "start"
                game["banner"] = (
                    f"Gym Battle starts! Ash sends {game['ash_team'][0]['name']} "
                    f"vs {leader_name}'s {game['leader_team'][0]['name']}!"
                )
                st.rerun()

        if st.button("🏅 Change Badge", use_container_width=True):
            game["phase"] = "select_badge"
            st.rerun()

        render_team_row(
            f"{gym['leader_badge']} {leader_name}'s Gym Team",
            game["leader_team"],
            0,
            False,
            show_types=True,
        )

    elif game["phase"] == "battle":
        ash_fighter = game["ash_team"][game["ash_idx"]]
        leader_fighter = game["leader_team"][game["leader_idx"]]
        render_active_matchup(ash_fighter, leader_fighter, leader_name, game["turn"], anim_cls)

        turn = game["turn"]
        opp_turn = leader_name if turn == "Ash" else "Ash"
        atk = ash_fighter if turn == "Ash" else leader_fighter
        dfn = leader_fighter if turn == "Ash" else ash_fighter
        team = game["ash_team"] if turn == "Ash" else game["leader_team"]
        idx_key = "ash_idx" if turn == "Ash" else "leader_idx"

        st.markdown(f"**{turn}'s Turn ({atk['name']})**")
        b1, b2, b3, b4 = st.columns(4)
        with b1:
            st.markdown('<span class="btn-blue"></span>', unsafe_allow_html=True)
            blue_clicked = st.button(f"🔵 {atk['moves'][0]}", key="btn_blue_move", use_container_width=True)
        with b2:
            st.markdown('<span class="btn-red"></span>', unsafe_allow_html=True)
            red_clicked = st.button(f"🔴 {atk['moves'][1]}", key="btn_red_move", use_container_width=True)
        with b3:
            st.markdown('<span class="btn-green"></span>', unsafe_allow_html=True)
            green_clicked = st.button(f"🟢 Eat Berry ({atk['berries']})", key="btn_green_eat", use_container_width=True)
        with b4:
            st.markdown('<span class="btn-yellow"></span>', unsafe_allow_html=True)
            yellow_clicked = st.button("🟡 🤪", key="btn_yellow_silly", use_container_width=True)

        action_taken = False
        if blue_clicked:
            game["banner"] = apply_attack(atk, dfn, 0)
            action_taken = True
        elif red_clicked:
            game["banner"] = apply_attack(atk, dfn, 1)
            action_taken = True
        elif green_clicked:
            game["banner"] = apply_eat(atk)
            action_taken = True
        elif yellow_clicked:
            game["banner"] = apply_silly_face(turn, game)
            action_taken = True

        if action_taken:
            winner = check_winner(game)
            if winner == "Ash":
                earned_badge = award_sequential_badge(st.session_state.badges, badge_key)
                game["winner"] = "Ash"
                game["phase"] = "won"
                game["anim"] = "win"
                game["banner"] = f"🏆🎉 Ash defeated {leader_name} and earned the {earned_badge} Badge!"
            elif winner == leader_name:
                game["winner"] = leader_name
                game["phase"] = "won"
                game["anim"] = "win"
                game["banner"] = f"💪 {leader_name} won this Gym match! Pick strong types and try again!"
            else:
                game["turn"] = opp_turn
            st.rerun()

        s1, s2, s3 = st.columns([3, 1, 1])
        alive_options = [i for i, m in enumerate(team) if m["hp"] > 0]
        with s1:
            chosen_switch = st.selectbox(
                f"Pick from {turn}'s 6 Pokémon:",
                alive_options,
                index=alive_options.index(game[idx_key]) if game[idx_key] in alive_options else 0,
                format_func=lambda i: f"{i+1}. {team[i]['name']} ({team[i]['hp']} HP)",
            )
        with s2:
            if st.button("🔄 Switch", use_container_width=True):
                if chosen_switch != game[idx_key]:
                    game[idx_key] = chosen_switch
                    game["banner"] = f"{turn} sent out {team[chosen_switch]['name']}!"
                    game["turn"] = opp_turn
                    st.rerun()
        with s3:
            if st.button("🏅 Change Badge", use_container_width=True):
                del st.session_state.game
                st.rerun()

        render_team_row("🧢 Ash's Team", game["ash_team"], game["ash_idx"], game["turn"] == "Ash")
        render_team_row(
            f"{gym['leader_badge']} {leader_name}'s Team",
            game["leader_team"],
            game["leader_idx"],
            game["turn"] == leader_name,
        )

    else:  # won
        ash_fighter = game["ash_team"][game["ash_idx"]]
        leader_fighter = game["leader_team"][game["leader_idx"]]
        render_active_matchup(ash_fighter, leader_fighter, leader_name, "", anim_cls)
        if st.button("🏅 Choose Next Gym Badge", type="primary", use_container_width=True):
            del st.session_state.game
            st.rerun()


if __name__ == "__main__":
    main()
