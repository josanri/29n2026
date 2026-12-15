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
- Antes de publicar un PDF pesado en `public/<elección>/programas/`, puede optimizarse con `scripts/programas/optimize_pdf.py` (recomprime imágenes y reduce fuentes a los glifos usados sin alterar el texto).

Las repeticiones electorales no tienen manifiesto: su extractor se ejecuta directamente. Por ejemplo, EAJ-PNV (cada extractor sirve para dos convocatorias):

```sh
python scripts/programas/extract_pnv_2015.py public/repeticiones/2016/generales/programas/pnv-lehenik-euskadi-2016.pdf src/data/repeticiones/2016/generales/programas/eaj-pnv.json
python scripts/programas/extract_pnv_2019.py public/repeticiones/2019/generales/programas/pnv-programa-10n-2019.pdf src/data/repeticiones/2019/generales/programas/eaj-pnv.json
python scripts/programas/extract_mas_pais_2019.py public/repeticiones/2019/generales/programas/mas-pais-programa-10n-2019.pdf src/data/repeticiones/2019/generales/programas/mas-pais.json
```

## Fuentes y archivos por elección

- **PCE, generales del 28 de octubre de 1982**. El Archivo Histórico de CCOO de Andalucía facilitó el escaneo del folleto aprobado los días 15 y 16 de septiembre (signatura F39). La ficha `/1982/generales/partidos/pce/` ofrece el original de 50 páginas (18,1 MB) y una copia comprimida (8,8 MB). Ambos PDF están en `public/1982/generales/programas/`. `npm run data -- 1982/generales pce` ejecuta `scripts/programas/extract_pce_1982.py` y genera `src/data/1982/generales/programas/pce.json` a partir de la transcripción revisada en `scripts/data/1982/generales/pce-transcripcion.txt`. Las 50 propuestas conservan la numeración del folleto. [Ficha del archivo](https://biblioteca.andalucia.ccoo.es/cgi-bin/koha/opac-detail.pl?biblionumber=14909)
- **JxCat, 28 de abril de 2019**: `public/2019/generales/programas/jxcat-programa-28a-2019.pdf` (567 KB, sin optimizar) es la copia de Internet Archive del PDF oficial de juntspercatalunya.cat (15 de abril). `npm run data -- 2019/generales jxcat` genera `src/data/2019/generales/programas/jxcat.json`; la clasificación está en `scripts/programas/junts_2019_datos.py`.
- **PCE, generales del 1 de marzo de 1979**: folleto de 32 páginas aprobado por el Comité Central (13 y 14 de enero de 1979) y editado por la Comisión Electoral Central, escaneado por el Archivo Histórico del PCE (Biblioteca Auxiliar, catálogo n.º 0986) para este sitio. El escaneo sin cambios (pliegos abiertos en color) está en `public/1979/generales/programas/originales/pce-programa-1m-1979-ahpce-0986-original.pdf` (22,9 MB). `public/1979/generales/programas/pce-programa-1m-1979.pdf` (2,3 MB) tiene una página por página impresa, sin las dos caras interiores de las cubiertas, que están en blanco: la página impresa n es la página n + 1 del PDF. Se hace en tres pasos: `python scripts/programas/split_spreads.py <original> <paginas.pdf> <carpeta>` (corta los pliegos por el lomo, cubiertas en JPEG y texto en CCITT Group 4), `scripts/programas/ocr_pages.ps1 <carpeta>` y `python scripts/programas/ocr_text_layer.py <paginas.pdf> scripts/data/1979/generales/pce-ocr.json scripts/data/1979/generales/pce-transcripcion.txt <salida> --conservar --dpi 360 --titulo "…"`. La transcripción sale del OCR de Windows, revisada contra el escaneo. La contraportada es roja y está gastada: el OCR no lee bien sus líneas, así que las cajas de la página 34 de `pce-ocr.json` se midieron con el perfil de tinta del canal rojo del escaneo, y su texto es el de la transcripción. `npm run data -- 1979/generales pce` genera `src/data/1979/generales/programas/pce.json` (141 propuestas).
- **UCD, generales del 1 de marzo de 1979**: folleto «Programa electoral de UCD. Elecciones/79», escaneado por la Biblioteca del Congreso de los Diputados (signatura CD 3367-15), que lo envió en diciembre de 2026 y pide citarlo como «Biblioteca del Congreso de los Diputados». El escaneo sin cambios (61 páginas) está en `public/1979/generales/programas/originales/ucd-programa-1m-1979-congreso-cd-3367-15-original.pdf` (11,3 MB). `public/1979/generales/programas/ucd-programa-1m-1979.pdf` (1,9 MB) se hace con `split_spreads.py --dpi 209` (cubierta en JPEG, texto en CCITT Group 4), `ocr_pages.ps1` y `ocr_text_layer.py … scripts/data/1979/generales/ucd-ocr.json <transcripción sin «§ »> <salida> --conservar --dpi 209`. La transcripción (`scripts/data/1979/generales/ucd-transcripcion.txt`) marca con «§ » los rótulos del margen y conserva las erratas del impreso. `npm run data -- 1979/generales ucd` genera `src/data/1979/generales/programas/ucd.json` (243 propuestas).
- **Agrupación Ruiz-Mateos, europeas del 12 de junio de 1994**: folleto de 29 páginas escaneado por la Biblioteca del Senado (signatura C-80-1), que autorizó publicarlo citando «Cortesía de la Biblioteca del Senado». El escaneo sin cambios está en `public/1994/europeas/programas/originales/ruiz-mateos-programa-12j-1994-c-80-1-original.pdf` (2,4 MB). `public/1994/europeas/programas/ruiz-mateos-programa-12j-1994.pdf` (1,5 MB) tiene los mismos píxeles en CCITT Group 4 y una capa de texto invisible: `python scripts/programas/ocr_text_layer.py <original> scripts/data/1994/europeas/ruiz-mateos-ocr.json scripts/data/1994/europeas/ruiz-mateos-transcripcion.txt <salida> --titulo "…"`. El OCR de Windows (`scripts/programas/ocr_pages.ps1`) solo da la posición de las líneas: el texto es la transcripción revisada a mano, porque el OCR lee las ligaduras «st» y «ti» como «sf» y «ü» y pierde líneas enteras. `npm run data -- 1994/europeas ruiz-mateos` genera `src/data/1994/europeas/programas/ruiz-mateos.json` (37 propuestas). La elección no tiene sitio propio (la carpeta no tiene `eleccion.ts`): está en `EUROPEAN_PROGRAM_ELECTIONS` (`src/lib/program-election.ts`), como las autonómicas con programas, y sus páginas son `/1994/europeas/partidos/<partido>/`. La página de resultados `/1994/europeas/resultados/` y la historia del partido (`/partidos/ruiz-mateos/`) enlazan el programa.
- **PSOE, municipales del 24 de mayo de 2015**. Programa marco nacional conservado por RTVE (563 KB). La ficha está en `/2015/municipales/partidos/psoe/`. Se regenera con `npm run data -- 2015/municipales psoe`.
- **Unió, Parlament de Catalunya del 27 de septiembre de 2015**. Programa en catalán conservado en Memòria Digital de Catalunya (993 KB). La ficha está en `/2015/autonomicas/cataluna/partidos/unio-cat/`. Se regenera con `npm run data -- 2015/autonomicas/cataluna unio-cat`.
- **CiU, generales del 12 de marzo de 2000**: programa de 289 páginas en catalán del archivo de programas electorales de la Biblioteca de la Generalitat Valenciana (16 de febrero de 2000; portada del programa «Barcelona, 8 de febrer de 2000»). `public/2000/generales/programas/ciu-programa-12m-2000.pdf` es la copia sin cambios (1,1 MB). `npm run data -- 2000/generales ciu` ejecuta `scripts/programas/extract_ciu_2000.py` y genera `src/data/2000/generales/programas/ciu.json` (192 apartados en 12 bloques y 62 secciones). Las secciones de primer nivel salen del índice de cada capítulo; las tablas del PDF se leen como líneas sueltas, y los dos últimos folios (publicidad de la Biblioteca) no cuentan. El programa está en catalán y no tiene traducción al castellano. La ficha está en `/2000/generales/partidos/ciu/`.
- **EAJ-PNV, generales del 12 de marzo de 2000**: programa de 175 páginas del archivo de programas electorales de la Biblioteca de la Generalitat Valenciana. Es una impresión de la web del partido hecha en abril de 2002, sin la fecha del programa. `public/2000/generales/programas/pnv-programa-12m-2000.pdf` es la copia sin cambios (1,1 MB). `npm run data -- 2000/generales pnv` ejecuta `scripts/programas/extract_pnv_2000.py` y genera `src/data/2000/generales/programas/pnv.json` (125 apartados en 5 bloques y 22 secciones). Los apartados de historia y diagnóstico (1.1.1 a 1.1.4, 1.2.2, 2.1.1 y 2.1.2 del PDF) no cuentan como medidas, y la página 174 (apartado «Internet», impresa aparte) es la sección 4.8. La ficha está en `/2000/generales/partidos/pnv/`.
- **EAJ-PNV, generales del 14 de marzo de 2004**: programa de 42 páginas del archivo de programas electorales de la Biblioteca de la Generalitat Valenciana (17 de febrero de 2004). `public/2004/generales/programas/pnv-programa-14m-2004.pdf` baja de 270 336 a 194 700 bytes con `scripts/programas/optimize_pdf.py`. `npm run data -- 2004/generales pnv` ejecuta `scripts/programas/extract_pnv_2004.py` y genera `src/data/2004/generales/programas/pnv.json` (20 medidas). El capítulo IV, que enumera los seis ejes, es la introducción del bloque 4; los capítulos V a X son sus secciones. La ficha está en `/2004/generales/partidos/pnv/`.
- **CiU y EAJ-PNV, generales del 20 de noviembre de 2011**. La edición catalana de CiU procede de El País. La copia del EAJ-PNV conserva el escaneo oficial y añade una capa de texto invisible obtenida con el OCR de Windows a 260 ppp y `scripts/programas/ocr_text_layer.py --conservar --dpi 260`. Las fichas son `/2011/generales/partidos/ciu/` y `/2011/generales/partidos/pnv/`. Se regeneran con `npm run data -- 2011/generales ciu` y `npm run data -- 2011/generales pnv`.
- **EUiA, autonómicas de Cataluña del 17 de octubre de 1999**: escaneo de 71 páginas, sin capa de texto, del Arxiu Josep Serradell (`https://arxiujosepserradell.cat/wp-content/uploads/2026/10/1999-Programa-electoral-autonomiques-EUiA.pdf`). El escaneo sin cambios está en `public/1999/autonomicas/cataluna/programas/originales/euia-programa-1999-original.pdf` (5,6 MB). `public/1999/autonomicas/cataluna/programas/euia-programa-1999.pdf` (4,8 MB) tiene una capa de texto invisible: `python scripts/programas/ocr_text_layer.py <original> scripts/data/1999/autonomicas/cataluna/euia-ocr.json scripts/data/1999/autonomicas/cataluna/euia-transcripcion.txt <salida> --titulo "…"`. Las cajas de `euia-ocr.json` salen del OCR de Windows (`scripts/programas/ocr_pages.ps1`, español) a 250 ppp, reescaladas al tamaño del escaneo (1637 × 2322). El texto sale de Tesseract 5.4 con el modelo catalán (`cat.traineddata`, `tessdata_best`) sobre las mismas páginas, con una corrección automática de errores frecuentes y una revisión parcial a mano de cifras y palabras rotas: no está revisado línea a línea y puede tener erratas. La elección se creó con `python scripts/programas/nueva_eleccion.py 1999/autonomicas/cataluna`. `npm run data -- 1999/autonomicas/cataluna euia` genera `src/data/1999/autonomicas/cataluna/programas/euia.json` (462 propuestas).
- **PCC, europeas del 15 de junio de 1989**: folleto «La proposta comunista» del Partit dels Comunistes de Catalunya (en coalición con el PCPE), del Arxiu Josep Serradell (`https://arxiujosepserradell.cat/wp-content/uploads/2020/11/1989-Programa-electoral-del-PCC-Eleccions-europees.pdf`). El escaneo original son 14 hojas con dos páginas cada una, cada una con una imagen RGB y una máscara gris; está sin cambios en `public/1989/europeas/programas/originales/pcc-programa-europeas-1989-original.pdf` (2,8 MB). `public/1989/europeas/programas/pcc-programa-europeas-1989.pdf` (0,6 MB) tiene una página por página impresa (la cubierta y 25 páginas) y una capa de texto invisible. Se hace en cuatro pasos: una copia con una sola imagen RGB por hoja, `python scripts/programas/split_spreads.py <copia> <paginas.pdf> <carpeta> --dpi 150`, `scripts/programas/ocr_pages.ps1 <carpeta>` (cajas, OCR de Windows) y `python scripts/programas/ocr_text_layer.py <paginas.pdf> scripts/data/1989/europeas/pcc-ocr.json scripts/data/1989/europeas/pcc-transcripcion.txt <salida> --conservar --dpi 150 --titulo "…"`. El texto de la transcripción es de Tesseract 5.4 con el modelo catalán sobre las páginas ampliadas al doble (`cat.traineddata`, `tessdata_best`), con corrección de los fallos claros del OCR; se conservan las erratas del impreso. La elección se creó a mano (`src/data/1989/europeas/eleccion.json` y `analysis.json`), porque `nueva_eleccion.py` solo crea autonómicas. `npm run data -- 1989/europeas pcc` genera `src/data/1989/europeas/programas/pcc.json` (95 propuestas).
- **Programas**: los PDF originales (o copias optimizadas) viven en `public/<elección>/programas/` y los JSON estructurados que consume Astro en `src/data/<elección>/programas/<id>.json`. Los programas publicados únicamente en web o carteles se extraen o transcriben desde sus fuentes oficiales.
- **Taxonomía común**: `src/data/taxonomia.json` define las categorías, colectivos y palancas compartidos entre todas las elecciones.
- **Análisis editorial**: `src/data/<elección>/analysis.json` recoge «Las claves» de cada programa (`keyFindingsByParty`); `src/lib/analysis-files.test.ts` comprueba su forma.
- **Temas que dividen**: `src/data/temas.ts` define las preguntas y posturas comunes; `src/data/<elección>/posturas.ts` enlaza la postura de cada partido con las medidas concretas que la respaldan (verificadas al compilar).
- **Encuestas**: `src/data/<elección>/encuestas.ts` almacena fechas, porcentajes y enlaces a las publicaciones originales de cada encuestadora.

## Candidaturas y mapas

- **Candidaturas y mapa provincial**: `npm run data -- 2026/generales candidaturas` (o `scripts/candidaturas/extract_candidaturas.py`, requiere PyMuPDF y acceso a red para el GeoJSON provincial) extrae las listas proclamadas del BOE y sus correcciones en `public/<elección>/datos-electorales/candidaturas.json`, genera `src/data/<elección>/provincias.json` y produce `public/<elección>/datos-electorales/mapa-provincias.svg`. La geometría provincial procede del Sistema de Información Urbana (Ministerio de Transportes y Movilidad Sostenible).
- **Mapas municipales**: `npm run mapas:municipios` (`scripts/mapas/municipal_maps.py`) genera `public/<elección>/mapas/municipios/<provincia>.json` a partir de límites del IGN (`es-atlas`). Los terrenos mancomunados (`53xxx`) se asignan a la provincia con mayor límite compartido.
- **Mapas de secciones censales**: `npm run mapas:secciones` (`scripts/mapas/section_maps.py`) genera los mapas de secciones censales por municipio a partir del INE.
- **Población y concejales**: `npm run municipios:ine` (`scripts/mapas/municipios_ine.py`) actualiza el padrón y el reparto de concejales de `src/data/2027/municipales/municipios.json` (INE, tabla 29005).
  Antes de reemplazar el padrón activo, el script conserva una copia histórica con el año de su fuente como `municipios-AAAA.json`.

## Traducciones al castellano

Los programas publicados en catalán, valenciano o gallego mantienen siempre su texto original como vista principal. Las traducciones al castellano se almacenan como una capa independiente en `src/data/<elección>/traducciones/<partido>.json` (leída por `src/lib/translations.ts`) y se muestran mediante el interruptor «Original / Castellano» indicando que no se trata de una traducción oficial.

Flujo con `scripts/programas/traducir.py`:

1. Dividir las medidas en lotes:
   ```sh
   python scripts/programas/traducir.py preparar <id> <carpeta> 78
   ```
2. Traducir cada lote (`out-NN.json`) y revisarlo contra el texto original (`rev-NN.json`).
3. Unir y validar el resultado:
   ```sh
   python scripts/programas/traducir.py unir <id> <carpeta> <idioma>
   ```
   El script detiene el proceso si faltan medidas o si cambian cifras, párrafos o viñetas respecto al original. El archivo final incluye también `bloques`, `secciones` y `citas`.

Para una elección que no es la de 2026, define `ELECTION=<año>/<tipo>[/<región>]` (y `FECHA=AAAA-MM-DD`). Sin un segundo modelo que revise, `ESTADO=automatica` une los `out-*.json` directamente y el archivo queda con `estado: automatica` («Sin revisar»). Si la carpeta de trabajo tiene un `titulos.json` (`bloques`, `lemas`, `secciones`, `citas`), `unir` lo incorpora al resultado. La comprobación de cifras ignora el punto de los millares (`1.540` y `1540` son el mismo número).

Traducciones automáticas sin revisar de diciembre de 2026: PCPE Catalunya 2015 y ERC–Acord d'Agramunt 2011 (municipales), Compromís Benifaió 2019 y Vilamarxant 2015 (municipales), ERC Vilanova 2015 (municipales), CiU europeas 2014, PCC europeas 1989, ERC europeas 2024, PP Cataluña 2017 y 2021, CUP Bellpuig 2015, PSC 2026, Aliança Catalana, CUP y PSC Cataluña 2024, y BNG, PP, PSOE y Sumar Galicia 2024. Las versiones PCTC y PCTG del «Programa de lucha» usan el texto castellano del PCTE (mismas 95 fichas, mismas cifras) y la de ELAK, en euskera, se tradujo a mano porque su texto difiere del castellano en varias fichas.

## Imágenes Open Graph y favicons

- **Portada y secciones**: `npm run og:secciones` (`scripts/og/og_sections.ts`) genera las imágenes de vista previa en `public/<elección>/og/`.
- **Tarjetas dinámicas**: las vistas previas de cada partido y cada medida se generan bajo demanda en el Worker (`/og/tarjetas/…`, con variante cuadrada para WhatsApp). Para generarlas localmente como prueba: `npm run og:preview` (escribe en `.cache/og-tarjetas/`).
- **Favicons**: `python scripts/og/favicons.py` genera `favicon.ico`, `favicon-192.png` y `apple-touch-icon.png` en `public/`.

## Cómo añadir un programa

1. Copia el PDF oficial en `public/<elección>/programas/` (optimízalo con `scripts/programas/optimize_pdf.py` si pesa varios megabytes).
2. Escribe un extractor en `scripts/programas/` adaptado a la maquetación del documento y regístralo en `scripts/data/<elección>.json`.
3. Asigna categorías, colectivos y palancas usando los identificadores de `src/data/taxonomia.json`.
4. Genera el JSON en `src/data/<elección>/programas/<id>.json`. Astro detecta el archivo automáticamente y crea sus páginas.
5. Añade el resumen editorial en `src/data/<elección>/analysis.json` (`python scripts/programas/claves.py <elección> <id> <claves.json>`) y, si aplica, sus posturas en `posturas.ts`.
6. Verifica con `npm run check`, `npm test` y `npm run build`.
