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

TRAINERS = {
    "Ash": {"label": "Ash", "badge": "🧢", "color": "#2563eb"},
    "Gary": {"label": "Gary", "badge": "😎", "color": "#dc2626"},
}

# Original Kanto Gym Badges in sequential cartoon order
KANTO_BADGES = [
    "🪨 Boulder",
    "💧 Cascade",
    "⚡ Thunder",
    "🌿 Rainbow",
    "🩷 Soul",
    "🔮 Marsh",
    "🔥 Volcano",
    "🌱 Earth",
]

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


def fetch_pokemon(poke_id: int, display_name: str) -> dict:
    url = f"https://pokeapi.co/api/v2/pokemon/{poke_id}"
    data = requests.get(url, timeout=10).json()
    types = [t["type"]["name"] for t in data["types"]]
    sprite = (
        data["sprites"]["other"]["official-artwork"]["front_default"]
        or data["sprites"]["front_default"]
    )
    moves = []
    for item in data["moves"]:
        mv = item["move"]["name"].replace("-", " ").title()
        if mv not in moves:
            moves.append(mv)
        if len(moves) == 2:
            break
    while len(moves) < 2:
        moves.append("Tackle")

    base_hp = next((s["base_stat"] for s in data["stats"] if s["stat"]["name"] == "hp"), 60)
    max_hp = max(80, min(120, base_hp + 20))
    return {
        "id": poke_id,
        "name": display_name.replace("-", " ").title(),
        "types": types,
        "sprite": sprite,
        "moves": moves,
        "max_hp": max_hp,
        "hp": max_hp,
        "berries": 3,
    }


def deal_teams(catalog: list[dict]) -> tuple[list[dict], list[dict]]:
    picked = random.sample(catalog, 12)
    ash = [{**rec, "hp": rec["max_hp"], "berries": 3} for rec in picked[:6]]
    gary = [{**rec, "hp": rec["max_hp"], "berries": 3} for rec in picked[6:]]
    return ash, gary


def build_state(catalog: list[dict], existing_badges: dict | None = None) -> dict:
    ash, gary = deal_teams(catalog)
    badges = existing_badges if isinstance(existing_badges, dict) else {"Ash": [], "Gary": []}
    return {
        "phase": "prep",  # "prep", "battle", "victory"
        "turn": "Ash",
        "ash": ash,
        "gary": gary,
        "ash_i": 0,
        "gary_i": 0,
        "winner": None,
        "anim_mode": None,  # None, "start", "ko", "win"
        "badges": {
            "Ash": list(badges.get("Ash", [])),
            "Gary": list(badges.get("Gary", [])),
        },
        "msg": "Count 1 to 6! Both trainers have 6 Pokémon ready.",
    }


def next_alive(team: list[dict], cur_i: int) -> int | None:
    for step in range(1, len(team) + 1):
        idx = (cur_i + step) % len(team)
        if team[idx]["hp"] > 0:
            return idx
    return None


def do_attack(atk: dict, dfn: dict, move_i: int) -> tuple[str, int]:
    move = atk["moves"][move_i]
    dmg = random.randint(15, 25) if move_i == 1 else random.randint(10, 20)
    eff = ""
    for dt in dfn["types"]:
        if (atk["types"][0], dt) in SUPER_EFFECTIVE:
            dmg = int(dmg * 1.5)
            eff = " Super!"
            break
    dfn["hp"] = max(0, dfn["hp"] - dmg)
    return f"{atk['name']} used {move}: -{dmg} HP!{eff}", dmg


def do_eat(fighter: dict) -> str:
    if fighter["berries"] <= 0:
        return f"{fighter['name']} has 0 berries left!"
    fighter["berries"] -= 1
    heal = 20
    fighter["hp"] = min(fighter["max_hp"], fighter["hp"] + heal)
    return f"{fighter['name']} ate 1 berry: +{heal} HP! ({fighter['berries']} left)"


def do_silly_face(player: str, game: dict) -> str:
    """Skip/silly move: no damage dealt to anyone; skips turn with a fun face & cheer."""
    face = random.choice(SILLY_FACES)
    me = game["ash"][game["ash_i"]] if player == "Ash" else game["gary"][game["gary_i"]]
    me["hp"] = min(me["max_hp"], me["hp"] + 10)
    return f"{face} {player} did a Silly Skip! No hit — {me['name']} got +10 HP & turn passed!"


def next_sequential_badge(earned_list: list[str]) -> str:
    """Awards the next Kanto badge in order (1..8), cycling if all 8 are earned."""
    for badge in KANTO_BADGES:
        if badge not in earned_list:
            return badge
    idx = len(earned_list) % len(KANTO_BADGES)
    return KANTO_BADGES[idx]


def award_badge(game: dict, winner: str) -> str:
    earned_list = game["badges"][winner]
    chosen = next_sequential_badge(earned_list)
    earned_list.append(chosen)
    return chosen


def encode_badge_code(badges: dict) -> str:
    """Compact save code like A0G0 or A2G1 so badges can be restored if the app sleeps."""
    a_count = len(badges.get("Ash", []))
    g_count = len(badges.get("Gary", []))
    return f"A{a_count}G{g_count}"


def decode_badge_code(code: str) -> dict | None:
    clean = (code or "").strip().upper()
    if len(clean) == 4 and clean[0] == "A" and clean[2] == "G" and clean[1].isdigit() and clean[3].isdigit():
        a_n = max(0, min(8, int(clean[1])))
        g_n = max(0, min(8, int(clean[3])))
        return {
            "Ash": KANTO_BADGES[:a_n],
            "Gary": KANTO_BADGES[:g_n],
        }
    return None
