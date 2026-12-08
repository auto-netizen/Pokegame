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
    max_hp = max(85, min(160, base_hp + 45))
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


def build_state(catalog: list[dict]) -> dict:
    ash, gary = deal_teams(catalog)
    return {
        "phase": "prep",
        "turn": "Ash",
        "ash": ash,
        "gary": gary,
        "ash_i": 0,
        "gary_i": 0,
        "msg": "6 random Pokémon dealt for Ash and Gary! Swap, pick new teams, or start battle.",
    }


def next_alive(team: list[dict], cur_i: int) -> int | None:
    for step in range(1, len(team) + 1):
        idx = (cur_i + step) % len(team)
        if team[idx]["hp"] > 0:
            return idx
    return None


def do_attack(atk: dict, dfn: dict, move_i: int) -> str:
    move = atk["moves"][move_i]
    dmg = random.randint(24, 38) if move_i == 1 else random.randint(18, 28)
    eff = ""
    for dt in dfn["types"]:
        if (atk["types"][0], dt) in SUPER_EFFECTIVE:
            dmg = int(dmg * 1.5)
            eff = " Super effective!"
            break
    dfn["hp"] = max(0, dfn["hp"] - dmg)
    return f"{atk['name']} used {move} for {dmg} damage!{eff}"


def do_eat(fighter: dict) -> str:
    if fighter["berries"] <= 0:
        return f"{fighter['name']} is out of berries!"
    fighter["berries"] -= 1
    fighter["hp"] = min(fighter["max_hp"], fighter["hp"] + 40)
    return f"{fighter['name']} ate a berry (+40 HP)!"


def do_silly_face(player: str, game: dict) -> str:
    face = random.choice(SILLY_FACES)
    ash_hp = sum(m["hp"] for m in game["ash"])
    gary_hp = sum(m["hp"] for m in game["gary"])

    if player == "Ash" and gary_hp > ash_hp:
        opp = game["gary"][game["gary_i"]]
        me = game["ash"][game["ash_i"]]
        opp["hp"] = max(0, opp["hp"] - 25)
        me["hp"] = min(me["max_hp"], me["hp"] + 15)
        return f"{face} Ash made a silly face! {opp['name']} giggled (-25 HP) and {me['name']} got +15 HP!"
    if player == "Gary" and ash_hp > gary_hp:
        opp = game["ash"][game["ash_i"]]
        me = game["gary"][game["gary_i"]]
        opp["hp"] = max(0, opp["hp"] - 25)
        me["hp"] = min(me["max_hp"], me["hp"] + 15)
        return f"{face} Gary made a silly face! {opp['name']} giggled (-25 HP) and {me['name']} got +15 HP!"

    me = game["ash"][game["ash_i"]] if player == "Ash" else game["gary"][game["gary_i"]]
    me["hp"] = min(me["max_hp"], me["hp"] + 15)
    return f"{face} {player} made a silly face! {me['name']} got +15 HP!"
