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
    # Rebuild pok.csv from the newest data/raw/PokemonGoApi/pokemon_forms_*.csv.
    python scripts/update_lookup_table.py

    # Fetch fresh forms + evolution lines from pokemon-go-api first.
    python scripts/update_lookup_table.py --fetch-forms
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
DEFAULT_FORMS_DIR = PROJECT_ROOT / "data" / "raw" / "PokemonGoApi"
DEFAULT_LOOKUP_TABLE_PATH = PROJECT_ROOT / "data" / "processed" / "pok.csv"

from src.data_files import find_latest_file
from src import pokemon_go_api
from src.lookup_table import build_lookup_table, describe_unmatched, find_unmatched
from src.PvP import load_pvp_rankings

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--fetch-forms", action="store_true", help="Fetch a fresh forms list from pokemon-go-api"
    )
    parser.add_argument("--lookup-table", default=str(DEFAULT_LOOKUP_TABLE_PATH))
    parser.add_argument(
        "--pvpoke-dir", default=str(DEFAULT_PVPOKE_DIR), help="Directory with rankings/forms CSVs"
    )
    parser.add_argument(
    "--forms-dir", default=str(DEFAULT_FORMS_DIR), help="Directory containing forms CSVs.",
    )
    parser.add_argument(
        "--forms-file", default=None, help="Path to a specific pokemon_forms CSV. Defaults to the newest one in --data-dir.",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    if args.fetch_forms:
        forms_df = pokemon_go_api.pokedex_to_forms(pokemon_go_api.fetch_pokedex())
        pokemon_go_api.save_forms(forms_df, args.forms_dir)
    else:
        forms_path = args.forms_file or find_latest_file(FORMS_FILE_PATTERN, args.forms_dir)
        logger.info("Loading forms from %s", forms_path)
        forms_df = pd.read_csv(forms_path)
        forms_df["evo_ids"] = forms_df["evo_ids"].apply(ast.literal_eval)

    pok_df = build_lookup_table(forms_df)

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