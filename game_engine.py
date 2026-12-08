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
    "Evan": {
        "label": "Evan",
        "hair": "Brownish-blonde hair",
        "badge": "👦🏼",
        "color": "#2563eb",
    },
    "Lola": {
        "label": "Lola",
        "hair": "Blonde hair",
        "badge": "👧🏻",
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


def team_total_hp(team: list[dict]) -> int:
    return sum(m["hp"] for m in team)


def next_alive_idx(team: list[dict], current_idx: int) -> int | None:
    for offset in range(1, len(team) + 1):
        idx = (current_idx + offset) % len(team)
        if team[idx]["hp"] > 0:
            return idx
    return None


def apply_attack(attacker: dict, defender: dict, move_idx: int, kid_win_assist: bool = False) -> str:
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
    if kid_win_assist:
        dmg = max(1, int(dmg * 0.45))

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
    Shows a silly face emoji and helps ensure the kid you are playing with can win
    if the other player (such as an adult) is currently ahead.
    """
    face = random.choice(SILLY_FACES)
    p1_hp = team_total_hp(state["evan_team"])
    p2_hp = team_total_hp(state["lola_team"])

    # If one side is ahead and the other side is behind, make the silly face tilt momentum
    # toward the trailing player (the kid playing) so they have a fun comeback!
    if active_player == "Evan" and p2_hp > p1_hp:
        opp = state["lola_team"][state["lola_idx"]]
        bonus_chip = 22
        opp["hp"] = max(0, opp["hp"] - bonus_chip)
        return f"{face} Evan made a silly face! {opp['name']} giggled and took {bonus_chip} silly-distraction damage!"
    elif active_player == "Lola" and p1_hp > p2_hp:
        opp = state["evan_team"][state["evan_idx"]]
        bonus_chip = 22
        opp["hp"] = max(0, opp["hp"] - bonus_chip)
        return f"{face} Lola made a silly face! {opp['name']} giggled and took {bonus_chip} silly-distraction damage!"
    else:
        me = state["evan_team"][state["evan_idx"]] if active_player == "Evan" else state["lola_team"][state["lola_idx"]]
        me["hp"] = min(me["max_hp"], me["hp"] + 15)
        return f"{face} {active_player} made a silly face! {me['name']} laughed and got +15 HP!"
