"""
Static configuration for Pokémon form handling.

This is all data, not logic — it's kept separate from src/ so that
updating for a new Pokémon GO release (new forms, new exceptions)
never requires touching the transformation code.
"""

# Conversion from the form name pogoapi uses to the form name PvPoke uses.
FORM_SUFFIX = {
    "Alola": "Alolan",
    "Paldea": "Paldean",
    "Complete": "Complete Forme",
    "Fifty_percent": "50% Forme",
    "Ten_percent": "10% Forme",
    "Paldea_aqua": "Aqua",
    "Paldea_blaze": "Blaze",
    "Paldea_combat": "Combat",
    "Pompom": "Pom-Pom",
    "Pau": "Pa'u",
    "Galarian_standard": "Galarian",
    "A": "Armored",  # Mewtwo (A). Unown (A) is fixed via PVPOKE_FORM_EXCEPTIONS.
    "Crowned_sword": "Crowned Sword",
    "Crowned_shield": "Crowned Shield",
    "Dawn_wings": "Dawn Wings",
    "Dusk_mane": "Dusk Mane",
}

# Forms that are filterable in the Pokémon GO search bar.
# Maps pogoapi form name -> the keyword used in the in-game search string.
REGIONAL_FORMS = {
    "Alola": "alola",
    "Galarian": "galar",  # Pogoapi: "Galarian" / Pokémon GO search: "galar"
    "Hisuian": "hisui",
    "Paldea": "paldea",
    "Galarian_standard": "galar",  # For Darmanitan
}

# Pokémon whose pogoapi form should NOT get a form suffix in PvPoke naming,
# because the form has identical PvP stats to the base form.
PVPOKE_FORM_EXCEPTIONS = {
    "Florges", "Floette", "Squawkabilly", "Mimikyu", "Frillish", "Jellicent",
    "Pyroar", "Runerigus", "Maushold", "Gastrodon", "Toxtricity",
    "Dudunsparce", "Spinda", "Furfrou", "Perrserker", "Sirfetch'd", "Obstagoon",
    "Sawsbuck", "Basculin", "Polteageist", "Shellos",
    "Deerling", "Mr. Rime", "Vivillon", "Flabebe", "Unown", "Sinistcha",
    "Scatterbug", "Minior",
}

# PVPOKE_FORM_EXCEPTIONS = {
#     "Florges", "Floette", "Squawkabilly", "Mimikyu", "Frillish", "Jellicent",
#     "Pyroar", "Runerigus", "Maushold", "Gastrodon", "Toxtricity",
#     "Dudunsparce", "Spinda", "Furfrou", "Perrserker", "Sirfetch'd",
#     "Obstagoon", "Sawsbuck", "Basculin", "Polteageist", "Shellos",
#     "Deerling", "Mr. Rime", "Vivillon", "Flabebe", "Unown", "Sinistcha",
#     "Scatterbug",
# }


# Forms PvPoke ranks that a data source doesn't list yet: (dex, name, form).
# pogoapi lacks the Hisuian ones, pokemon-go-api lacks Armored Mewtwo and Shadow Rider Calyrex.
EXTRA_FORMS = [
    (705, "Sliggoo", "Hisuian"),
    (706, "Goodra", "Hisuian"),
    (150, "Mewtwo", "A"),
    (898, "Calyrex", "Shadow_rider"),
]

# One-off name overrides where PvPoke's naming diverges from pogoapi's.
PVPOKE_NAME_EXCEPTIONS = {
    "Nidoran♀": "Nidoran Female",
    "Nidoran♂": "Nidoran Male",
    "Mime Jr.": "Mime (Jr)",
    "Minior": "Minior (Core)",  # pogoapi lists the cosmetic core colors (Blue, Red, ...)
}

# Evolution-line overrides, applied on top of either source.
# pokemon-go-api already gets the last three right (it has no Galarian Mr. Rime
# row at all); they are kept for the pogoapi fallback.
EVO_EXCEPTIONS = {
    (26, "Alola"): [25, 26],     # Raichu (Alolan): pokemon-go-api says [26]; keep Pikachu, drop Pichu
    (122, "Galarian"): [122],    # pogoapi only: Galarian Mr. Mime can't be from Mime Jr.
    (866, "Galarian"): [122, 866],  # pogoapi only: Galarian Mr. Rime can't be from Mime Jr.
    (1000, "Normal"): [999, 1000], # pogoapi only: Gholdengo CAN be from Gimmighoul
}

# Only forms that are relevant and filterable in Pokemon Go search strings.
DIALGADEX_FORM_MAP = {
    "Alolan": "Alola",
    "Galarian": "Galarian",
    "Hisuian": "Hisuian",
    "Paldean": "Paldea",
}
