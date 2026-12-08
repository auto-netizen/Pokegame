import streamlit as st
from game_engine import (
    ALL_151,
    TRAINERS,
    build_state,
    deal_teams,
    do_attack,
    do_eat,
    do_silly_face,
    fetch_pokemon,
    next_alive,
)

st.set_page_config(page_title="Ash vs Gary Pokémon", page_icon="⚡", layout="wide")


@st.cache_data(show_spinner="Loading 151 Gen-1 Pokémon...")
def get_catalog() -> list[dict]:
    return [fetch_pokemon(p["id"], p["name"]) for p in ALL_151]


def get_game(catalog: list[dict]) -> dict:
    g = st.session_state.get("game")
    if not isinstance(g, dict) or "ash" not in g or "gary" not in g:
        st.session_state.game = build_state(catalog)
    return st.session_state.game


def hp_bar(fighter: dict) -> str:
    pct = max(0, min(100, int((fighter["hp"] / fighter["max_hp"]) * 100)))
    col = "#22c55e" if pct > 50 else ("#eab308" if pct > 25 else "#ef4444")
    return (
        f'<div style="background:#e2e8f0;height:10px;border-radius:6px;overflow:hidden;margin-top:4px;">'
        f'<div style="background:{col};width:{pct}%;height:100%;"></div></div>'
        f'<div style="font-size:11px;font-weight:700;margin-top:2px;">HP {fighter["hp"]}/{fighter["max_hp"]}</div>'
    )


def show_matchup(ash_p: dict, gary_p: dict, turn: str):
    ab = "3px solid #2563eb" if turn == "Ash" else "2px solid #93c5fd"
    gb = "3px solid #dc2626" if turn == "Gary" else "2px solid #fca5a5"
    st.markdown(
        f"""
        <div style="display:flex;flex-direction:row;gap:8px;width:100%;margin-bottom:8px;">
            <div style="flex:1;min-width:0;border:{ab};border-radius:12px;padding:8px;background:#fff;color:#0f172a;text-align:center;">
                <div style="font-size:11px;font-weight:700;color:#2563eb;">🧢 ASH</div>
                <img src="{ash_p['sprite']}" style="width:74px;height:74px;object-fit:contain;display:block;margin:2px auto;">
                <div style="font-size:14px;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{ash_p['name']}</div>
                <div style="font-size:10px;color:#475569;">{ash_p['moves'][0]} / {ash_p['moves'][1]}</div>
                {hp_bar(ash_p)}
                <div style="font-size:11px;margin-top:2px;">🍓 {ash_p['berries']}</div>
            </div>
            <div style="flex:1;min-width:0;border:{gb};border-radius:12px;padding:8px;background:#fff;color:#0f172a;text-align:center;">
                <div style="font-size:11px;font-weight:700;color:#dc2626;">😎 GARY</div>
                <img src="{gary_p['sprite']}" style="width:74px;height:74px;object-fit:contain;display:block;margin:2px auto;">
                <div style="font-size:14px;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{gary_p['name']}</div>
                <div style="font-size:10px;color:#475569;">{gary_p['moves'][0]} / {gary_p['moves'][1]}</div>
                {hp_bar(gary_p)}
                <div style="font-size:11px;margin-top:2px;">🍓 {gary_p['berries']}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def show_six_row(player: str, team: list[dict], active_i: int, is_turn: bool):
    meta = TRAINERS[player]
    tag = " • TURN" if is_turn else ""
    st.markdown(f"**{meta['badge']} {meta['label']} (6){tag}**")
    cols = st.columns(6, gap="small")
    for i, m in enumerate(team):
        with cols[i]:
            mark = "★" if i == active_i else ("💤" if m["hp"] == 0 else "")
            if m["sprite"]:
                st.image(m["sprite"], use_container_width=True)
            st.caption(f"{mark} {m['name']} ({m['hp']})")


def finish_turn(game: dict, defender: str):
    ash_cur = game["ash"][game["ash_i"]]
    gary_cur = game["gary"][game["gary_i"]]

    if gary_cur["hp"] == 0:
        nxt = next_alive(game["gary"], game["gary_i"])
        if nxt is None:
            game["msg"] = "🏆🎉 Ash wins the battle!"
            return
        game["gary_i"] = nxt
        game["msg"] += f" {gary_cur['name']} fainted! Gary sends out {game['gary'][nxt]['name']}!"

    if ash_cur["hp"] == 0:
        nxt = next_alive(game["ash"], game["ash_i"])
        if nxt is None:
            game["msg"] = "🏆🎉 Gary wins the battle!"
            return
        game["ash_i"] = nxt
        game["msg"] += f" {ash_cur['name']} fainted! Ash sends out {game['ash'][nxt]['name']}!"

    game["turn"] = defender


def main():
    catalog = get_catalog()
    game = get_game(catalog)

    st.markdown(
        """
        <style>
        @media (max-width: 640px) {
            [data-testid="stHorizontalBlock"] { flex-direction: row !important; gap: 4px !important; }
            [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] { min-width: 0 !important; }
        }
        div.stButton > button.btn-blue { background-color: #2563eb !important; color: white !important; border: none !important; font-weight: 700 !important; }
        div.stButton > button.btn-red { background-color: #dc2626 !important; color: white !important; border: none !important; font-weight: 700 !important; }
        div.stButton > button.btn-green { background-color: #16a34a !important; color: white !important; border: none !important; font-weight: 700 !important; }
        div.stButton > button.btn-yellow { background-color: #eab308 !important; color: #111827 !important; border: none !important; font-weight: 800 !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.info(f"💬 {game['msg']}")
    ash_p = game["ash"][game["ash_i"]]
    gary_p = game["gary"][game["gary_i"]]
    show_matchup(ash_p, gary_p, game["turn"] if game["phase"] == "battle" else "")

    if game["phase"] == "prep":
        c1, c2, c3 = st.columns(3)
        with c1:
            game["ash_i"] = st.selectbox(
                "Ash lead:", range(6), index=game["ash_i"], format_func=lambda i: f"{i+1}. {game['ash'][i]['name']}"
            )
        with c2:
            game["gary_i"] = st.selectbox(
                "Gary lead:", range(6), index=game["gary_i"], format_func=lambda i: f"{i+1}. {game['gary'][i]['name']}"
            )
        with c3:
            if st.button("🔁 Swap Selected", use_container_width=True):
                ai, gi = game["ash_i"], game["gary_i"]
                game["ash"][ai], game["gary"][gi] = game["gary"][gi], game["ash"][ai]
                game["ash"][ai]["hp"] = game["ash"][ai]["max_hp"]
                game["gary"][gi]["hp"] = game["gary"][gi]["max_hp"]
                game["msg"] = "Swapped selected Pokémon between Ash and Gary!"
                st.rerun()
            if st.button("🎲 New 6v6", use_container_width=True):
                game["ash"], game["gary"] = deal_teams(catalog)
                game["ash_i"] = game["gary_i"] = 0
                game["msg"] = "Dealt 6 new random Pokémon to each trainer!"
                st.rerun()
            if st.button("⚔️ Start Battle", type="primary", use_container_width=True):
                game["phase"] = "battle"
                game["turn"] = "Ash"
                game["msg"] = f"Battle started! {ash_p['name']} is up first for Ash."
                st.rerun()
    else:
        turn = game["turn"]
        opp_turn = "Gary" if turn == "Ash" else "Ash"
        atk = ash_p if turn == "Ash" else gary_p
        dfn = gary_p if turn == "Ash" else ash_p
        team = game["ash"] if turn == "Ash" else game["gary"]
        idx_key = "ash_i" if turn == "Ash" else "gary_i"

        st.markdown(f"**{TRAINERS[turn]['badge']} {turn}'s Turn ({atk['name']})**")
        b1, b2, b3, b4 = st.columns(4)
        with b1:
            st.markdown('<span class="btn-blue"></span>', unsafe_allow_html=True)
            b_hit = st.button(f"🔵 {atk['moves'][0]}", key="m1", use_container_width=True)
        with b2:
            st.markdown('<span class="btn-red"></span>', unsafe_allow_html=True)
            r_hit = st.button(f"🔴 {atk['moves'][1]}", key="m2", use_container_width=True)
        with b3:
            st.markdown('<span class="btn-green"></span>', unsafe_allow_html=True)
            g_hit = st.button(f"🟢 Berry ({atk['berries']})", key="eat", use_container_width=True)
        with b4:
            st.markdown('<span class="btn-yellow"></span>', unsafe_allow_html=True)
            y_hit = st.button("🟡 🤪", key="silly", use_container_width=True)

        acted = False
        if b_hit:
            game["msg"] = do_attack(atk, dfn, 0)
            acted = True
        elif r_hit:
            game["msg"] = do_attack(atk, dfn, 1)
            acted = True
        elif g_hit:
            game["msg"] = do_eat(atk)
            acted = True
        elif y_hit:
            game["msg"] = do_silly_face(turn, game)
            acted = True

        if acted:
            finish_turn(game, opp_turn)
            st.rerun()

        s1, s2, s3 = st.columns([3, 1, 1])
        alive = [i for i, m in enumerate(team) if m["hp"] > 0]
        with s1:
            pick = st.selectbox(
                f"{turn} switch:",
                alive,
                index=alive.index(game[idx_key]) if game[idx_key] in alive else 0,
                format_func=lambda i: f"{i+1}. {team[i]['name']} ({team[i]['hp']} HP)",
            )
        with s2:
            if st.button("🔄 Switch", use_container_width=True):
                if pick != game[idx_key]:
                    game[idx_key] = pick
                    game["msg"] = f"{turn} sent out {team[pick]['name']}!"
                    game["turn"] = opp_turn
                    st.rerun()
        with s3:
            if st.button("🎲 Reset", use_container_width=True):
                st.session_state.game = build_state(catalog)
                st.rerun()

    show_six_row("Ash", game["ash"], game["ash_i"], game["phase"] == "battle" and game["turn"] == "Ash")
    show_six_row("Gary", game["gary"], game["gary_i"], game["phase"] == "battle" and game["turn"] == "Gary")


if __name__ == "__main__":
    main()
