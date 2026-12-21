#!/usr/bin/env python3
"""
Rebuild data/processed/pok.csv, the lookup table mapping every
(Pokémon, form, shadow) combination to its PvPoke display name and
Pokémon GO search string.

Run this after a Pokémon GO content update adds new species/forms.
For normal day-to-day use (just generating search strings for the
current rankings), you don't need this script — pok.csv is already
committed and generate_PvP_search_strings.py reads it directly.

Usage:
    # Rebuild pok.csv using the existing data/raw/pokemon_forms_*.csv
    # and reusing cached evolution-line data wherever possible.
    python scripts/update_lookup_table.py

    # Also fetch a fresh forms list from pogoapi first.
    python scripts/update_lookup_table.py --fetch-forms

    # Force re-fetching every evolution line from PogoAPI.
    python scripts/update_lookup_table.py --fetch-evolutions
"""

import argparse
import ast
import logging
import sys
from pathlib import Path

import pandas as pd

# Anchored to the project root, not the current working directory, so the
# script behaves the same whether you run it as `python
# scripts/update_lookup_table.py` from the repo root or launch it some
# other way (double-click, IDE "run" button, etc.).
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
FORMS_FILE_PATTERN = "pokemon_forms_*.csv"
DEFAULT_PVPOKE_DIR = PROJECT_ROOT / "data" / "raw" / "PvPoke"
FORMS_DIRS = {
    "pokemon-go-api": PROJECT_ROOT / "data" / "raw" / "PokemonGoApi",
    "pogoapi": PROJECT_ROOT / "data" / "raw" / "PogoAPI",  # older source, kept as fallback/for comparison
}
DEFAULT_LOOKUP_TABLE_PATH = PROJECT_ROOT / "data" / "processed" / "pok.csv"

from src.data_files import find_latest_file
# from src.fetch_evolutions import build_evolution_cache
from src.pogoapi import (
    fetch_pokemon_evolutions, build_evolution_parents, 
    build_evolution_cache, fetch_pokemon_forms, save_pokemon_forms
)
from src import pokemon_go_api
from src.lookup_table import build_lookup_table, describe_unmatched, find_unmatched
from src.PvP import load_pvp_rankings

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source", choices=sorted(FORMS_DIRS), default="pokemon-go-api",
        help="Where forms and evolutions come from (default: pokemon-go-api; pogoapi is the old fallback)",
    )
    parser.add_argument(
        "--fetch-forms", action="store_true", help="Fetch a fresh forms list from the chosen source"
    )
    parser.add_argument(
        "--fetch-evolutions",
        action="store_true",
        help="pogoapi only: re-fetch every evolution line instead of reusing the cache",
    )
    parser.add_argument("--lookup-table", default=str(DEFAULT_LOOKUP_TABLE_PATH))
    parser.add_argument(
        "--pvpoke-dir", default=str(DEFAULT_PVPOKE_DIR), help="Directory with rankings/forms CSVs"
    )
    parser.add_argument(
    "--forms-dir", default=None, help="Directory containing forms CSVs (default: data/raw/<source folder>).",
    )
    parser.add_argument(
        "--forms-file", default=None, help="Path to a specific pokemon_forms CSV. Defaults to the newest one in --data-dir.",
    )
    return parser.parse_args()


def load_evo_cache(existing_lookup_path, dex_numbers, force_refetch):
    """
    Build a {dex: [evo_ids...]} cache using PogoAPI.

    Reuses evolution data already stored in pok.csv where possible.
    New Pokémon are fetched from PogoAPI. With force_refetch=True,
    all evolution lines are rebuilt.
    """
    cache = {}

    if not force_refetch and Path(existing_lookup_path).exists():
        old = pd.read_csv(existing_lookup_path)
        old["evo_ids"] = old["evo_ids"].apply(ast.literal_eval)
        cache = dict(zip(old["dex"], old["evo_ids"]))

    dex_numbers = set(dex_numbers)

    if force_refetch:
        missing = sorted(dex_numbers)
    else:
        missing = sorted(dex_numbers - cache.keys())

    if missing:
        logger.info(
            "Fetching evolution data from PogoAPI for %d Dex numbers",
            len(missing),
        )

        evolutions = fetch_pokemon_evolutions()
        parents = build_evolution_parents(evolutions)

        cache.update(
            build_evolution_cache(missing, parents)
        )

    return cache


def main():
    args = parse_args()

    forms_dir = args.forms_dir or FORMS_DIRS[args.source]
    new_source = args.source == "pokemon-go-api"

    if args.fetch_forms and new_source:
        forms_df = pokemon_go_api.pokedex_to_forms(pokemon_go_api.fetch_pokedex())
        pokemon_go_api.save_forms(forms_df, forms_dir)
    elif args.fetch_forms:
        forms_df = fetch_pokemon_forms()
        save_pokemon_forms(forms_df, forms_dir)
    else:
        forms_path = args.forms_file or find_latest_file(FORMS_FILE_PATTERN, forms_dir)
        logger.info("Loading forms from %s", forms_path)
        forms_df = pd.read_csv(forms_path)
        if "evo_ids" in forms_df:
            forms_df["evo_ids"] = forms_df["evo_ids"].apply(ast.literal_eval)

    # pokemon-go-api carries per-form evolution lines; pogoapi needs its own evolution lookup.
    evo_cache = None if new_source else load_evo_cache(
        args.lookup_table, forms_df["pokemon_id"].unique(), args.fetch_evolutions
    )

    pok_df = build_lookup_table(forms_df, evo_cache)

    # Validate against the current rankings before saving.
    leagues = load_pvp_rankings(args.pvpoke_dir)
    for league_name, league_df in leagues.items():
        unmatched = find_unmatched(league_df, pok_df)
        if unmatched.empty:
            continue

        logger.warning("Unmatched Pokémon in %s: %d", league_name, len(unmatched))
        print(describe_unmatched(unmatched, pok_df).to_string(index=False))

    Path(args.lookup_table).parent.mkdir(parents=True, exist_ok=True)
    pok_df.to_csv(args.lookup_table, index=False)
    logger.info("Saved %d rows to %s", len(pok_df), args.lookup_table)


if __name__ == "__main__":
    main()