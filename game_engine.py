import random

GRID_SIZE = 7

STARTERS = {
    "Bulbasaur": {
        "id": 1,
        "evo_id": 2,
        "evo_name": "Ivysaur",
        "emoji": "🌿",
        "color": "#16a34a",
    },
    "Charmander": {
        "id": 4,
        "evo_id": 5,
        "evo_name": "Charmeleon",
        "emoji": "🔥",
        "color": "#ea580c",
    },
    "Squirtle": {
        "id": 7,
        "evo_id": 8,
        "evo_name": "Wartortle",
        "emoji": "💧",
        "color": "#0284c7",
    },
    "Pikachu": {
        "id": 25,
        "evo_id": 26,
        "evo_name": "Raichu",
        "emoji": "⚡",
        "color": "#ca8a04",
    },
}

WILD_TYPES = {
    "pidgey": {"name": "Pidgey", "emoji": "🕊️", "id": 16, "zone": "meadow"},
    "geodude": {"name": "Geodude", "emoji": "🪨", "id": 74, "zone": "rock"},
    "magikarp": {"name": "Magikarp", "emoji": "🐟", "id": 129, "zone": "water"},
    "zapdos": {"name": "Zapdos", "emoji": "⚡", "id": 145, "zone": "storm"},
}

GOAL = {"pidgey": 3, "geodude": 1, "magikarp": 2, "zapdos": 1}

ZONE_STYLES = {
    "meadow": {"bg": "#dcfce7", "border": "#86efac", "label": "Meadow"},
    "rock": {"bg": "#e7e5e4", "border": "#a8a29e", "label": "Rocky Hill"},
    "water": {"bg": "#e0f2fe", "border": "#7dd3fc", "label": "Pond"},
    "storm": {"bg": "#fef9c3", "border": "#fde047", "label": "Storm Peak"},
}


def sprite_url(poke_id: int) -> str:
    return (
        "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/"
        f"pokemon/other/official-artwork/{poke_id}.png"
    )


def zone_at(pos: tuple[int, int]) -> str:
    r, c = pos
    if r <= 1 and c >= 4:
        return "storm"
    if r >= 4 and c <= 2:
        return "water"
    if r <= 2 and c <= 2:
        return "rock"
    return "meadow"


def zone_coords(zone: str) -> list[tuple[int, int]]:
    return [
        (r, c)
        for r in range(GRID_SIZE)
        for c in range(GRID_SIZE)
        if zone_at((r, c)) == zone
    ]


def spawn_wild(player_pos: tuple[int, int], existing: dict | None = None) -> dict[tuple[int, int], str]:
    spots = dict(existing or {})
    occupied = set(spots.keys()) | {player_pos}
    rng = random.Random()

    desired = {
        "pidgey": 3,
        "geodude": 2,
        "magikarp": 3,
        "zapdos": 2,
    }
    for kind, target_count in desired.items():
        current_count = sum(1 for v in spots.values() if v == kind)
        needed = max(0, target_count - current_count)
        zone = WILD_TYPES[kind]["zone"]
        candidates = [p for p in zone_coords(zone) if p not in occupied]
        if not candidates:
            candidates = [
                (r, c)
                for r in range(GRID_SIZE)
                for c in range(GRID_SIZE)
                if (r, c) not in occupied
            ]
        rng.shuffle(candidates)
        for pos in candidates[:needed]:
            spots[pos] = kind
            occupied.add(pos)
    return spots


def new_journey_state() -> dict:
    start_pos = (3, 3)
    return {
        "starter": "Bulbasaur",
        "started": False,
        "pos": start_pos,
        "counts": {k: 0 for k in GOAL},
        "wild": spawn_wild(start_pos),
        "evolved": False,
        "evo_anim": False,
        "last_move": None,
        "msg": "Pick your buddy below to begin!",
    }


def is_adjacent_or_on(p1: tuple[int, int], p2: tuple[int, int]) -> bool:
    return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1]) <= 1


def nearby_wild_positions(game: dict) -> list[tuple[int, int]]:
    pos = game["pos"]
    return [
        w_pos
        for w_pos in game["wild"]
        if is_adjacent_or_on(pos, w_pos)
    ]


def move_player(game: dict, dr: int, dc: int) -> None:
    r, c = game["pos"]
    nr = max(0, min(GRID_SIZE - 1, r + dr))
    nc = max(0, min(GRID_SIZE - 1, c + dc))
    game["pos"] = (nr, nc)
    game["last_move"] = (dr, dc)

    nearby = [WILD_TYPES[game["wild"][p]]["name"] for p in nearby_wild_positions(game)]
    if nearby:
        game["msg"] = f"Right next to {', '.join(nearby)}! Press 🔴 Train."
    else:
        zone_name = ZONE_STYLES[zone_at((nr, nc))]["label"]
        game["msg"] = f"Exploring {zone_name}. Keep walking!"


def train_nearby(game: dict) -> None:
    targets = nearby_wild_positions(game)
    if not targets:
        game["msg"] = "Walk next to a wild Pokémon first, then press 🔴 Train!"
        return

    target_pos = targets[0]
    kind = game["wild"].pop(target_pos)
    info = WILD_TYPES[kind]
    game["counts"][kind] = min(GOAL[kind], game["counts"][kind] + 1)
    game["msg"] = f"Trained with {info['emoji']} {info['name']}! ({game['counts'][kind]}/{GOAL[kind]})"

    starter_name = game["starter"]
    starter = STARTERS[starter_name]
    if all(game["counts"][k] >= GOAL[k] for k in GOAL) and not game["evolved"]:
        game["evolved"] = True
        game["evo_anim"] = True
        game["msg"] = f"✨ WHOA! {starter_name} evolved into {starter['evo_name']}!"

    game["wild"] = spawn_wild(game["pos"], game["wild"])


def cheer_hint(game: dict) -> None:
    if game["evolved"]:
        starter = STARTERS[game["starter"]]
        game["msg"] = f"🎉 {starter['evo_name']} is all evolved! Keep exploring or start a new journey."
        return
    missing = [
        f"{GOAL[k] - game['counts'][k]} {WILD_TYPES[k]['emoji']} {WILD_TYPES[k]['name']}"
        for k in GOAL
        if game["counts"][k] < GOAL[k]
    ]
    game["msg"] = "Still need: " + ", ".join(missing)
