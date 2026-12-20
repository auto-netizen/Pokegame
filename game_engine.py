import random

GRID_SIZE = 11
START_POS = (5, 5)

STARTERS = {
    "Bulbasaur": {
        "type_emoji": "🌿",
        "color": "#16a34a",
        "stages": [
            {"id": 1, "name": "Bulbasaur"},
            {"id": 2, "name": "Ivysaur"},
            {"id": 3, "name": "Venusaur"},
        ],
    },
    "Charmander": {
        "type_emoji": "🔥",
        "color": "#ea580c",
        "stages": [
            {"id": 4, "name": "Charmander"},
            {"id": 5, "name": "Charmeleon"},
            {"id": 6, "name": "Charizard"},
        ],
    },
    "Squirtle": {
        "type_emoji": "💧",
        "color": "#0284c7",
        "stages": [
            {"id": 7, "name": "Squirtle"},
            {"id": 8, "name": "Wartortle"},
            {"id": 9, "name": "Blastoise"},
        ],
    },
    "Pikachu": {
        "type_emoji": "⚡",
        "color": "#ca8a04",
        "stages": [
            {"id": 25, "name": "Pikachu"},
            {"id": 26, "name": "Raichu"},
        ],
    },
}

WILD_TYPES = {
    "pidgey": {"name": "Pidgey", "emoji": "🕊️", "id": 16, "zone": "meadow"},
    "geodude": {"name": "Geodude", "emoji": "🪨", "id": 74, "zone": "rock"},
    "magikarp": {"name": "Magikarp", "emoji": "🐟", "id": 129, "zone": "water"},
    "zapdos": {"name": "Zapdos", "emoji": "⚡", "id": 145, "zone": "storm"},
}

SLEEP_TRAPS = {
    "snorlax": {"name": "Snorlax", "emoji": "💤", "id": 143},
    "gengar": {"name": "Gengar", "emoji": "👻", "id": 94},
}

GOAL = {"pidgey": 3, "geodude": 1, "magikarp": 2, "zapdos": 1}

ZONE_STYLES = {
    "meadow": {"bg": "#dcfce7", "border": "#86efac", "label": "Meadow"},
    "rock": {"bg": "#e7e5e4", "border": "#a8a29e", "label": "Rocky Crags"},
    "water": {"bg": "#e0f2fe", "border": "#7dd3fc", "label": "Lagoon"},
    "storm": {"bg": "#fef9c3", "border": "#fde047", "label": "Storm Ridge"},
}


def total_maps_for(starter_name: str) -> int:
    return len(STARTERS[starter_name]["stages"]) - 1


def sprite_url(poke_id: int) -> str:
    return (
        "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/"
        f"pokemon/other/official-artwork/{poke_id}.png"
    )


def zone_at(pos: tuple[int, int]) -> str:
    r, c = pos
    if r <= 3 and c >= 7:
        return "storm"
    if r >= 7 and c <= 3:
        return "water"
    if r <= 3 and c <= 3:
        return "rock"
    return "meadow"


def _build_scenery_and_pools(map_index: int) -> tuple[set[tuple[int, int]], set[tuple[int, int]]]:
    if map_index == 0:
        rocks = {(1, 1), (1, 2), (2, 1), (3, 2), (0, 4), (4, 1)}
        waters = {(8, 1), (8, 2), (9, 1), (9, 2), (9, 3), (7, 0), (10, 2)}
    else:
        # Second map shifts the rock & water clusters slightly for a fresh route
        rocks = {(0, 1), (1, 2), (2, 2), (3, 1), (2, 0), (4, 2)}
        waters = {(7, 1), (8, 2), (8, 3), (9, 1), (10, 1), (10, 3), (6, 0)}

    protected = {
        START_POS,
        (START_POS[0] - 1, START_POS[1]),
        (START_POS[0] + 1, START_POS[1]),
        (START_POS[0], START_POS[1] - 1),
        (START_POS[0], START_POS[1] + 1),
    }
    rocks -= protected
    waters -= protected
    return rocks, waters


def _populate_level(map_index: int = 0) -> dict:
    rng = random.Random()
    rocks, waters = _build_scenery_and_pools(map_index)
    blocked = rocks | waters | {START_POS}

    wild: dict[tuple[int, int], str] = {}
    rock_pockets = [(1, 3), (2, 2), (3, 1), (0, 2), (2, 4), (3, 3)]
    water_pockets = [(8, 0), (8, 3), (9, 0), (10, 1), (7, 2), (9, 3)]
    storm_pockets = [(0, 8), (1, 9), (2, 7), (3, 9), (1, 7), (0, 6)]
    meadow_pockets = [
        (5, 2), (5, 8), (2, 5), (8, 5), (6, 4), (4, 6),
        (6, 7), (4, 3), (9, 7), (3, 6), (7, 8), (5, 0),
    ]

    def place_from(kind: str, pockets: list[tuple[int, int]], count: int):
        avail = [p for p in pockets if p not in blocked and p not in wild]
        rng.shuffle(avail)
        for pos in avail[:count]:
            wild[pos] = kind

    place_from("geodude", rock_pockets, 3)
    place_from("magikarp", water_pockets, 4)
    place_from("zapdos", storm_pockets, 3)
    place_from("pidgey", meadow_pockets, 6)

    trap_candidates = [
        (2, 3), (3, 3), (7, 3), (8, 4), (3, 7), (4, 8), (7, 7), (6, 9),
    ]
    trap_candidates = [p for p in trap_candidates if p not in blocked and p not in wild]
    rng.shuffle(trap_candidates)

    traps: dict[tuple[int, int], str] = {}
    for kind, pos in zip(["snorlax", "gengar"], trap_candidates[:2]):
        traps[pos] = kind

    return {"rocks": rocks, "waters": waters, "wild": wild, "traps": traps}


def new_journey_state(starter: str = "Bulbasaur", started: bool = False) -> dict:
    layout = _populate_level(map_index=0)
    stages = STARTERS[starter]["stages"]
    maps_total = len(stages) - 1
    return {
        "starter": starter,
        "started": started,
        "stage_idx": 0,       # 0 = base, 1 = 1st evo, 2 = final evo
        "maps_total": maps_total,
        "completed": False,
        "pos": START_POS,
        "counts": {k: 0 for k in GOAL},
        "rocks": layout["rocks"],
        "waters": layout["waters"],
        "wild": layout["wild"],
        "traps": layout["traps"],
        "evo_anim": False,
        "sleep_anim": False,
        "msg": (
            f"Map 1/{maps_total}: Walk over 🕊️ 🪨 🐟 ⚡ to evolve "
            f"{stages[0]['name']} → {stages[1]['name']}!"
        ),
    }


def _reset_current_map(game: dict, sleep_reason: str | None = None) -> None:
    map_idx = min(game["stage_idx"], max(0, game["maps_total"] - 1))
    layout = _populate_level(map_index=map_idx)
    game["pos"] = START_POS
    game["counts"] = {k: 0 for k in GOAL}
    game["rocks"] = layout["rocks"]
    game["waters"] = layout["waters"]
    game["wild"] = layout["wild"]
    game["traps"] = layout["traps"]
    game["evo_anim"] = False
    game["sleep_anim"] = True
    cur_name = STARTERS[game["starter"]]["stages"][game["stage_idx"]]["name"]
    game["msg"] = sleep_reason or f"💤 {cur_name} fell asleep! Map restarted."


def _touches_trap(pos: tuple[int, int], traps: dict[tuple[int, int], str]) -> str | None:
    r, c = pos
    for t_pos, kind in traps.items():
        if abs(r - t_pos[0]) + abs(c - t_pos[1]) <= 1:
            return kind
    return None


def move_player(game: dict, dr: int, dc: int) -> None:
    if game["completed"]:
        return

    r, c = game["pos"]
    nr = max(0, min(GRID_SIZE - 1, r + dr))
    nc = max(0, min(GRID_SIZE - 1, c + dc))
    candidate = (nr, nc)

    if candidate in game["rocks"] or candidate in game["waters"]:
        game["msg"] = "🪨💧 Blocked by rocks/water — steer around with the D-pad!"
        return

    game["pos"] = candidate

    trap_kind = _touches_trap(candidate, game["traps"])
    if trap_kind:
        trap = SLEEP_TRAPS[trap_kind]
        cur_name = STARTERS[game["starter"]]["stages"][game["stage_idx"]]["name"]
        _reset_current_map(game, f"{trap['emoji']} {trap['name']} put {cur_name} to sleep! Map restarted!")
        return

    if candidate in game["wild"]:
        kind = game["wild"].pop(candidate)
        info = WILD_TYPES[kind]
        game["counts"][kind] = min(GOAL[kind], game["counts"][kind] + 1)
        game["msg"] = f"Got {info['emoji']} {info['name']}! ({game['counts'][kind]}/{GOAL[kind]})"

        stages = STARTERS[game["starter"]]["stages"]
        if all(game["counts"][k] >= GOAL[k] for k in GOAL):
            next_idx = game["stage_idx"] + 1
            if next_idx < len(stages):
                old_name = stages[game["stage_idx"]]["name"]
                new_name = stages[next_idx]["name"]
                game["stage_idx"] = next_idx
                game["evo_anim"] = True

                if next_idx < len(stages) - 1:
                    # Advance to the next evolution map
                    layout = _populate_level(map_index=next_idx)
                    game["pos"] = START_POS
                    game["counts"] = {k: 0 for k in GOAL}
                    game["rocks"] = layout["rocks"]
                    game["waters"] = layout["waters"]
                    game["wild"] = layout["wild"]
                    game["traps"] = layout["traps"]
                    game["msg"] = (
                        f"✨ {old_name} evolved into {new_name}! "
                        f"Map {next_idx + 1}/{game['maps_total']}: evolve to {stages[next_idx + 1]['name']}!"
                    )
                else:
                    # Final evolution reached
                    game["completed"] = True
                    game["msg"] = f"🏆✨ {old_name} evolved into {new_name}! Journey complete!"
        return

    zone_label = ZONE_STYLES[zone_at(candidate)]["label"]
    game["msg"] = f"Roaming {zone_label} — keep dodging 💤 & 👻!"
