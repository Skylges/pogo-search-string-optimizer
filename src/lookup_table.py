"""
Build the pok_df lookup table: one row per (Pokémon, form, shadow) with
its PvPoke display name and its optimized Pokémon GO search string.

This is the data pipeline behind pok.csv. Normal usage (generating
search strings for the current rankings) only needs the finished
pok.csv — this module is what scripts/update_lookup_table.py uses to
regenerate it after a game content update.

Two columns are easy to misread, so worth calling out up front:

- `shadow`: every species/form gets both a normal and a Shadow row,
  regardless of whether that Shadow variant actually exists in the
  game yet. See build_base_table() for why.
- `evo_ids`: NOT every Pokémon that could ever evolve from this dex
  number. It's the specific pre-evolution chain that can become *this*
  particular PvPoke-ranked form — e.g. Alolan Raichu's evo_ids is
  [26], not [172, 25, 26], because there is no Alolan Pichu or Pikachu.
  See apply_evo_ids().
"""

import logging

import pandas as pd
import numpy as np

from config.forms import (
    EXTRA_FORMS,
    FORM_SUFFIX,
    PVPOKE_FORM_EXCEPTIONS,
    PVPOKE_NAME_EXCEPTIONS,
    REGIONAL_FORMS,
)

logger = logging.getLogger(__name__)


def build_base_table(forms_df):
    """
    Rename forms columns to our schema and add shadow-variant rows.

    IMPORTANT: every (dex, form) row is duplicated into a `shadow=True`
    and `shadow=False` version unconditionally. This does NOT mean every
    Pokémon actually has a Shadow form obtainable in-game — the source's
    "which Pokémon can be Shadow" data is not reliable, so rather
    than under-report and miss real Shadow mons, every row gets a Shadow
    variant. Treat the `shadow=True` rows as "if this exists as a
    Shadow, here's its search string", not as a claim that it exists.
    """
    pok_df = forms_df.rename(columns={"pokemon_id": "dex", "pokemon_name": "name"}).copy()

    # Normalize apostrophes (the source may use a curly quote; damn you Farfetch'd).
    pok_df["name"] = pok_df["name"].str.replace("’", "'", regex=False)

    pok_df["shadow"] = False

    shadow_rows = pok_df.copy()
    shadow_rows["shadow"] = True

    pok_df = pd.concat([pok_df, shadow_rows], ignore_index=True)
    return pok_df.sort_values(["dex", "form", "shadow"]).reset_index(drop=True)


def build_pvpoke_names(pok_df):
    """Add the `pvpoke_name` column, matching PvPoke's display naming."""
    pok_df = pok_df.copy()

    pok_df["pvpoke_name"] = (
        pok_df["name"] + " (" + pok_df["form"].replace(FORM_SUFFIX).str.replace("_", " ") + ")"
    )

    # Base/no-suffix forms: just the species name.
    pok_df.loc[pok_df["form"].isin(["Normal", "Confined"]), "pvpoke_name"] = pok_df["name"]

    # Species whose source form has no PvP-relevant stat difference.
    pok_df.loc[pok_df["name"].isin(PVPOKE_FORM_EXCEPTIONS), "pvpoke_name"] = pok_df["name"]

    # One-off name overrides.
    pok_df["pvpoke_name"] = pok_df["pvpoke_name"].replace(PVPOKE_NAME_EXCEPTIONS)

    # Shadow suffix.
    pok_df["pvpoke_name"] = pok_df.apply(
        lambda row: f"{row['pvpoke_name']} (Shadow)" if row["shadow"] else row["pvpoke_name"],
        axis=1,
    )

    return pok_df

def build_dialgadex_names(pok_df):
    """Build DialgaDex names from Pokémon names, removing Mega/X/Y variants."""
    pok_df["dialgadex_name"] = pok_df["name"].str.replace(
        r"^Mega ", "", regex=True
    ).str.replace(
        r" [XY]$", "", regex=True
    ).str.replace(
        r"^Primal ", "", regex=True
    )

    pok_df["dialgadex_name"] = pok_df["dialgadex_name"].where(
        ~pok_df["shadow"],
        "Shadow " + pok_df["dialgadex_name"],
    )

    return pok_df


def apply_evo_ids(pok_df):
    """
    Fill in `evo_ids`, the dex numbers that can become *this exact row's*
    form (per-form lines come from pokemon-go-api). This is what lets the
    search string also catch an un-evolved copy in storage (e.g. Vulpix,
    37, shows up for Ninetales). Regional forms only list their own line:
    Alolan Raichu is [26], since there is no Alolan Pichu or Pikachu.
    Rows without a line (EXTRA_FORMS) borrow the species' Normal line.
    """
    pok_df = pok_df.copy()
    has = pok_df["evo_ids"].apply(lambda v: isinstance(v, list))
    normal = pok_df[has & (pok_df["form"] == "Normal")].groupby("dex")["evo_ids"].first()
    pok_df.loc[~has, "evo_ids"] = pok_df.loc[~has, "dex"].map(lambda d: normal.get(d, [d]))
    return pok_df


def _get_form_search_name(form):
    return REGIONAL_FORMS.get(form, form.lower())


def _make_search_string(dex, form, shadow, form_groups):
    forms = form_groups.get(dex, set())

    if form in REGIONAL_FORMS:
        form_string = f"&{_get_form_search_name(form)}"
    else:
        # Any non-regional form (Normal, but also Darmanitan Standard/Zen):
        # exclude every regional variant. Other forms (Giratina Altered vs
        # Origin) can't be filtered in Pokémon GO's search.
        form_string = "".join(
            f"&!{name}" for name in sorted({_get_form_search_name(f) for f in forms if f in REGIONAL_FORMS})
        )

    form_string += "&shadow" if shadow else "&!shadow"
    return form_string


def build_search_strings(pok_df):
    """Add the `search_string` column used to filter the in-game Pokémon list."""
    pok_df = pok_df.copy()

    form_groups = pok_df.groupby("dex")["form"].apply(set).to_dict()

    pok_df["search_string"] = pok_df.apply(
        lambda row: ",".join(map(str, row["evo_ids"]))
        + _make_search_string(row["dex"], row["form"], row["shadow"], form_groups),
        axis=1,
    )

    return pok_df


def build_lookup_table(forms_df):
    """Run the full pipeline: raw forms_df (with per-form evo_ids) -> finished pok_df."""
    # Every source form is kept: cosmetic forms share their species' search string and are de-duplicated at lookup.
    extra = pd.DataFrame(EXTRA_FORMS, columns=["pokemon_id", "pokemon_name", "form"])
    forms_df = pd.concat([forms_df, extra], ignore_index=True).drop_duplicates(["pokemon_id", "form"])
    pok_df = build_base_table(forms_df)
    pok_df = build_pvpoke_names(pok_df)
    pok_df = apply_evo_ids(pok_df)
    pok_df = build_dialgadex_names(pok_df)
    pok_df = build_search_strings(pok_df)
    return pok_df


def find_unmatched(league_df, pok_df):
    """Rows in a league's rankings that have no matching pvpoke_name in pok_df."""
    merged = league_df.merge(
        pok_df,
        left_on=league_df["Pokemon"].str.lower(),
        right_on=pok_df["pvpoke_name"].str.lower(),
        how="left",
    )
    return merged[merged["pvpoke_name"].isna()]


def describe_unmatched(unmatched_df, pok_df):
    """Attach the pok_df entries for the same Dex, to help diagnose a mismatch."""
    df = unmatched_df.merge(pok_df, left_on="Dex", right_on="dex", how="left")
    return df[["Pokemon", "Dex", "pvpoke_name_y"]]