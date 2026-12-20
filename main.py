import random
import streamlit as st

st.set_page_config(page_title="Pocket Journey", page_icon="🌿", layout="centered")

STARTERS = {
    "Bulbasaur": {"id": 1, "evo_id": 2, "evo_name": "Ivysaur", "emoji": "🌿"},
    "Charmander": {"id": 4, "evo_id": 5, "evo_name": "Charmeleon", "emoji": "🔥"},
    "Squirtle": {"id": 7, "evo_id": 8, "evo_name": "Wartortle", "emoji": "💧"},
    "Pikachu": {"id": 25, "evo_id": 26, "evo_name": "Raichu", "emoji": "⚡"},
}

WILD_TYPES = {
    "pidgey": {"name": "Pidgey", "emoji": "🕊️", "id": 16},
    "geodude": {"name": "Geodude", "emoji": "🪨", "id": 74},
    "magikarp": {"name": "Magikarp", "emoji": "🐟", "id": 129},
    "zapdos": {"name": "Zapdos", "emoji": "⚡", "id": 145},
}

GOAL = {"pidgey": 3, "geodude": 1, "magikarp": 2, "zapdos": 1}
GRID_SIZE = 7


def sprite_url(poke_id: int) -> str:
    return f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/{poke_id}.png"


def spawn_wild(player_pos):
    spots = {}
    rng = random.Random()
    coords = [(r, c) for r in range(GRID_SIZE) for c in range(GRID_SIZE) if (r, c) != player_pos]
    rng.shuffle(coords)
    # Place at least one of each needed species so the child can always progress
    queue = ["pidgey"] * 3 + ["geodude"] * 2 + ["magikarp"] * 3 + ["zapdos"] * 2
    for kind, pos in zip(queue, coords):
        spots[pos] = kind
    return spots


def init_game():
    if "journey" not in st.session_state:
        st.session_state.journey = {
            "starter": "Bulbasaur",
            "started": False,
            "pos": (3, 3),
            "counts": {k: 0 for k in GOAL},
            "wild": spawn_wild((3, 3)),
            "evolved": False,
            "evo_anim": False,
            "msg": "Pick your buddy, then walk with the arrows!",
        }


def is_adjacent_or_on(p1, p2):
    return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1]) <= 1


def main():
    init_game()
    g = st.session_state.journey

    st.markdown(
        """
        <style>
        @keyframes evoPulse {
            0% { transform: scale(0.85); filter: brightness(2.2) drop-shadow(0 0 18px #fde047); }
            40% { transform: scale(1.18) rotate(-6deg); filter: brightness(1.6) drop-shadow(0 0 26px #4ade80); }
            70% { transform: scale(0.95) rotate(6deg); filter: brightness(2.0) drop-shadow(0 0 22px #60a5fa); }
            100% { transform: scale(1); filter: brightness(1) drop-shadow(0 0 0 transparent); }
        }
        .evo-anim { animation: evoPulse 1.1s ease-in-out 2; }
        div.stButton > button.red-btn { background:#dc2626 !important; color:white !important; font-weight:800 !important; }
        div.stButton > button.blue-btn { background:#2563eb !important; color:white !important; font-weight:800 !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    if not g["started"]:
        st.title("🗺️ Choose Your Journey Buddy")
        choice = st.radio("Starter", list(STARTERS.keys()), horizontal=True)
        cols = st.columns(4)
        for col, (name, info) in zip(cols, STARTERS.items()):
            with col:
                st.image(sprite_url(info["id"]), use_container_width=True)
                st.caption(f"{info['emoji']} {name}")
        if st.button("Start Walking!", type="primary", use_container_width=True):
            g["starter"] = choice
            g["started"] = True
            g["pos"] = (3, 3)
            g["counts"] = {k: 0 for k in GOAL}
            g["wild"] = spawn_wild((3, 3))
            g["evolved"] = False
            g["msg"] = f"Find 3🕊️ 1🪨 2🐟 1⚡ to evolve {choice}!"
            st.rerun()
        return

    starter = STARTERS[g["starter"]]
    cur_id = starter["evo_id"] if g["evolved"] else starter["id"]
    cur_name = starter["evo_name"] if g["evolved"] else starter["starter"] if "starter" in starter else g["starter"]

    # Top status + recipe counters
    c_img, c_info = st.columns([1, 2])
    with c_img:
        cls = "evo-anim" if g["evo_anim"] else ""
        g["evo_anim"] = False
        st.markdown(f'<div class="{cls}"><img src="{sprite_url(cur_id)}" style="width:120px;"></div>', unsafe_allow_html=True)
    with c_info:
        st.subheader(f"{starter['emoji']} {cur_name}")
        st.info(g["msg"])
        req_cols = st.columns(4)
        for col, (k, target) in zip(req_cols, GOAL.items()):
            w = WILD_TYPES[k]
            col.metric(f"{w['emoji']} {w['name']}", f"{g['counts'][k]}/{target}")

    # Grid map
    pr, pc = g["pos"]
    grid_html = ['<div style="display:grid;grid-template-columns:repeat(7,1fr);gap:4px;max-width:420px;margin:8px auto;">']
    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            if (r, c) == (pr, pc):
                cell, bg = starter["emoji"], "#bbf7d0"
            elif (r, c) in g["wild"]:
                kind = g["wild"][(r, c)]
                cell, bg = WILD_TYPES[kind]["emoji"], "#fef9c3"
            else:
                cell, bg = "🟩", "#dcfce7"
            grid_html.append(
                f'<div style="background:{bg};border-radius:8px;height:46px;display:flex;align-items:center;'
                f'justify-content:center;font-size:22px;border:1px solid #86efac;">{cell}</div>'
            )
    grid_html.append("</div>")
    st.markdown("".join(grid_html), unsafe_allow_html=True)

    # Movement arrows
    _, u, _ = st.columns([1, 1, 1])
    with u:
        move_up = st.button("⬆️", use_container_width=True)
    l_col, d_col, r_col = st.columns([1, 1, 1])
    with l_col:
        move_left = st.button("⬅️", use_container_width=True)
    with d_col:
        move_down = st.button("⬇️", use_container_width=True)
    with r_col:
        move_right = st.button("➡️", use_container_width=True)

    nr, nc = pr, pc
    if move_up:
        nr = max(0, pr - 1)
    elif move_down:
        nr = min(GRID_SIZE - 1, pr + 1)
    elif move_left:
        nc = max(0, pc - 1)
    elif move_right:
        nc = min(GRID_SIZE - 1, pc + 1)

    if (nr, nc) != (pr, pc):
        g["pos"] = (nr, nc)
        nearby = [WILD_TYPES[k]["name"] for pos, k in g["wild"].items() if is_adjacent_or_on((nr, nc), pos)]
        g["msg"] = f"Next to: {', '.join(nearby)}! Press 🔴 Train." if nearby else "Keep exploring!"
        st.rerun()

    # Red & Blue action buttons
    red_col, blue_col = st.columns(2)
    with red_col:
        st.markdown('<span class="red-btn"></span>', unsafe_allow_html=True)
        train_clicked = st.button("🔴 TRAIN", use_container_width=True)
    with blue_col:
        st.markdown('<span class="blue-btn"></span>', unsafe_allow_html=True)
        cheer_clicked = st.button("🔵 CHEER / HINT", use_container_width=True)

    if train_clicked:
        targets = [pos for pos, k in g["wild"].items() if is_adjacent_or_on(g["pos"], pos)]
        if not targets:
            g["msg"] = "Walk next to a wild Pokémon (🟡) first!"
        else:
            pos = targets[0]
            kind = g["wild"].pop(pos)
            g["counts"][kind] = min(GOAL[kind], g["counts"][kind] + 1)
            g["msg"] = f"Trained with {WILD_TYPES[kind]['name']}! ({g['counts'][kind]}/{GOAL[kind]})"
            if all(g["counts"][k] >= GOAL[k] for k in GOAL) and not g["evolved"]:
                g["evolved"] = True
                g["evo_anim"] = True
                g["msg"] = f"✨ WHOA! {g['starter']} evolved into {starter['evo_name']}!"
                st.balloons()
            if len(g["wild"]) < 4:
                g["wild"].update(spawn_wild(g["pos"]))
        st.rerun()

    if cheer_clicked:
        remaining = [f"{GOAL[k]-g['counts'][k]} {WILD_TYPES[k]['emoji']}" for k in GOAL if g["counts"][k] < GOAL[k]]
        g["msg"] = "All evolved! 🎉" if not remaining else "Still need: " + ", ".join(remaining)
        st.rerun()

    if st.button("New Journey"):
        del st.session_state.journey
        st.rerun()


if __name__ == "__main__":
    main()
