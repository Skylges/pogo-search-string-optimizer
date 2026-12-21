"""
Fetch species, forms and evolution lines from pokemon-go-api
(https://github.com/pokemon-go-api/pokemon-go-api), which is generated
from the game master and is usually more up to date than pogoapi.net.

Produces the same forms table as src/pogoapi.py (pokemon_id,
pokemon_name, form) plus an evo_ids column, so the rest of the
pipeline doesn't care which source was used.
"""

import json
import logging
import unicodedata
from datetime import date
from pathlib import Path

import pandas as pd
import requests

from config.forms import REGIONAL_FORMS

logger = logging.getLogger(__name__)

POKEDEX_URL = "https://pokemon-go-api.github.io/pokemon-go-api/api/pokedex.json"

# (dex, form) -> form name PvPoke uses, where the game master's differs.
FORM_RENAMES = {
    (678, "Normal"): "Male",      # Meowstic: base entry is the male form
    (421, "Sunny"): "Sunshine",   # Cherrim
}


def fetch_pokedex():
    """Download the full pokedex JSON (~15 MB)."""
    logger.info("Fetching pokedex from %s", POKEDEX_URL)
    response = requests.get(POKEDEX_URL, timeout=60)
    response.raise_for_status()
    return response.json()


def _key(form_id):
    # Evolution targets sometimes say MR_RIME_NORMAL where the entry itself is MR_RIME.
    return form_id.removesuffix("_NORMAL")


def _form_name(entry, species):
    """RAICHU_ALOLA -> 'Alola', DARMANITAN_GALARIAN_STANDARD -> 'Galarian_standard', base -> 'Normal'."""
    suffix = "" if entry is species else entry["formId"].removeprefix(species["id"]).lstrip("_")
    form = suffix.capitalize() if suffix and suffix != "NORMAL" else "Normal"
    return FORM_RENAMES.get((entry["dexNr"], form), form)


def _plain(name):
    """Flabébé -> Flabebe (PvPoke and pogoapi spell names without accents)."""
    return "".join(c for c in unicodedata.normalize("NFKD", name) if not unicodedata.combining(c))


def pokedex_to_forms(pokedex):
    """
    Return a DataFrame with one row per (species, form): pokemon_id,
    pokemon_name, form, evo_ids. evo_ids is this form plus every form
    that can evolve into it, walked per form (Mime Jr. -> regular
    Mr. Mime only, Alolan Vulpix -> Alolan Ninetales only).

    Forms reached by form change rather than evolution (Zen Darmanitan,
    Blade Aegislash, Silvally types) borrow the longest line among their
    species' non-regional forms.
    """
    # Base entries are keyed by species id: Nidoran F and M both have formId NIDORAN.
    base_key = {sp["id"]: _key(sp["formId"]) for sp in pokedex}

    def target_key(species_id, form_id):
        return species_id if _key(form_id) == base_key.get(species_id) else _key(form_id)

    rows = []      # (key, dex, name, form)
    parents = {}   # child key -> [parent keys]
    dex_of = {}    # key -> dex

    for species in pokedex:
        for entry in [species, *(species.get("regionForms") or {}).values()]:
            key = species["id"] if entry is species else _key(entry["formId"])
            dex_of[key] = entry["dexNr"]
            rows.append((key, entry["dexNr"], _plain(species["names"]["English"]), _form_name(entry, species)))
            for evo in entry.get("evolutions") or []:
                parents.setdefault(target_key(evo["id"], evo["formId"]), []).append(key)

    def evo_line(key):
        seen, todo = {key}, [key]
        while todo:
            for parent in parents.get(todo.pop(), []):
                if parent not in seen:
                    seen.add(parent)
                    todo.append(parent)
        return sorted({dex_of[k] for k in seen if k in dex_of})

    df = pd.DataFrame(
        [(dex, name, form, evo_line(key)) for key, dex, name, form in rows],
        columns=["pokemon_id", "pokemon_name", "form", "evo_ids"],
    )

    non_regional = ~df["form"].isin(REGIONAL_FORMS)
    longest = df[non_regional].groupby("pokemon_id")["evo_ids"].agg(lambda lines: max(lines, key=len))
    lone = non_regional & (df["evo_ids"].str.len() == 1)
    df.loc[lone, "evo_ids"] = df.loc[lone, "pokemon_id"].map(longest)

    return df.drop_duplicates(["pokemon_id", "form"]).reset_index(drop=True)


def save_forms(forms_df, data_dir="data/raw/PokemonGoApi/", on_date=None):
    """Save forms_df as pokemon_forms_MM_YYYY.csv inside data_dir and return the path."""
    on_date = on_date or date.today()
    Path(data_dir).mkdir(parents=True, exist_ok=True)
    path = Path(data_dir) / f"pokemon_forms_{on_date:%m_%Y}.csv"
    forms_df.to_csv(path, index=False)
    logger.info("Saved %d forms to %s", len(forms_df), path)
    return str(path)


if __name__ == "__main__":
    # Dev helper: python -m src.pokemon_go_api path/to/pokedex.json -> prints the forms table.
    import sys
    print(pokedex_to_forms(json.load(open(sys.argv[1], encoding="utf-8"))).to_string())
