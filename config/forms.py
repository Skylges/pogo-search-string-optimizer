"""
Static configuration for Pokémon form handling.

This is all data, not logic — it's kept separate from src/ so that
updating for a new Pokémon GO release (new forms, new exceptions)
never requires touching the transformation code.
"""

# (dex, form) -> form name PvPoke uses, where the game master's differs.
FORM_RENAMES = {
    (678, "Normal"): "Male",      # Meowstic: base entry is the male form
    (421, "Sunny"): "Sunshine",   # Cherrim
}

# Conversion from the form name the forms source uses to the form name PvPoke uses.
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
# Maps source form name -> the keyword used in the in-game search string.
REGIONAL_FORMS = {
    "Alola": "alola",
    "Galarian": "galar",  # source: "Galarian" / Pokémon GO search: "galar"
    "Hisuian": "hisui",
    "Paldea": "paldea",
    "Galarian_standard": "galar",  # For Darmanitan
}

# Pokémon whose source form should NOT get a form suffix in PvPoke naming,
# because the form has identical PvP stats to the base form.
PVPOKE_FORM_EXCEPTIONS = {
    "Florges", "Floette", "Squawkabilly", "Mimikyu", "Frillish", "Jellicent",
    "Pyroar", "Maushold", "Gastrodon", "Toxtricity",
    "Dudunsparce", "Spinda", "Furfrou",
    "Sawsbuck", "Basculin", "Polteageist", "Shellos",
    "Deerling", "Vivillon", "Flabebe", "Unown", "Sinistcha",
    "Scatterbug", "Minior",
}

# Forms PvPoke ranks that pokemon-go-api doesn't list yet: (dex, name, form).
EXTRA_FORMS = [
    (150, "Mewtwo", "A"),
    (898, "Calyrex", "Shadow_rider"),
]

# One-off name overrides where PvPoke's naming diverges from the source's.
PVPOKE_NAME_EXCEPTIONS = {
    "Nidoran♀": "Nidoran Female",
    "Nidoran♂": "Nidoran Male",
    "Mime Jr.": "Mime (Jr)",
    "Minior": "Minior (Core)",  # the source lists the cosmetic core colors (Blue, Red, ...)
}

# Only forms that are relevant and filterable in Pokemon Go search strings.
DIALGADEX_FORM_MAP = {
    "Alolan": "Alola",
    "Galarian": "Galarian",
    "Hisuian": "Hisuian",
    "Paldean": "Paldea",
}
