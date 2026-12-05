# Datos y extracción

Cada programa electoral se descompone en bloques, secciones y medidas con categoría, colectivos, palancas, plazos, cifras y enlace a su documento original.

## Regenerar datos de programas

Los extractores de cada elección se declaran en manifiestos bajo `scripts/data/<elección>.json` y se ejecutan con un único comando:

```sh
# Listar los objetivos disponibles para una elección
npm run data -- 2026/generales --list

# Regenerar un programa concreto
npm run data -- 2026/generales pp

# Ver los comandos sin ejecutarlos
npm run data -- --dry-run 2026/generales pp
```

Si se omite `<elección>`, se usa la variable `ELECTION` (por defecto `2026/generales`).

- Los extractores de PDF requieren Python 3 con **PyMuPDF** (`pymupdf`).
- Muchos extractores aceptan `--depurar <archivo>` para generar un volcado legible de las medidas extraídas.
- Los archivos intermedios y copias locales de páginas web se guardan en `.cache/<elección>/` (excluido de git).
- Antes de publicar un PDF pesado en `public/<elección>/programas/`, puede optimizarse con `scripts/optimize_pdf.py` (recomprime imágenes y reduce fuentes a los glifos usados sin alterar el texto).

Las repeticiones electorales no tienen manifiesto: su extractor se ejecuta directamente. Por ejemplo, EAJ-PNV (cada extractor sirve para dos convocatorias):

```sh
python scripts/extract_pnv_2015.py public/repeticiones/2016/generales/programas/pnv-lehenik-euskadi-2016.pdf src/data/repeticiones/2016/generales/programas/eaj-pnv.json
python scripts/extract_pnv_2019.py public/repeticiones/2019/generales/programas/pnv-programa-10n-2019.pdf src/data/repeticiones/2019/generales/programas/eaj-pnv.json
python scripts/extract_mas_pais_2019.py public/repeticiones/2019/generales/programas/mas-pais-programa-10n-2019.pdf src/data/repeticiones/2019/generales/programas/mas-pais.json
```

## Fuentes y archivos por elección

- **JxCat, 28 de abril de 2019**: `public/2019/generales/programas/jxcat-programa-28a-2019.pdf` (567 KB, sin optimizar) es la copia de Internet Archive del PDF oficial de juntspercatalunya.cat (15 de abril). `npm run data -- 2019/generales jxcat` genera `src/data/2019/generales/programas/jxcat.json`; la clasificación está en `scripts/junts_2019_datos.py`.
- **Programas**: los PDF originales (o copias optimizadas) viven en `public/<elección>/programas/` y los JSON estructurados que consume Astro en `src/data/<elección>/programas/<id>.json`. Los programas publicados únicamente en web o carteles se extraen o transcriben desde sus fuentes oficiales.
- **Taxonomía común**: `src/data/taxonomia.json` define las categorías, colectivos y palancas compartidos entre todas las elecciones.
- **Análisis editorial**: `src/data/<elección>/analysis.ts` recoge «Las claves» de cada programa.
- **Temas que dividen**: `src/data/temas.ts` define las preguntas y posturas comunes; `src/data/<elección>/posturas.ts` enlaza la postura de cada partido con las medidas concretas que la respaldan (verificadas al compilar).
- **Encuestas**: `src/data/<elección>/encuestas.ts` almacena fechas, porcentajes y enlaces a las publicaciones originales de cada encuestadora.

## Candidaturas y mapas

- **Candidaturas y mapa provincial**: `npm run data -- 2026/generales candidaturas` (o `scripts/extract_candidaturas.py`, requiere PyMuPDF y acceso a red para el GeoJSON provincial) extrae las listas proclamadas del BOE y sus correcciones en `public/<elección>/datos-electorales/candidaturas.json`, genera `src/data/<elección>/provincias.json` y produce `public/<elección>/datos-electorales/mapa-provincias.svg`. La geometría provincial procede del Sistema de Información Urbana (Ministerio de Transportes y Movilidad Sostenible).
- **Mapas municipales**: `npm run mapas:municipios` (`scripts/municipal_maps.py`) genera `public/<elección>/mapas/municipios/<provincia>.json` a partir de límites del IGN (`es-atlas`). Los terrenos mancomunados (`53xxx`) se asignan a la provincia con mayor límite compartido.
- **Mapas de secciones censales**: `npm run mapas:secciones` (`scripts/section_maps.py`) genera los mapas de secciones censales por municipio a partir del INE.
- **Población y concejales**: `npm run municipios:ine` (`scripts/municipios_ine.py`) actualiza el padrón y el reparto de concejales de `src/data/2027/municipales/municipios.json` (INE, tabla 29005).
  Antes de reemplazar el padrón activo, el script conserva una copia histórica con el año de su fuente como `municipios-AAAA.json`.

## Traducciones al castellano

Los programas publicados en catalán, valenciano o gallego mantienen siempre su texto original como vista principal. Las traducciones al castellano se almacenan como una capa independiente en `src/data/<elección>/traducciones/<partido>.json` (leída por `src/lib/translations.ts`) y se muestran mediante el interruptor «Original / Castellano» indicando que no se trata de una traducción oficial.

Flujo con `scripts/traducir.py`:

1. Dividir las medidas en lotes:
   ```sh
   python scripts/traducir.py preparar <id> <carpeta> 78
   ```
2. Traducir cada lote (`out-NN.json`) y revisarlo contra el texto original (`rev-NN.json`).
3. Unir y validar el resultado:
   ```sh
   python scripts/traducir.py unir <id> <carpeta> <idioma>
   ```
   El script detiene el proceso si faltan medidas o si cambian cifras, párrafos o viñetas respecto al original. El archivo final incluye también `bloques`, `secciones` y `citas`.

## Imágenes Open Graph y favicons

- **Portada y secciones**: `npm run og:secciones` (`scripts/og_sections.ts`) genera las imágenes de vista previa en `public/<elección>/og/`.
- **Tarjetas dinámicas**: las vistas previas de cada partido y cada medida se generan bajo demanda en el Worker (`/og/tarjetas/…`, con variante cuadrada para WhatsApp). Para generarlas localmente como prueba: `npm run og:preview` (escribe en `.cache/og-tarjetas/`).
- **Favicons**: `python scripts/favicons.py` genera `favicon.ico`, `favicon-192.png` y `apple-touch-icon.png` en `public/`.

## Cómo añadir un programa

1. Copia el PDF oficial en `public/<elección>/programas/` (optimízalo con `scripts/optimize_pdf.py` si pesa varios megabytes).
2. Escribe un extractor en `scripts/` adaptado a la maquetación del documento y regístralo en `scripts/data/<elección>.json`.
3. Asigna categorías, colectivos y palancas usando los identificadores de `src/data/taxonomia.json`.
4. Genera el JSON en `src/data/<elección>/programas/<id>.json`. Astro detecta el archivo automáticamente y crea sus páginas.
5. Añade el resumen editorial en `src/data/<elección>/analysis.ts` y, si aplica, sus posturas en `posturas.ts`.
6. Verifica con `npm run check`, `npm test` y `npm run build`.
