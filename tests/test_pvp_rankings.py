import os
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.PvP import load_pvp_rankings

OLD, NEW = datetime(2026, 9, 10).timestamp(), datetime(2026, 12, 21).timestamp()


def make_files(tmp_path, files):
    for name, mtime in files.items():
        path = tmp_path / name
        path.write_text("Pokemon\nAzumarill\n")
        os.utime(path, (mtime, mtime))


def test_regular_leagues_always_and_current_cups(tmp_path):
    make_files(tmp_path, {
        "cp500_little_overall_rankings.csv": OLD,
        "cp1500_all_overall_rankings.csv": OLD,
        "cp1500_holiday_cup_overall_rankings.csv": NEW,
        "cp2500_all_overall_rankings_a.csv": OLD,
        "cp2500_all_overall_rankings_b.csv": NEW,      # newest UL wins
        "cp2500_mega_overall_rankings.csv": OLD,       # stale cup: dropped
        "cp10000_all_overall_rankings.csv": OLD,
    })
    leagues = load_pvp_rankings(tmp_path)
    assert list(leagues) == ["LL", "GL", "GL Holiday Cup", "UL", "ML"]
    assert [df.attrs["outdated"] for df in leagues.values()] == [True, True, False, False, True]


def test_league_filter_keeps_its_current_cups(tmp_path):
    make_files(tmp_path, {
        "cp1500_all_overall_rankings.csv": OLD,
        "cp1500_holiday_cup_overall_rankings.csv": NEW,
        "cp2500_all_overall_rankings.csv": NEW,
    })
    assert list(load_pvp_rankings(tmp_path, league="GL")) == ["GL", "GL Holiday Cup"]
    assert load_pvp_rankings(tmp_path, league="ML") == {}
