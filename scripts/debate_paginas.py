"""Crea las páginas de debates de una elección histórica (la lista y la de cada debate) y la da de alta en el menú.

Uso: python scripts/debate_paginas.py 2008/generales
     python scripts/debate_paginas.py repeticiones/2016/generales
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

INDEX = """---
import DebateListPage from '@/components/debates/DebateListPage.astro';
import {{ debatesFor }} from '@/lib/debates';
---

<DebateListPage debates={{debatesFor('{election}')}} electionId="{election}" />
"""

SLUG = """---
/** Un debate de {label}: su página sale de `DebatePage`. */
import DebatePage from '@/components/debates/DebatePage.astro';
import {{ debatesFor }} from '@/lib/debates';
import type {{ GetStaticPaths, InferGetStaticPropsType }} from 'astro';

export const getStaticPaths = (() =>
  debatesFor('{election}').map((debate) => ({{ params: {{ slug: debate.slug }}, props: {{ debate }} }}))) satisfies GetStaticPaths;

const {{ debate }} = Astro.props as InferGetStaticPropsType<typeof getStaticPaths>;
---

<DebatePage debate={{debate}} electionId="{election}" />
"""


def main(election: str) -> None:
    label = election.replace("/generales", "").replace("repeticiones/", "la repetición de ")
    folder = ROOT / "src" / "pages" / election / "debates"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "index.astro").write_text(INDEX.format(election=election), encoding="utf-8")
    (folder / "[slug].astro").write_text(SLUG.format(election=election, label=label), encoding="utf-8")

    path = ROOT / "src" / "lib" / "general-election.ts"
    text = path.read_text(encoding="utf-8")
    match = re.search(r"const HISTORICAL_WITH_DEBATES: ReadonlySet<string> = new Set\(\[(.*?)\]\);", text)
    if match is None:
        sys.exit("No encuentro HISTORICAL_WITH_DEBATES en general-election.ts.")
    ids = sorted({*re.findall(r"'([^']+)'", match.group(1)), election})
    new = "const HISTORICAL_WITH_DEBATES: ReadonlySet<string> = new Set([" + ", ".join(f"'{item}'" for item in ids) + "]);"
    path.write_text(text.replace(match.group(0), new), encoding="utf-8")
    print(f"Páginas en {folder} y {election} en el menú.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
