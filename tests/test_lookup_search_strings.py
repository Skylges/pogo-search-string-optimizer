import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.search_strings import lookup_search_strings

# Darmanitan has no "Normal" form in the forms source; Sirfetch'd only has "Galarian".
POK_DF = pd.DataFrame(
    [
        ("Shadow Darmanitan", "Galarian_standard", "554,555&galar&shadow"),
        ("Shadow Darmanitan", "Standard", "554,555&shadow"),
        ("Shadow Darmanitan", "Zen", "554,555&shadow"),
        ("Sirfetch'd", "Galarian", "83,865&galar&!shadow"),
    ],
    columns=["dialgadex_name", "form", "search_string"],
)


def raid(name, form=float("nan"), **kwargs):
    return lookup_search_strings([{"Pokemon": name, "Form": form}], POK_DF, mode="Raid", **kwargs)


def test_raid_empty_form_matches_non_regional_forms():
    assert raid("Shadow Darmanitan") == ["554,555&shadow"]


def test_raid_regional_form_matches_regional_variant_name():
    assert raid("Shadow Darmanitan", "Galarian") == ["554,555&galar&shadow"]


def test_raid_empty_form_falls_back_for_regional_only_species():
    assert raid("Sirfetch'd") == ["83,865&galar"]


def test_non_shadow_matches_shadow_too_unless_excluded():
    assert raid("Sirfetch'd") == ["83,865&galar"]
    assert raid("Sirfetch'd", exclude_shadow=True) == ["83,865&galar&!shadow"]
    assert raid("Shadow Darmanitan") == ["554,555&shadow"]  # shadow entries keep &shadow
