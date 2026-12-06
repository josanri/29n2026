"""Dónde está el archivo de cada debate: `src/data/<año>/generales/debates/<slug>.json`, una carpeta por elección."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "src" / "data"
DEFAULT_YEAR = "2026"


def debate_folders() -> list[Path]:
    """Every folder of debates that exists, the oldest election first."""
    return sorted([*DATA.glob("*/generales/debates"), *DATA.glob("repeticiones/*/generales/debates")])


def folder_for(date: str | None, election: str | None = None) -> Path:
    """The folder of the election of a debate.

    `election` is the id of the election (`1993/generales`, `repeticiones/2016/generales`): it is needed when the
    year of the date is not the folder (the repeat elections). Without it, the year of the date (AAAA-MM-DD) or 2026.
    """
    if election:
        return DATA / election / "debates"
    year = (date or "")[:4]
    return DATA / (year if year.isdigit() else DEFAULT_YEAR) / "generales" / "debates"


def debate_file(slug: str) -> Path | None:
    """The file of a debate in any folder, or None when it does not exist."""
    return next((folder / f"{slug}.json" for folder in debate_folders() if (folder / f"{slug}.json").exists()), None)
