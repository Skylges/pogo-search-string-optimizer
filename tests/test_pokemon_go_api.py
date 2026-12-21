import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.pokemon_go_api import pokedex_to_forms


def species(dex, sid, form_id=None, evolutions=(), region_forms=None, name=None):
    return {
        "dexNr": dex, "id": sid, "formId": form_id or sid, "names": {"English": name or sid.title()},
        "evolutions": [{"id": i, "formId": f} for i, f in evolutions], "regionForms": region_forms or {},
    }


POKEDEX = [
    # Nidoran F and M share formId "NIDORAN": lines must not mix.
    species(29, "NIDORAN_FEMALE", "NIDORAN", [("NIDORINA", "NIDORINA")], name="Nidoran♀"),
    species(30, "NIDORINA", evolutions=[("NIDOQUEEN", "NIDOQUEEN")]),
    species(31, "NIDOQUEEN"),
    species(32, "NIDORAN_MALE", "NIDORAN", [("NIDORINO", "NIDORINO")], name="Nidoran♂"),
    species(33, "NIDORINO"),
    # Darumaka evolves into Standard; Zen is a form change; Galarian has its own line.
    species(554, "DARUMAKA", evolutions=[("DARMANITAN", "DARMANITAN_STANDARD")]),
    species(555, "DARMANITAN", region_forms={
        "DARMANITAN_STANDARD": species(555, "DARMANITAN", "DARMANITAN_STANDARD"),
        "DARMANITAN_ZEN": species(555, "DARMANITAN", "DARMANITAN_ZEN"),
        "DARMANITAN_GALARIAN_STANDARD": species(555, "DARMANITAN", "DARMANITAN_GALARIAN_STANDARD"),
    }),
]


def evo(df, dex, form):
    return df[(df.pokemon_id == dex) & (df.form == form)].evo_ids.iloc[0]


def test_shared_form_ids_keep_separate_lines():
    df = pokedex_to_forms(POKEDEX)
    assert evo(df, 31, "Normal") == [29, 30, 31]
    assert evo(df, 33, "Normal") == [32, 33]


def test_form_change_borrows_line_but_regional_form_does_not():
    df = pokedex_to_forms(POKEDEX)
    assert evo(df, 555, "Standard") == [554, 555]
    assert evo(df, 555, "Zen") == [554, 555]
    assert evo(df, 555, "Galarian_standard") == [555]
