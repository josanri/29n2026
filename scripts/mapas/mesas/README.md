# Mesa map

A map of the results of every Infoelectoral election by census section (sección censal) and polling station
(mesa), for all of Spain, on our own OpenStreetMap base map. MapLibre GL draws it. All the vector tiles are static
files, so the map has no request limit and no cost on Cloudflare.

In generales, the map is part of «Por territorio» on results pages such as the general election of July 2023
(`/2023/generales/resultados/`, `src/components/generales/MesaMap.astro`), with the OpenStreetMap tile server as the
base map. It has no controls of its own: it follows the state of the page (Congress or Senate, «Colorear por», party,
province, town, search), and a click on a town or a section chooses that town in the page. The SVG maps of the page
are its fallback (no WebGL, OSM tiles or files that do not load), and they also show «Escaños ganados o perdidos» and
«Porcentaje ganado o perdido» in Spain, which are data by province. The OSM tiles are asked only inside two boxes
(peninsula with Baleares, Ceuta and Melilla; Canarias), the view cannot leave Spain (`maxBounds`, `minZoom` 4), and
after a failure the map asks for no more tiles. The first view costs about 5 OSM tiles. The archive map opens
from «Resultados por mesa electoral» and uses the INE shapes if the OSM basemap fails.

## Run

```sh
npm run mapas:mesas          # results, geometry and the page (build.py)
npm run mapas:mesas:fondo    # the own base map (fondo.py); only when you change it
npm run mapas:mesas:servir   # http://127.0.0.1:8767/
npm run mapas:mesas:publicar # copy the elections of the site into public/mapas/mesas/
```

The publication command copies every election with mesa data in the build index. Results pages for europeas,
municipales, cabildos and national referendums use the published index to show the mesa map and its historical editions.
For generales, set `mesaMap` in the election's `resultsConfig` (`src/data/<year>/generales/resultados.ts`).

Run `python scripts/mapas/mesas/regionales.py` to normalize the Basque, Catalan, Valencian and Andalusian electoral archives.
The importer reads the downloaded files and `sources.json` in each of `.cache/autonomicas/mesas/{euskadi,catalunya,valencia,andalucia}/`.
The definitive 2026 Andalusian provincial workbooks require the Python package `xlrd`.
It writes to `public/mapas/mesas-regionales/` and reuses the already published INE geometry. The source manifest records
the original download URL for every file. Municipal results for 1979 and 1983 use `scripts/resultados/import_municipales_1979_1983.py`
for the nationwide totals and municipal records. Their mesa map uses the original Euskadi and Catalonia exports.

Requirements:

- The mesa files of Infoelectoral in `.cache/interior/mesas/` (63 zips, 326 MB). Infoelectoral refuses plain HTTP
  clients (403). Download them with the Playwright MCP tool and `descargar_mesas.js`. This file is in `.gitignore`
  on purpose: do not commit it.
- Python: `pip install pyshp shapely pyproj`.
- tippecanoe 2.x in WSL Ubuntu, unpacked without sudo in `~/tools/tippe` (or set `TIPPECANOE_DIR`).
- go-pmtiles: `go install github.com/protomaps/go-pmtiles@latest` (or set `GO_PMTILES`).
- node and npm (`catalogo.ts`, and the style package `@protomaps/basemaps`, which `fondo.py` downloads into `.cache`).

Times: `build.py` takes about 2.5 min when all the results must be built again. Without changes, it takes seconds.
`fondo.py` takes about 2 min (the first run also downloads 1.25 GB).

## Files

| File | What it does |
| --- | --- |
| `build.py` | Pipeline: catalog, results, choice of the INE year for each election, geometry, packs, index, page. |
| `catalogo.ts` | Writes the party ids, colors and aliases of the site (`resultsParties` of each general election). |
| `resultados.py` | Reads one `*_MESA.zip` and writes `elecciones/<id>.json.gz` (columns, gzip). |
| `geometria.py` | One INE seccionado year to `geo-<year>.pmtiles` (layers `secciones` z10–11, `municipios` z3–9). |
| `paquetes.py` | Cuts a PMTiles archive into static packs (see "Packs" below). |
| `fondo.py` | The own base map: Protomaps extract, packs, style, glyphs, sprites. |
| `fondo-region.geojson` | The area of the base map: Spain, Baleares, Canarias, Ceuta and Melilla. |
| `index.html` | The test page (MapLibre, the `epk://` protocol for packs). |
| `serve.mjs` | A local static server. |
| `publicar.mjs` | Copies some elections, their geometry and `municipios.json` into `public/mapas/mesas/`. |
| `descargar_mesas.js` | The Playwright download (gitignored). |

## Output

`.cache/mapa-mesas/site/`, 2,225 files and 755 MiB:

| Path | Files | Size |
| --- | --- | --- |
| `elecciones/<id>.json.gz` + `index.json` | 59 | 47 MiB |
| `geometria/geo-<year>/` (2004, 2008, 2021), packs | 114 | 41 MiB |
| `fondo/` Spain to z13 + world to z6, fonts, sprites, style | 2,050 | 668 MiB |
| `municipios.json` (names), `municipios-zonas.json` (box of each town, for the search), `index.html` | 3 | small |

All files are smaller than 1 MiB, except some election files of about 1 to 2 MB. Cloudflare allows 25 MiB a file.
`dist/` had about 12,750 files. With the map, the total is about 15,000, below the limit of 20,000.

Work files (not served): `.cache/mapa-mesas/geometria/*.pmtiles`, `.cache/mapa-mesas/basemap/` (Spain z14 extract,
1.2 GB; world z6 extract, 45 MB), `.cache/mapa-mesas/trabajo/`, `.cache/ine/` (833 MB).

## Decisions

### Packs, not PMTiles

Cloudflare static assets ignore the HTTP `Range` header. The answer is always `200` with the full file, also from
the cache. I tested this on electosfera.es on 2026-12-10 with a PDF of 11 MB (`curl -H "Range: bytes=100-199"`).
A PMTiles archive needs `206` answers, so it does not work as a static asset. A Worker can read ranges, but each
Worker request counts against the free plan (100,000 a day, then HTTP 429). Requests for static assets are free and
unlimited.

Thus `paquetes.py` cuts each archive into packs:

- `<dir>/paquetes.json`: `minzoom`, `maxzoom`, `bounds`, and for each zoom the list of packs `[k, ax, ay]`.
- `<dir>/t/<z>-<k>-<ax>-<ay>.bin`: the tiles of zoom `z` inside the ancestor tile `(ax, ay)` of zoom `z - k`.
  A pack holds at most 1 MiB (a single larger tile is alone) and at most 2^7 x 2^7 tiles. Equal tiles (sea, land)
  are stored once in a pack.
- Format, little endian: `EPK1`, `u32 n`, `n x (u32 x, u32 y, u32 offset, u32 length)`, then the gzip MVT data.

In the page, `epk://<dir>/{z}/{x}/{y}` reads the manifest once, downloads a pack once, keeps the last 80 packs in
memory, and decompresses the tile with `DecompressionStream`. The geometry and the base map both use packs. The page
does not load the PMTiles library.

### Geometry shared by elections

One geometry for each INE seccionado year. The results are separate files, and MapLibre colors the shapes with
`feature-state`. `build.py` chooses the years with a greedy set cover: each election gets a year within
`--tolerancia` points (default 1.5) of its best coverage of the census. Now 3 years (2004, 2008, 2021) serve all
58 elections.

### Results format

`electosfera-mesas/2`: columns, one value for each mesa, sorted by section (`s`, `ms`, `l`, `c`, `v`, `b`, `n`,
`o`, `pv`). This compresses about 2.5 times better than one object for each section. The page adds the mesas up
by section and by town.

Town names: the `.cpg` of the INE seccionado of 2016 and later does not say UTF-8, but the text is UTF-8.
`geometria.repair_utf8` fixes it («MÃ¡laga» becomes «Málaga»), and `build.py` also repairs the cached name files.

Details of the Infoelectoral files that the parser handles:

- The 4-character section field has three forms in different years (`001 `, ` 001`, `0001`). A last letter is a
  split section and goes into the mesa label.
- Senate: a list gets the votes of its best candidate. The voters of a mesa come from the Congress file of the same
  day, because the Senate field "votes to lists" counts each mark (up to three for each voter). Some years (2011)
  have only substitute candidates (`S`) in file `04`.
- Municipales: towns under 250 inhabitants have only town totals (files `11` and `12`). They go into the section
  `<town>01001` as one row with the label `T`.
- Referendums: the first question only.

### Party colors

The site's real party colors (`resultsParties`, then `scripts/party_colors.py`). The order of the match in
`Catalog.resolve`:

1. The catalog of the same general election, then the catalog of all general elections: the acronym, then the
   acronym without dots, then its parts between `-` or `/` (prefixes, then suffixes).
2. `NAME_RULES`: regular expressions over "acronym | full name" (for example `PSE-EE (PSO`, `TRIASXBCN-CM`,
   `MM-VQ`, `NA+`). The first rule that matches wins, so a coalition rule comes before the rules of its parties.
3. Else an id from the acronym (`x-…`) and the "local list" color `#9c7a5b`, not grey. The legend shows one entry:
   "Candidaturas locales" in municipales and cabildos, "Otras candidaturas" in other elections.

Rules to know:

- `FOUNDED` (founding month): a short acronym that older lists also use does not match its party before the
  founding. "CC" in 1982 (Conservadors de Catalunya, Convergencia Canaria, "CC-UCD") is not Coalición Canaria.
  "AA" (Andecha Astur) is not Adelante Andalucía. "UP" town lists are not Unidas Podemos. The first general
  election in the site data is not a usable date: the site's 2015 and 2016 data has no Vox entry.
- "CC-UCD" (Centristes de Catalunya) is UCD: its colors are green and orange, as UCD in the site (`color2`).
- "<list> - COMPROMÍS MUNICIPAL" is the 2023 municipal brand of Junts in Catalonia. "<list>: COMPROMÍS MUNICIPAL"
  is a local ally of Compromís in Valencia.
- Más Madrid has no color in the site. It uses the color of Más País (`#00b7a8`), its national brand.
- Outside municipales, two lists with the same acronym and different names are two parties (`x-cc`, `x-cc~2`).

### Base map

- Source: the Protomaps daily build (here 2026-12-10), extracted with `fondo-region.geojson` up to zoom 14. The
  packs go up to zoom 13 (`--zoom`). MapLibre enlarges the zoom-13 tiles for larger zooms.
- A world extract (zoom 0–6, 45 MB) draws only land, land cover and sea, under the Spain layers. Without it, land
  outside the extract (southern France at zoom 8) showed the background color.
- Style: `@protomaps/basemaps` 5.7.2, flavor "light", names in Spanish.
- Glyphs: `fondo.py` reads every string in the tiles and downloads each 256-character range that they use.
  **A glyph range that MapLibre cannot load stops its whole tile.** The Arabic and Tifinagh names of Morocco hid
  the south of Spain at zoom 5. A range that Protomaps does not have becomes an empty file, not a 404.
- Attribution: "Protomaps © OpenStreetMap" (data ODbL, style BSD-3-Clause). The OSM tile server and CARTO stay as
  alternatives in the base select.

### Own tiles or the OSM tile server? (open decision, 2026-12-11)

The question: do we need the own tiles of Spain (`fondo/`), or is `tile.openstreetmap.org` enough? Other sites,
for example the RTVE results map, show "© OpenStreetMap contributors".

"OpenStreetMap" means two different things:

- **The data** (roads, places, coasts): free for all uses, also commercial, with the attribution (ODbL). RTVE
  uses this. Its map has a custom grey style, so it probably does not use the OSM tile server, but tiles from a
  provider or its own tiles. Not checked on their page.
- **The tile server** `tile.openstreetmap.org` (the standard OSM map, run by volunteers of the OSM Foundation):
  free, with a usage policy.

The usage policy (<https://operations.osmfoundation.org/policies/tiles/>, read on 2026-12-11) against this map:

| Requirement | This map |
| --- | --- |
| Only the tiles of the visible area, no prefetch, no offline use | Yes (MapLibre in the browser) |
| A valid `Referer` | Yes: electosfera.es sends `Referrer-Policy: strict-origin-when-cross-origin` (`public/_headers`) |
| A real User-Agent, not a library default (python-requests, curl…) | Yes: the visitor's browser sends the requests |
| Respect the cache headers | Yes (the browser) |
| Clear attribution on the map | Yes |
| Commercial use | Not forbidden |

The policy gives no numeric limit. Thus the use of the OSM tile server is allowed. The risks are about reliability,
not rules:

- "Availability is best-effort: there is no SLA or guarantee."
- "We may block access, without notice, if your usage degrades the service."
- "Commercial services, or those that seek donations, should be especially aware that access may be withdrawn at
  any point."

These risks are smaller for this map than for the live results: the Ministry publishes the mesa files some time
after an election, so this map has no election-night traffic.

Comparison:

| | OSM tile server | Own tiles (`fondo.py`) |
| --- | --- | --- |
| Deploy | 0 files | about 2,050 files, 668 MiB |
| Work | none | `fondo.py`, a 1.25 GB extract in `.cache`, updates of the build |
| Reliability | best effort, can block without notice | own, no limit, no cost |
| Dark theme | no | yes (Protomaps flavor "dark") |
| Privacy | the IP of each visitor goes to the OSM servers | all requests stay on electosfera.es |
| Look | the standard OSM map, many colors under the party colors | can be calm and grey |

Decision (2026-12-12): the results pages use the OSM tile server, and `fondo/` is not deployed. The test page
`index.html` still uses the own tiles when `fondo/` exists. The earlier recommendation:

- Now: use the OSM tile server and do not deploy `fondo/`. Keep `fondo.py` and `paquetes.py` in the repo.
- The geometry packs (`geometria/`, 114 files, 41 MiB) are necessary in all cases: without them the shapes do not
  load on Cloudflare (no `Range`).
- Change to the own tiles if the map must follow the dark theme, if the colors of the OSM map make the party colors
  hard to read, or if the OSM server becomes slow or blocks the site: run `npm run mapas:mesas:fondo` and deploy
  `fondo/`. The page uses it automatically when the folder exists.
- Another possibility: a free vector-tile service (for example OpenFreeMap), with a calm style and a dark style and
  no download. It is also an external service with no guarantee. Its terms are not checked.

## Changes outside this folder

- `package.json`: the scripts `mapas:mesas`, `mapas:mesas:fondo`, `mapas:mesas:servir`.
- `.gitignore`: `scripts/mapas/mesas/descargar_mesas.js`.
- `src/data/{1977…2023}/generales/resultados.ts` and `src/data/repeticiones/{2016,2019}/generales/resultados.ts`:
  `import previous from './resultados-previos.json' with { type: 'json' };`. Node needs the import attribute when
  `catalogo.ts` imports these files.
- `src/data/2023/generales/resultados.ts`: three Sumar aliases from the mesa file (`SUMAR - ECP`,
  `SUMAR - COMPROMÍS`, `MÉS PER MALLORCA-MÉS PER MENORCA-SUMAR`).
- `src/data/2026/generales/resultados.ts` shows as modified in git, but it has no content change.
- Deleted: the 4,508 untracked files of an earlier test in `public/2023/generales/` (one file for each
  municipality). Do not write one file for each municipality again.

Checks: `npm test` passed (27 files, 240 tests) after the changes to `src/data`. Data checks against the site:
Madrid section 2807901001 in July 2023 (PP 276, PSOE 135, SUMAR 116, VOX 71), Madrid municipales 2023
(PP 729,304), Senate 2023 Madrid (PP 740,508), referendum 2005 Madrid (yes 728,988).

## To do

### To publish

1. Done for 2023 (`MesaMap.astro`): site design, MapLibre from npm (`maplibre-gl` 6, the worker file through
   Vite `?url`), light and dark theme (the OSM tiles are less saturated, and inverted in the dark theme).
   Fallbacks: if the OSM tiles fail, the map hides that layer and shows a note; without WebGL or without the files,
   the SVG maps of «Por territorio» stay. Gestures: with a mouse, the wheel scrolls the page until a click in the
   map, then it zooms the map until the pointer leaves it (Ctrl or ⌘ and the wheel zoom at all times); on touch,
   two fingers move the map. The popups open 14 px from the pointer, so the wheel stays on the map.
   While the map loads, its empty frame («Cargando el mapa…») is in the place of the SVG maps (an inline script
   before the first paint), so the reader does not see one map and then another; after 20 s without the map, the SVG
   maps come back. «Compartir el mapa» draws the shapes of this map with no OSM tile and no OSM request: only the
   chosen province (its towns) or town (its sections), drawn off screen and cut to the shapes, with a legend of that
   place.
   Checked on 2026-12-12: `astro build` (12,959 files in `dist`, peak RAM 3.9 GB at BelowNormal priority) and
   `astro preview` (the worker, the CSS and the packs load from `dist`). Not checked yet: the deploy.
2. Decide if `public/mapas/mesas/` is committed (68 MiB, 144 files: 27 general elections) or made in a build
   step. 1977 and 1979 have no mesa files.
3. After the first deploy, check on Cloudflare that the `.bin` and `.json.gz` files are served unchanged.
   A missing file gives the HTML 404 page of the site (status 404): the map reads only the status.
4. `public/_headers` gives `/mapas/mesas/*` one day of cache. For a longer cache, put a version in the paths (for
   example `geometria/geo-2021-<hash>/`): now a new publish uses the same names, and for one day a browser can
   mix old and new packs.
5. Add automated tests: `mesa_key`, `Catalog.resolve` (`NAME_RULES`, `FOUNDED`), and a round trip
   PMTiles to packs in `paquetes.py`.

### Data

6. Municipal confluences of 2015 have the local color: Ahora Madrid (1,210 sections), Zaragoza en Común,
   Marea Atlántica, Por Cádiz Sí Se Puede, Leganemos. Decide if they get a color (they have no party in the site).
7. Confirm the Más Madrid color (now the Más País color).
8. Junts (`#00a99d`) and EH Bildu (`#00c1a2`) are almost the same color. They do not touch on the map, but a
   legend with both can confuse.
9. A party gets the full name of its first list (`n`), for example "PSOE de Andalucía". The page does not show
   `n` now. If it does later, use the catalog name for parties of the catalog.
10. No mesa data in Infoelectoral: Congress 1977 and 1979, Senate 1977, 1979 and 1982 (the zips have no mesa
    files). Not found (404): referendums 1976 and 1978, municipales and cabildos 1979 and 1983. Autonómicas are not
    in Infoelectoral.
11. The oldest elections use the INE geometry of 2004: only about 86–89 % of the census of 1982 and 1986 has a
    shape. Sections of that time that do not exist in 2001–2025 cannot get a shape.
12. A new election: download its zip with `descargar_mesas.js`, then `npm run mapas:mesas`. A new INE seccionado
    year: add it to `INE_YEARS` in `build.py`.

### Base map

- Decided: the OSM tile server (see "Own tiles or the OSM tile server?").

13. Zoom 13 is the limit now. `--zoom 14` gives buildings and more street detail: about 1.2 GB and about 2,700 packs (estimate).
14. 402 of the font files are CJK and Korean ranges from the world labels of zooms 0–3 (4.9 MB in total). A
    `minZoom` of 4 on the map would make them unnecessary.
15. Decide how often to update the Protomaps build (`fondo.py --fecha YYYYMMDD`).
16. Outside the Spain extract the map has no roads or labels (only land and sea).

### Disk

17. `.cache` holds about 2.5 GB for this map (basemap 1.25 GB, INE 833 MB, mesas 326 MB, output 755 MiB).
