import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.lookup_table import _make_search_string

FORM_GROUPS = {555: {"Galarian_standard", "Standard", "Zen"}, 487: {"Altered", "Origin"}}


def test_non_normal_base_form_excludes_regional_variant():
    assert _make_search_string(555, "Standard", True, FORM_GROUPS) == "&!galar&shadow"


def test_regional_form_requires_its_keyword():
    assert _make_search_string(555, "Galarian_standard", False, FORM_GROUPS) == "&galar&!shadow"


def test_species_without_regional_variant_gets_no_form_filter():
    assert _make_search_string(487, "Origin", False, FORM_GROUPS) == "&!shadow"
