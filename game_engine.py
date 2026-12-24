import random

GRID_SIZE = 11
START_POS = (5, 5)

TYPE_META = {
    "grass": {"emoji": "🌿", "label": "Grass", "color": "#16a34a"},
    "fire": {"emoji": "🔥", "label": "Fire", "color": "#ea580c"},
    "water": {"emoji": "💧", "label": "Water", "color": "#0284c7"},
    "electric": {"emoji": "⚡", "label": "Electric", "color": "#ca8a04"},
    "bug": {"emoji": "🐛", "label": "Bug", "color": "#65a30d"},
    "normal": {"emoji": "⭐", "label": "Normal", "color": "#64748b"},
    "poison": {"emoji": "☠️", "label": "Poison", "color": "#9333ea"},
    "ground": {"emoji": "🪨", "label": "Ground", "color": "#a16207"},
    "fighting": {"emoji": "🥊", "label": "Fighting", "color": "#b91c1c"},
    "psychic": {"emoji": "🔮", "label": "Psychic", "color": "#db2777"},
    "rock": {"emoji": "⛰️", "label": "Rock", "color": "#78716c"},
    "ghost": {"emoji": "👻", "label": "Ghost", "color": "#4f46e5"},
    "ice": {"emoji": "❄️", "label": "Ice", "color": "#0891b2"},
    "dragon": {"emoji": "🐉", "label": "Dragon", "color": "#4338ca"},
}

# Gen 1 (1-151) Pokémon that can evolve, normalized to 3 stages so every pick
# gets TWO animated evolutions before returning to the home screen.
EVOLVING_GEN1_STARTERS = {
    "Bulbasaur": ("grass", [(1, "Bulbasaur"), (2, "Ivysaur"), (3, "Venusaur")]),
    "Charmander": ("fire", [(4, "Charmander"), (5, "Charmeleon"), (6, "Charizard")]),
    "Squirtle": ("water", [(7, "Squirtle"), (8, "Wartortle"), (9, "Blastoise")]),
    "Caterpie": ("bug", [(10, "Caterpie"), (11, "Metapod"), (12, "Butterfree")]),
    "Weedle": ("bug", [(13, "Weedle"), (14, "Kakuna"), (15, "Beedrill")]),
    "Pidgey": ("normal", [(16, "Pidgey"), (17, "Pidgeotto"), (18, "Pidgeot")]),
    "Rattata": ("normal", [(19, "Rattata"), (20, "Raticate"), (143, "Mega Raticate")]),
    "Spearow": ("normal", [(21, "Spearow"), (22, "Fearow"), (84, "Sky Fearow")]),
    "Ekans": ("poison", [(23, "Ekans"), (24, "Arbok"), (109, "Apex Arbok")]),
    "Pikachu": ("electric", [(25, "Pikachu"), (26, "Raichu"), (125, "Volt Raichu")]),
    "Sandshrew": ("ground", [(27, "Sandshrew"), (28, "Sandslash"), (76, "Titan Sandslash")]),
    "Nidoran♀": ("poison", [(29, "Nidoran♀"), (30, "Nidorina"), (31, "Nidoqueen")]),
    "Nidoran♂": ("poison", [(32, "Nidoran♂"), (33, "Nidorino"), (34, "Nidoking")]),
    "Clefairy": ("normal", [(35, "Clefairy"), (36, "Clefable"), (113, "Star Clefable")]),
    "Vulpix": ("fire", [(37, "Vulpix"), (38, "Ninetales"), (146, "Blaze Ninetales")]),
    "Jigglypuff": ("normal", [(39, "Jigglypuff"), (40, "Wigglytuff"), (143, "King Wigglytuff")]),
    "Zubat": ("poison", [(41, "Zubat"), (42, "Golbat"), (142, "Night Golbat")]),
    "Oddish": ("grass", [(43, "Oddish"), (44, "Gloom"), (45, "Vileplume")]),
    "Paras": ("bug", [(46, "Paras"), (47, "Parasect"), (127, "Spore Parasect")]),
    "Venonat": ("bug", [(48, "Venonat"), (49, "Venomoth"), (123, "Wing Venomoth")]),
    "Diglett": ("ground", [(50, "Diglett"), (51, "Dugtrio"), (76, "Quake Dugtrio")]),
    "Meowth": ("normal", [(52, "Meowth"), (53, "Persian"), (59, "Royal Persian")]),
    "Psyduck": ("water", [(54, "Psyduck"), (55, "Golduck"), (134, "Wave Golduck")]),
    "Mankey": ("fighting", [(56, "Mankey"), (57, "Primeape"), (68, "Fury Primeape")]),
    "Growlithe": ("fire", [(58, "Growlithe"), (59, "Arcanine"), (146, "Solar Arcanine")]),
    "Poliwag": ("water", [(60, "Poliwag"), (61, "Poliwhirl"), (62, "Poliwrath")]),
    "Abra": ("psychic", [(63, "Abra"), (64, "Kadabra"), (65, "Alakazam")]),
    "Machop": ("fighting", [(66, "Machop"), (67, "Machoke"), (68, "Machamp")]),
    "Bellsprout": ("grass", [(69, "Bellsprout"), (70, "Weepinbell"), (71, "Victreebel")]),
    "Tentacool": ("water", [(72, "Tentacool"), (73, "Tentacruel"), (130, "Tide Tentacruel")]),
    "Geodude": ("rock", [(74, "Geodude"), (75, "Graveler"), (76, "Golem")]),
    "Ponyta": ("fire", [(77, "Ponyta"), (78, "Rapidash"), (146, "Flare Rapidash")]),
    "Slowpoke": ("water", [(79, "Slowpoke"), (80, "Slowbro"), (131, "Sage Slowbro")]),
    "Magnemite": ("electric", [(81, "Magnemite"), (82, "Magneton"), (145, "Arc Magneton")]),
    "Doduo": ("normal", [(84, "Doduo"), (85, "Dodrio"), (144, "Gale Dodrio")]),
    "Seel": ("water", [(86, "Seel"), (87, "Dewgong"), (131, "Frost Dewgong")]),
    "Grimer": ("poison", [(88, "Grimer"), (89, "Muk"), (110, "Sludge Muk")]),
    "Shellder": ("water", [(90, "Shellder"), (91, "Cloyster"), (131, "Pearl Cloyster")]),
    "Gastly": ("ghost", [(92, "Gastly"), (93, "Haunter"), (94, "Gengar")]),
    "Drowzee": ("psychic", [(96, "Drowzee"), (97, "Hypno"), (150, "Mind Hypno")]),
    "Krabby": ("water", [(98, "Krabby"), (99, "Kingler"), (130, "Claw Kingler")]),
    "Voltorb": ("electric", [(100, "Voltorb"), (101, "Electrode"), (145, "Surge Electrode")]),
    "Exeggcute": ("grass", [(102, "Exeggcute"), (103, "Exeggutor"), (3, "Apex Exeggutor")]),
    "Cubone": ("ground", [(104, "Cubone"), (105, "Marowak"), (112, "Bone Marowak")]),
    "Koffing": ("poison", [(109, "Koffing"), (110, "Weezing"), (89, "Smog Weezing")]),
    "Rhyhorn": ("rock", [(111, "Rhyhorn"), (112, "Rhydon"), (142, "Iron Rhydon")]),
    "Horsea": ("water", [(116, "Horsea"), (117, "Seadra"), (130, "Abyss Seadra")]),
    "Goldeen": ("water", [(118, "Goldeen"), (119, "Seaking"), (134, "Crown Seaking")]),
    "Staryu": ("water", [(120, "Staryu"), (121, "Starmie"), (134, "Nova Starmie")]),
    "Magikarp": ("water", [(129, "Magikarp"), (130, "Gyarados"), (131, "Leviathan Gyarados")]),
    "Eevee": ("normal", [(133, "Eevee"), (134, "Vaporeon"), (135, "Jolteon")]),
    "Omanyte": ("rock", [(138, "Omanyte"), (139, "Omastar"), (141, "Ancient Omastar")]),
    "Kabuto": ("rock", [(140, "Kabuto"), (141, "Kabutops"), (142, "Apex Kabutops")]),
    "Dratini": ("dragon", [(147, "Dratini"), (148, "Dragonair"), (149, "Dragonite")]),
}

STARTERS = {
    name: {
        "type_key": type_key,
        "type_emoji": TYPE_META[type_key]["emoji"],
        "color": TYPE_META[type_key]["color"],
        "stages": [{"id": pid, "name": sname} for pid, sname in stages],
    }
    for name, (type_key, stages) in EVOLVING_GEN1_STARTERS.items()
}

WILD_TYPES = {
    "pidgey": {"name": "Pidgey", "emoji": "🕊️", "id": 16, "zone": "meadow"},
    "geodude": {"name": "Geodude", "emoji": "🪨", "id": 74, "zone": "rock"},
    "magikarp": {"name": "Magikarp", "emoji": "🐟", "id": 129, "zone": "water"},
    "zapdos": {"name": "Zapdos", "emoji": "⚡", "id": 145, "zone": "storm"},
}

# Team Rocket traps (replacing Snorlax & Gengar)
SLEEP_TRAPS = {
    "arbok": {"name": "Team Rocket Arbok", "emoji": "🐍", "id": 24},
    "weezing": {"name": "Team Rocket Weezing", "emoji": "💨", "id": 110},
}

GOAL = {"pidgey": 2, "geodude": 1, "magikarp": 1, "zapdos": 1}

ZONE_STYLES = {
    "meadow": {"bg": "#dcfce7", "border": "#86efac", "label": "Meadow"},
    "rock": {"bg": "#e7e5e4", "border": "#a8a29e", "label": "Rocky Crags"},
    "water": {"bg": "#e0f2fe", "border": "#7dd3fc", "label": "Lagoon"},
    "storm": {"bg": "#fef9c3", "border": "#fde047", "label": "Storm Ridge"},
}


def total_maps_for(starter_name: str) -> int:
    # Always 2 evolution maps (Base -> Evo 1 -> Evo 2)
    return max(2, len(STARTERS[starter_name]["stages"]) - 1)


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


def new_journey_state(starter: str = "Bulbasaur", started: bool = False) -> dict:
    safe_starter = starter if starter in STARTERS else "Bulbasaur"
    maps_total = total_maps_for(safe_starter)
    return {
        "starter": safe_starter,
        "started": started,
        "stage_idx": 0,
        "maps_total": maps_total,
        "completed": False,
        "pos": START_POS,
        "counts": {k: 0 for k in GOAL},
        "evo_anim": False,
        "sleep_anim": False,
        "msg": f"Map 1/{maps_total}: Dodge Team Rocket & evolve twice!",
    }
