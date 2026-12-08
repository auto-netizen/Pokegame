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
    "Ash": {
        "label": "Ash",
        "badge": "🧢",
        "color": "#2563eb",
    },
    "Gary": {
        "label": "Gary",
        "badge": "😎",
        "color": "#dc2626",
    },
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


def fetch_pokemon_record(poke_id: int, display_name: str) -> dict:
    url = f"https://pokeapi.co/api/v2/pokemon/{poke_id}"
    data = requests.get(url, timeout=10).json()
    types = [t["type"]["name"] for t in data["types"]]
    sprite = (
        data["sprites"]["other"]["official-artwork"]["front_default"]
        or data["sprites"]["front_default"]
    )

    known_moves = []
    for item in data["moves"]:
        mv = item["move"]["name"].replace("-", " ").title()
        if mv not in known_moves:
            known_moves.append(mv)

    if len(known_moves) == 0:
        moves = ["Tackle", "Tackle"]
    elif len(known_moves) == 1:
        moves = [known_moves[0], "Tackle"]
    else:
        moves = [known_moves[0], known_moves[1]]

    base_hp = next((s["base_stat"] for s in data["stats"] if s["stat"]["name"] == "hp"), 60)
    max_hp = max(85, min(160, base_hp + 45))

    return {
        "id": poke_id,
        "name": display_name.replace("-", " ").title(),
        "types": types,
        "sprite": sprite,
        "moves": moves,
        "max_hp": max_hp,
    }


def make_fighter(record: dict) -> dict:
    return {
        **record,
        "hp": record["max_hp"],
        "berries": 3,
    }


def deal_random_6v6(catalog: list[dict]) -> tuple[list[dict], list[dict]]:
    picked = random.sample(catalog, 12)
    ash_team = [make_fighter(rec) for rec in picked[:6]]
    gary_team = [make_fighter(rec) for rec in picked[6:]]
    return ash_team, gary_team


def create_initial_state(catalog: list[dict]) -> dict:
    ash_team, gary_team = deal_random_6v6(catalog)
    return {
        "phase": "prep",  # "prep" or "battle"
        "turn": "Ash",    # "Ash" or "Gary"
        "ash_team": ash_team,
        "gary_team": gary_team,
        "ash_idx": 0,
        "gary_idx": 0,
        "banner": "Random teams of 6 dealt for Ash and Gary! Swap any Pokémon or start the battle.",
    }


def ensure_valid_state(state: object, catalog: list[dict]) -> dict:
    """Rebuilds state if missing or from an older trainer/team schema."""
    required_keys = {"phase", "turn", "ash_team", "gary_team", "ash_idx", "gary_idx", "banner"}
    if not isinstance(state, dict) or not required_keys.issubset(state.keys()):
        return create_initial_state(catalog)

    if len(state["ash_team"]) != 6 or len(state["gary_team"]) != 6:
        return create_initial_state(catalog)

    if state["turn"] not in TRAINERS:
        state["turn"] = "Ash"

    state["ash_idx"] = max(0, min(5, int(state.get("ash_idx", 0))))
    state["gary_idx"] = max(0, min(5, int(state.get("gary_idx", 0))))
    return state


def team_total_hp(team: list[dict]) -> int:
    return sum(m["hp"] for m in team)


def next_alive_idx(team: list[dict], current_idx: int) -> int | None:
    for offset in range(1, len(team) + 1):
        idx = (current_idx + offset) % len(team)
        if team[idx]["hp"] > 0:
            return idx
    return None


def apply_attack(attacker: dict, defender: dict, move_idx: int) -> str:
    move_name = attacker["moves"][move_idx]
    base_dmg = random.randint(24, 38) if move_idx == 1 else random.randint(18, 28)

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
    heal = 40
    fighter["hp"] = min(fighter["max_hp"], fighter["hp"] + heal)
    return f"{fighter['name']} ate a tasty berry and gained +{heal} HP!"


def apply_silly_face(active_player: str, state: dict) -> str:
    """
    Triggered by the yellow silly-face button during battle.
    If the active player is behind on total team HP (helping a younger player win
    when ahead/winning against them), the silly face deals extra distraction damage
    to the opponent and boosts the active Pokémon.
    """
    face = random.choice(SILLY_FACES)
    ash_hp = team_total_hp(state["ash_team"])
    gary_hp = team_total_hp(state["gary_team"])

    if active_player == "Ash" and gary_hp > ash_hp:
        opp = state["gary_team"][state["gary_idx"]]
        me = state["ash_team"][state["ash_idx"]]
        bonus_chip = 25
        opp["hp"] = max(0, opp["hp"] - bonus_chip)
        me["hp"] = min(me["max_hp"], me["hp"] + 15)
        return f"{face} Ash made a silly face! {opp['name']} giggled (-{bonus_chip} HP) and {me['name']} got +15 HP!"
    elif active_player == "Gary" and ash_hp > gary_hp:
        opp = state["ash_team"][state["ash_idx"]]
        me = state["gary_team"][state["gary_idx"]]
        bonus_chip = 25
        opp["hp"] = max(0, opp["hp"] - bonus_chip)
        me["hp"] = min(me["max_hp"], me["hp"] + 15)
        return f"{face} Gary made a silly face! {opp['name']} giggled (-{bonus_chip} HP) and {me['name']} got +15 HP!"
    else:
        me = state["ash_team"][state["ash_idx"]] if active_player == "Ash" else state["gary_team"][state["gary_idx"]]
        me["hp"] = min(me["max_hp"], me["hp"] + 15)
        return f"{face} {active_player} made a silly face! {me['name']} laughed and got +15 HP!"


