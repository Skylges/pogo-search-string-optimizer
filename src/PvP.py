"""
Load PvPoke "overall rankings" CSV exports, dated by file modification time:
- the newest file of each regular league (LL, GL, UL, ML), always;
- every cup file (e.g. cp1500_holiday_cup_...) modified on the latest date.
Each DataFrame carries df.attrs["date"] and df.attrs["outdated"] (older than the latest date).
"""

import logging
import re
from datetime import date
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)

# PvPoke export name, optionally followed by anything (e.g. a date): cp<CP>_<cup>_overall_rankings*.csv
RANKINGS_FILE_RE = re.compile(r"cp(\d+)_(\w+?)_overall_rankings(_.*)?\.csv")

# CP cap -> short league code, in display order.
LEAGUE_CODES = {"500": "LL", "1500": "GL", "2500": "UL", "10000": "ML"}

# Cup names that mean the league's regular (open) format.
REGULAR_CUPS = {"all", "little"}


def load_pvp_rankings(data_dir=".", league=None):
    """
    Load the newest regular file per league plus every cup file from the
    latest modification date, optionally only one league code ("GL").
    The csv's are manually downloaded from PvPoke.

    Returns a dict in display order, e.g.
    {"LL": df, "GL": df, "GL Holiday Cup": df, "UL": df, "ML": df}.
    """
    files = []  # (cp, cup, mtime, path)
    for path in Path(data_dir).glob("cp*_overall_rankings*.csv"):
        m = RANKINGS_FILE_RE.fullmatch(path.name)
        if m:
            files.append((int(m.group(1)), m.group(2), path.stat().st_mtime, path))
        else:
            logger.warning("Skipping %s: expected cp<CP>_<cup>_overall_rankings*.csv", path.name)

    if not files:
        raise FileNotFoundError(f"No PvPoke rankings CSVs found in '{Path(data_dir).resolve()}'")

    latest = max(date.fromtimestamp(mtime) for _, _, mtime, _ in files)
    chosen = {}  # label -> (sort key, path, date)

    for cp, cup, mtime, path in files:
        code = LEAGUE_CODES.get(str(cp), f"CP{cp}")
        if league and code != league:
            continue
        day = date.fromtimestamp(mtime)
        regular = cup in REGULAR_CUPS
        if not regular and day != latest:
            continue  # cups only count while they are current
        label = code if regular else f"{code} {cup.replace('_', ' ').title()}"
        if label not in chosen or mtime > chosen[label][0][2]:
            chosen[label] = ((cp, not regular, mtime, label), path, day)

    leagues = {}
    for label, (_, path, day) in sorted(chosen.items(), key=lambda kv: (kv[1][0][0], kv[1][0][1], kv[1][0][3])):
        df = pd.read_csv(path, header=0)
        df.attrs["date"] = day
        df.attrs["outdated"] = day < latest
        if df.attrs["outdated"]:
            logger.warning("%s rankings are from %s, older than the latest download (%s): %s", label, day, latest, path.name)
        else:
            logger.info("Loading %s rankings from %s", label, path)
        leagues[label] = df

    if not leagues:
        logger.warning("No %s rankings found", league)

    return leagues


def rankings_date_note(df):
    """Header note like '(rankings 2026-09-10, OLDER than the latest download)'."""
    note = f"(rankings {df.attrs.get('date')}"
    return note + (", OLDER than the latest download)" if df.attrs.get("outdated") else ")")


def print_pvp_rankings(league_name, league_df, top_n = 10):
            print("=" * 40)
            print(f" {league_name} - Rankings {rankings_date_note(league_df)}")
            print("=" * 40)
            print(league_df.head(top_n).to_string(index=True, columns=["Pokemon", "Fast Move", "Charged Move 1", "Charged Move 2"]))