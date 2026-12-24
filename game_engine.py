import random

GRID_SIZE = 11
START_POS = (5, 5)

TYPE_META = {
    "grass": {"emoji": "🌿", "label": "Grass", "color": "#15803d"},
    "fire": {"emoji": "🔥", "label": "Fire", "color": "#dc2626"},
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
    "Poliwag": ("water", [(60, "Poliw
