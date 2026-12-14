import streamlit as st
from game_engine import (
    ALL_151,
    KANTO_BADGES,
    TRAINERS,
    award_badge,
    build_state,
    deal_teams,
    decode_badge_code,
    do_attack,
    do_eat,
    do_silly_face,
    encode_badge_code,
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


def hp_blocks(fighter: dict) -> str:
    max_hp = max(1, int(fighter["max_hp"]))
    hp = max(0, min(max_hp, int(fighter["hp"])))
    lit = round((hp / max_hp) * 10)
    if hp > 0 and lit == 0:
        lit = 1
    pct = int((hp / max_hp) * 100)
    col = "#22c55e" if pct > 50 else ("#eab308" if pct > 25 else "#ef4444")

    blocks = "".join(
        f'<span style="display:inline-block;width:9px;height:9px;border-radius:2px;margin:0 1px;'
        f'background:{col if i < lit else "#cbd5e1"};"></span>'
        for i in range(10)
    )
    return (
        f'<div style="margin-top:4px;">{blocks}</div>'
        f'<div style="font-size:11px;font-weight:800;margin-top:2px;">HP {hp}/{max_hp} ({lit}/10)</div>'
    )


def render_animation_banner(game: dict):
    mode = game.get("anim_mode")
    if not mode:
        return
    if mode == "start":
        st.markdown(
            """
            <div class="poke-anim-start" style="background:linear-gradient(90deg,#2563eb,#eab308,#dc2626);
            color:#ffffff;font-weight:900;text-align:center;padding:10px;border-radius:12px;margin-bottom:8px;">
                ⚡ BATTLE START! COUNT 1, 2, 3 — GO! ⚡
            </div>
            """,
            unsafe_allow_html=True,
        )
        game["anim_mode"] = None
    elif mode == "ko":
        st.markdown(
            """
            <div class="poke-anim-ko" style="background:#fee2e2;border:2px solid #ef4444;
            color:#991b1b;font-weight:900;text-align:center;padding:8px;border-radius:12px;margin-bottom:8px;">
                💫 KNOCKOUT! NEXT POKÉMON STEPPING UP! 💫
            </div>
            """,
            unsafe_allow_html=True,
        )
        game["anim_mode"] = None
    elif mode == "win":
        win_name = game.get("winner", "Ash")
        latest_badge = game["badges"][win_name][-1] if game["badges"].get(win_name) else KANTO_BADGES[0]
        st.markdown(
            f"""
            <div class="poke-anim-win" style="background:linear-gradient(135deg,#fef08a,#fde047);
            border:3px solid #eab308;color:#0f172a;font-weight:900;text-align:center;
            padding:14px;border-radius:14px;margin-bottom:8px;font-size:18px;">
                🏆🎉 {win_name.upper()} WINS & EARNS {latest_badge.upper()} BADGE! 🎉🏆
            </div>
            """,
            unsafe_allow_html=True,
        )


def show_badges_bar(game: dict):
    ash_list = game["badges"]["Ash"]
    gary_list = game["badges"]["Gary"]
    ash_b = " ".join(ash_list) if ash_list else "0/8"
    gary_b = " ".join(gary_list) if gary_list else "0/8"
    save_code = encode_badge_code(game["badges"])

    st.markdown(
        f"""
        <div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;background:#f1f5f9;
        color:#0f172a;border-radius:10px;padding:6px 10px;margin-bottom:8px;font-size:12px;font-weight:700;">
            <div>🧢 Ash ({len(ash_list)}/8): {ash_b}</div>
            <div>😎 Gary ({len(gary_list)}/8): {gary_b}</div>
            <div>💾 Code: {save_code}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def show_matchup(ash_p: dict, gary_p: dict, turn: str, game: dict):
    ab = "3px solid #2563eb" if turn == "Ash" else "2px solid #93c5fd"
    gb = "3px solid #dc2626" if turn == "Gary" else "2px solid #fca5a5"
    ko_cls = " poke-anim-ko" if game.get("anim_mode") == "ko" else ""
    st.markdown(
        f"""
        <div style="display:flex;flex-direction:row;gap:8px;width:100%;margin-bottom:8px;">
            <div class="{ko_cls}" style="flex:1;min-width:0;border:{ab};border-radius:12px;padding:8px;background:#fff;color:#0f172a;text-align:center;">
                <div style="font-size:11px;font-weight:700;color:#2563eb;">🧢 ASH</div>
                <img src="{ash_p['sprite']}" style="width:74px;height:74px;object-fit:contain;display:block;margin:2px auto;">
                <div style="font-size:14px;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{ash_p['name']}</div>
                <div style="font-size:10px;color:#475569;">{ash_p['moves'][0]} / {ash_p['moves'][1]}</div>
                {hp_blocks(ash_p)}
                <div style="font-size:11px;margin-top:2px;">🍓 {ash_p['berries']} berries</div>
            </div>
            <div class="{ko_cls}" style="flex:1;min-width:0;border:{gb};border-radius:12px;padding:8px;background:#fff;color:#0f172a;text-align:center;">
                <div style="font-size:11px;font-weight:700;color:#dc2626;">😎 GARY</div>
                <img src="{gary_p['sprite']}" style="width:74px;height:74px;object-fit:contain;display:block;margin:2px auto;">
                <div style="font-size:14px;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{gary_p['name']}</div>
                <div style="font-size:10px;color:#475569;">{gary_p['moves'][0]} / {gary_p['moves'][1]}</div>
                {hp_blocks(gary_p)}
                <div style="font-size:11px;margin-top:2px;">🍓 {gary_p['berries']} berries</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def show_six_row(player: str, team: list[dict], active_i: int, is_turn: bool):
    meta = TRAINERS[player]
    alive_count = sum(1 for m in team if m["hp"] > 0)
    tag = " • TURN" if is_turn else ""
    st.markdown(f"**{meta['badge']} {meta['label']} — {alive_count}/6 left{tag}**")
    cols = st.columns(6, gap="small")
    for i, m in enumerate(team):
        with cols[i]:
            mark = "★" if i == active_i else ("💤" if m["hp"] == 0 else f"{i+1}.")
            if m["sprite"]:
                st.image(m["sprite"], use_container_width=True)
            st.caption(f"{mark} {m['name']} ({m['hp']})")


def finish_turn(game: dict, defender: str):
    ash_cur = game["ash"][game["ash_i"]]
    gary_cur = game["gary"][game["gary_i"]]
    ko_happened = False

    if gary_cur["hp"] == 0:
        nxt = next_alive(game["gary"], game["gary_i"])
        if nxt is None:
            badge = award_badge(game, "Ash")
            game["winner"] = "Ash"
            game["phase"] = "victory"
            game["anim_mode"] = "win"
            game["msg"] = f"🏆 Ash wins and earns the {badge} Badge!"
            return
        game["gary_i"] = nxt
        ko_happened = True
        game["msg"] += f" {gary_cur['name']} is down! Gary sends #{nxt + 1} {game['gary'][nxt]['name']}!"

    if ash_cur["hp"] == 0:
        nxt = next_alive(game["ash"], game["ash_i"])
        if nxt is None:
            badge = award_badge(game, "Gary")
            game["winner"] = "Gary"
            game["phase"] = "victory"
            game["anim_mode"] = "win"
            game["msg"] = f"🏆 Gary wins and earns the {badge} Badge!"
            return
        game["ash_i"] = nxt
        ko_happened = True
        game["msg"] += f" {ash_cur['name']} is down! Ash sends #{nxt + 1} {game['ash'][nxt]['name']}!"

    if ko_happened:
        game["anim_mode"] = "ko"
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
        @keyframes pokePop {
            0% { transform: scale(0.92); opacity: 0.4; }
            50% { transform: scale(1.04); opacity: 1; }
            100% { transform: scale(1); opacity: 1; }
        }
        @keyframes pokeShake {
            0%, 100% { transform: translateX(0); }
            25% { transform: translateX(-6px); }
            75% { transform: translateX(6px); }
        }
        .poke-anim-start { animation: pokePop 0.65s ease-out; }
        .poke-anim-ko { animation: pokeShake 0.45s ease-in-out 2; }
        .poke-anim-win { animation: pokePop 0.7s ease-out; }
        div.stButton > button.btn-blue { background-color: #2563eb !important; color: white !important; border: none !important; font-weight: 700 !important; }
        div.stButton > button.btn-red { background-color: #dc2626 !important; color: white !important; border: none !important; font-weight: 700 !important; }
        div.stButton > button.btn-green { background-color: #16a34a !important; color: white !important; border: none !important; font-weight: 700 !important; }
        div.stButton > button.btn-yellow { background-color: #eab308 !important; color: #111827 !important; border: none !important; font-weight: 800 !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    if game.get("anim_mode") == "win":
        st.balloons()

    show_badges_bar(game)
    render_animation_banner(game)
    st.info(f"💬 {game['msg']}")

    ash_p = game["ash"][game["ash_i"]]
    gary_p = game["gary"][game["gary_i"]]
    show_matchup(ash_p, gary_p, game["turn"] if game["phase"] == "battle" else "", game)

    if game["phase"] == "prep":
        c1, c2, c3 = st.columns(3)
        with c1:
            game["ash_i"] = st.selectbox(
                "Ash lead (#1–6):", range(6), index=game["ash_i"], format_func=lambda i: f"#{i+1} {game['ash'][i]['name']}"
            )
        with c2:
            game["gary_i"] = st.selectbox(
                "Gary lead (#1–6):", range(6), index=game["gary_i"], format_func=lambda i: f"#{i+1} {game['gary'][i]['name']}"
            )
        with c3:
            if st.button("🔁 Swap Selected", use_container_width=True):
                ai, gi = game["ash_i"], game["gary_i"]
                game["ash"][ai], game["gary"][gi] = game["gary"][gi], game["ash"][ai]
                game["ash"][ai]["hp"] = game["ash"][ai]["max_hp"]
                game["gary"][gi]["hp"] = game["gary"][gi]["max_hp"]
                game["msg"] = "Swapped Pokémon between Ash and Gary!"
                st.rerun()
            if st.button("🎲 New 6v6", use_container_width=True):
                game["ash"], game["gary"] = deal_teams(catalog)
                game["ash_i"] = game["gary_i"] = 0
                game["msg"] = "Dealt 6 new Pokémon to each trainer!"
                st.rerun()
            if st.button("⚔️ Start Battle", type="primary", use_container_width=True):
                game["phase"] = "battle"
                game["turn"] = "Ash"
                game["winner"] = None
                game["anim_mode"] = "start"
                game["msg"] = f"Battle started! {ash_p['name']} is up first for Ash!"
                st.rerun()

        with st.expander("💾 Badge Save Code (Optional)"):
            code_in = st.text_input("Enter code like A2G1:", value=encode_badge_code(game["badges"]))
            if st.button("Load Badge Code", use_container_width=True):
                decoded = decode_badge_code(code_in)
                if decoded:
                    game["badges"] = decoded
                    game["msg"] = f"Restored badges: Ash {len(decoded['Ash'])}/8, Gary {len(decoded['Gary'])}/8!"
                    st.rerun()
                else:
                    game["msg"] = "Use format A0G0 up to A8G8 (e.g. A2G1)."
                    st.rerun()

    elif game["phase"] == "battle":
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
            y_hit = st.button("🟡 🤪 Skip", key="silly", use_container_width=True)

        acted = False
        if b_hit:
            game["msg"], _ = do_attack(atk, dfn, 0)
            acted = True
        elif r_hit:
            game["msg"], _ = do_attack(atk, dfn, 1)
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
                format_func=lambda i: f"#{i+1} {team[i]['name']} ({team[i]['hp']} HP)",
            )
        with s2:
            if st.button("🔄 Switch", use_container_width=True):
                if pick != game[idx_key]:
                    game[idx_key] = pick
                    game["msg"] = f"{turn} sent out #{pick+1} {team[pick]['name']}!"
                    game["turn"] = opp_turn
                    st.rerun()
        with s3:
            if st.button("🎲 Reset", use_container_width=True):
                st.session_state.game = build_state(catalog, game["badges"])
                st.rerun()

    else:  # victory
        win_name = game.get("winner") or "Ash"
        c_next, c_reset = st.columns(2)
        with c_next:
            if st.button("⚔️ Play Next Battle (Keep Badges)", type="primary", use_container_width=True):
                st.session_state.game = build_state(catalog, game["badges"])
                st.rerun()
        with c_reset:
            if st.button("🏅 Reset All Badges & Teams", use_container_width=True):
                st.session_state.game = build_state(catalog, {"Ash": [], "Gary": []})
                st.rerun()

    show_six_row("Ash", game["ash"], game["ash_i"], game["phase"] == "battle" and game["turn"] == "Ash")
    show_six_row("Gary", game["gary"], game["gary_i"], game["phase"] == "battle" and game["turn"] == "Gary")


if __name__ == "__main__":
    main()
