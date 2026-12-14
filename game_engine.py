from concurrent.futures import ThreadPoolExecutor
import random
import requests

ALL_151 = [
    {"id": i, "name": name}
    for i, name in enumerate(
        [
            "Bulbasaur", "Ivysaur", "Venusaur", "Charmander", "Charmeleon", "Charizard",
            "Squirtle", "Wartortle", "Blastoise", "Caterpie", "Metapod", "Butterfree",
            "Weedle", "Kakuna", "Beedrill", "Pidgey", "Pidgeotto", "Pidgeot",
            "Rattata", "Raticate", "Spearow", "Fearow", "Ekans", "Arbok",
            "Pikachu", "Raichu", "Sandshrew", "Sandslash", "Nidoran-f", "Nidorina",
            "Nidoqueen", "Nidoran-m", "Nidorino", "Nidoking", "Clefairy", "Clefable",
            "Vulpix", "Ninetales", "Jigglypuff", "Wigglytuff", "Zubat", "Golbat",
            "Oddish", "Gloom", "Vileplume", "Paras", "Parasect", "Venonat",
            "Venomoth", "Diglett", "Dugtrio", "Meowth", "Persian", "Psyduck",
            "Golduck", "Mankey", "Primeape", "Growlithe", "Arcanine", "Poliwag",
            "Poliwhirl", "Poliwrath", "Abra", "Kadabra", "Alakazam", "Machop",
            "Machoke", "Machamp", "Bellsprout", "Weepinbell", "Victreebel", "Tentacool",
            "Tentacruel", "Geodude", "Graveler", "Golem", "Ponyta", "Rapidash",
            "Slowpoke", "Slowbro", "Magnemite", "Magneton", "Farfetchd", "Doduo",
            "Dodrio", "Seel", "Dewgong", "Grimer", "Muk", "Shellder",
            "Cloyster", "Gastly", "Haunter", "Gengar", "Onix", "Drowzee",
            "Hypno", "Krabby", "Kingler", "Voltorb", "Electrode", "Exeggcute",
            "Exeggutor", "Cubone", "Marowak", "Hitmonlee", "Hitmonchan", "Lickitung",
            "Koffing", "Weezing", "Rhyhorn", "Rhydon", "Chansey", "Tangela",
            "Kangaskhan", "Horsea", "Seadra", "Goldeen", "Seaking", "Staryu",
            "Starmie", "Mr-mime", "Scyther", "Jynx", "Electabuzz", "Magmar",
            "Pinsir", "Tauros", "Magikarp", "Gyarados", "Lapras", "Ditto",
            "Eevee", "Vaporeon", "Jolteon", "Flareon", "Porygon", "Omanyte",
            "Omastar", "Kabuto", "Kabutops", "Aerodactyl", "Snorlax", "Articuno",
            "Zapdos", "Moltres", "Dratini", "Dragonair", "Dragonite", "Mewtwo",
            "Mew",
        ],
        start=1,
    )
]

TYPE_LABELS = {
    "normal": "⚪ Normal",
    "fire": "🔥 Fire",
    "water": "💧 Water",
    "electric": "⚡ Electric",
    "grass": "🌿 Grass",
    "ice": "❄️ Ice",
    "fighting": "🥊 Fighting",
    "poison": "☠️ Poison",
    "ground": "🏜️ Ground",
    "flying": "🕊️ Flying",
    "psychic": "🔮 Psychic",
    "bug": "🐛 Bug",
    "rock": "🪨 Rock",
    "ghost": "👻 Ghost",
    "dragon": "🐉 Dragon",
}

POKEMON_TYPES = list(TYPE_LABELS.keys())

GYM_DATA = {
    "Boulder": {
        "icon": "🪨",
        "leader": "Brock",
        "leader_badge": "🪨",
        "gym_type": "rock",
        "gym_name": "Pewter City Rock Gym",
        "bg": "#e7e5e4",
        "border": "#78716c",
        "advantage_hint": "Try 💧 Water or 🌿 Grass types to beat Brock's Rock Pokémon!",
        "strong_types": ["water", "grass"],
        "roster": ["Geodude", "Onix"],
    },
    "Cascade": {
        "icon": "💧",
        "leader": "Misty",
        "leader_badge": "💧",
        "gym_type": "water",
        "gym_name": "Cerulean City Water Gym",
        "bg": "#e0f2fe",
        "border": "#0284c7",
        "advantage_hint": "Try ⚡ Electric or 🌿 Grass types to beat Misty's Water Pokémon!",
        "strong_types": ["electric", "grass"],
        "roster": ["Staryu", "Starmie", "Goldeen", "Psyduck"],
    },
    "Thunder": {
        "icon": "⚡",
        "leader": "Lt. Surge",
        "leader_badge": "⚡",
        "gym_type": "electric",
        "gym_name": "Vermilion City Electric Gym",
        "bg": "#fef9c3",
        "border": "#ca8a04",
        "advantage_hint": "Try 🏜️ Ground types to beat Lt. Surge's Electric Pokémon!",
        "strong_types": ["ground"],
        "roster": ["Voltorb", "Raichu"],
    },
    "Rainbow": {
        "icon": "🌿",
        "leader": "Erika",
        "leader_badge": "🌿",
        "gym_type": "grass",
        "gym_name": "Celadon City Grass Gym",
        "bg": "#dcfce7",
        "border": "#16a34a",
        "advantage_hint": "Try 🔥 Fire, 🕊️ Flying, ❄️ Ice, or 🐛 Bug types to beat Erika's Grass Pokémon!",
        "strong_types": ["fire", "flying", "ice", "bug"],
        "roster": ["Tangela", "Weepinbell", "Gloom", "Vileplume"],
    },
    "Soul": {
        "icon": "🩷",
        "leader": "Koga",
        "leader_badge": "🩷",
        "gym_type": "poison",
        "gym_name": "Fuchsia City Poison Gym",
        "bg": "#f3e8ff",
        "border": "#9333ea",
        "advantage_hint": "Try 🏜️ Ground or 🔮 Psychic types to beat Koga's Poison Pokémon!",
        "strong_types": ["ground", "psychic"],
        "roster": ["Venonat", "Golbat", "Weezing"],
    },
    "Marsh": {
        "icon": "🔮",
        "leader": "Sabrina",
        "leader_badge": "🔮",
        "gym_type": "psychic",
        "gym_name": "Saffron City Psychic Gym",
        "bg": "#fce7f3",
        "border": "#db2777",
        "advantage_hint": "Try 🐛 Bug or 👻 Ghost types to beat Sabrina's Psychic Pokémon!",
        "strong_types": ["bug", "ghost"],
        "roster": ["Abra", "Kadabra", "Alakazam", "Mr-mime"],
    },
    "Volcano": {
        "icon": "🔥",
        "leader": "Blaine",
        "leader_badge": "🔥",
        "gym_type": "fire",
        "gym_name": "Cinnabar Island Fire Gym",
        "bg": "#ffedd5",
        "border": "#ea580c",
        "advantage_hint": "Try 💧 Water, 🏜️ Ground, or 🪨 Rock types to beat Blaine's Fire Pokémon!",
        "strong_types": ["water", "ground", "rock"],
        "roster": ["Ninetales", "Rapidash", "Magmar"],
    },
    "Earth": {
        "icon": "🌱",
        "leader": "Giovanni",
        "leader_badge": "🌱",
        "gym_type": "ground",
        "gym_name": "Viridian City Ground Gym",
        "bg": "#fef3c7",
        "border": "#b45309",
        "advantage_hint": "Try 💧 Water, 🌿 Grass, or ❄️ Ice types to beat Giovanni's Ground Pokémon!",
        "strong_types": ["water", "grass", "ice"],
        "roster": ["Rhyhorn", "Rhydon", "Dugtrio", "Nidoking"],
    },
}

BADGE_ORDER = list(GYM_DATA.keys())

SUPER_EFFECTIVE = {
    ("fire", "grass"), ("fire", "ice"), ("fire", "bug"),
    ("water", "fire"), ("water", "ground"), ("water", "rock"),
    ("grass", "water"), ("grass", "ground"), ("grass", "rock"),
    ("electric", "water"), ("electric", "flying"),
    ("ice", "grass"), ("ice", "ground"), ("ice", "flying"), ("ice", "dragon"),
    ("fighting", "normal"), ("fighting", "ice"), ("fighting", "rock"),
    ("ground", "fire"), ("ground", "electric"), ("ground", "poison"), ("ground", "rock"),
    ("psychic", "fighting"), ("psychic", "poison"),
    ("bug", "grass"), ("bug", "psychic"),
    ("rock", "fire"), ("rock", "ice"), ("rock", "flying"), ("rock", "bug"),
    ("ghost", "psychic"), ("ghost", "ghost"),
    ("dragon", "dragon"),
}

SILLY_FACES = ["🤪", "😜", "🙃", "😝", "🤡"]


def format_type_label(poke_type: str) -> str:
    return TYPE_LABELS.get(poke_type.lower(), f"✨ {poke_type.title()}")


def fetch_pokemon_record(poke_id: int, display_name: str) -> dict:
    clean_name = display_name.replace("-", " ").title()
    fallback_sprite = (
        f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/{poke_id}.png"
    )
    try:
        url = f"https://pokeapi.co/api/v2/pokemon/{poke_id}"
        data = requests.get(url, timeout=6).json()
        types = [t["type"]["name"] for t in data["types"]]
        sprite = (
            data["sprites"]["other"]["official-artwork"]["front_default"]
            or data["sprites"]["front_default"]
            or fallback_sprite
        )
        known_moves = []
        for item in data["moves"]:
            mv = item["move"]["name"].replace("-", " ").title()
            if mv not in known_moves:
                known_moves.append(mv)
            if len(known_moves) == 2:
                break
        while len(known_moves) < 2:
            known_moves.append("Tackle")

        base_hp = next((s["base_stat"] for s in data["stats"] if s["stat"]["name"] == "hp"), 60)
        max_hp = max(80, min(120, base_hp + 20))

        return {
            "id": poke_id,
            "name": clean_name,
            "types": types,
            "sprite": sprite,
            "moves": known_moves[:2],
            "max_hp": max_hp,
        }
    except Exception:
        return {
            "id": poke_id,
            "name": clean_name,
            "types": ["normal"],
            "sprite": fallback_sprite,
            "moves": ["Tackle", "Quick Attack"],
            "max_hp": 90,
        }


def fetch_all_151_fast() -> list[dict]:
    with ThreadPoolExecutor(max_workers=16) as pool:
        futures = [pool.submit(fetch_pokemon_record, p["id"], p["name"]) for p in ALL_151]
        return [f.result() for f in futures]


def make_fighter(record: dict) -> dict:
    return {
        **record,
        "hp": record["max_hp"],
        "berries": 3,
    }


def pick_random_pokemon_by_type(
    catalog: list[dict],
    poke_type: str,
    exclude_ids: set[int] | None = None,
    current_id: int | None = None,
) -> dict:
    exclude = set(exclude_ids or set())
    matching = [r for r in catalog if poke_type.lower() in r["types"]]
    if not matching:
        matching = catalog

    candidates = [r for r in matching if r["id"] not in exclude and r["id"] != current_id]
    if not candidates:
        candidates = [r for r in matching if r["id"] != current_id]
    if not candidates:
        candidates = matching
    return make_fighter(random.choice(candidates))


def build_gym_leader_team(catalog: list[dict], badge_key: str) -> list[dict]:
    gym = GYM_DATA[badge_key]
    by_name = {r["name"].lower(): r for r in catalog}
    team = []
    for poke_name in gym["roster"]:
        rec = by_name.get(poke_name.lower())
        if rec:
            team.append(make_fighter(rec))
    while len(team) < 6:
        rec = random.choice(catalog)
        team.append(make_fighter(rec))
    return team[:6]


def next_alive_idx(team: list[dict], current_idx: int) -> int | None:
    for offset in range(1, len(team) + 1):
        idx = (current_idx + offset) % len(team)
        if team[idx]["hp"] > 0:
            return idx
    return None


def apply_attack(attacker: dict, defender: dict, move_idx: int) -> str:
    move_name = attacker["moves"][move_idx]
    base_dmg = random.randint(15, 25) if move_idx == 1 else random.randint(10, 20)

    atk_type = attacker["types"][0]
    mult = 1.0
    eff_msg = ""
    for def_type in defender["types"]:
        if (atk_type, def_type) in SUPER_EFFECTIVE:
            mult = 1.5
            eff_msg = " Super effective!"
            break

    dmg = int(base_dmg * mult)
    defender["hp"] = max(0, defender["hp"] - dmg)
    return f"{attacker['name']} used {move_name} for {dmg} damage!{eff_msg}"


def apply_eat(fighter: dict) -> str:
    if fighter["berries"] <= 0:
        return f"{fighter['name']} has no snacks left!"
    fighter["berries"] -= 1
    heal = 20
    fighter["hp"] = min(fighter["max_hp"], fighter["hp"] + heal)
    return f"{fighter['name']} ate a berry and got +{heal} HP!"


def apply_silly_face(active_player: str, state: dict) -> str:
    """Pure skip/distraction move: no damage dealt and no HP restored."""
    face = random.choice(SILLY_FACES)
    me = state["ash_team"][state["ash_idx"]] if active_player == "Ash" else state["leader_team"][state["leader_idx"]]
    return f"{face} {active_player} did a Silly Skip with {me['name']}! No damage, no heal — turn skipped!"


def award_sequential_badge(badges_by_trainer: dict, badge_key: str) -> str:
    earned = badges_by_trainer.setdefault("Ash", [])
    label = f"{GYM_DATA[badge_key]['icon']} {badge_key}"
    if label not in earned:
        earned.append(label)
    return label
