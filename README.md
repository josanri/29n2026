# Electosfera

Aplicación Astro para leer y analizar los programas electorales de las elecciones generales del 29 de noviembre de 2026.
Cada programa se descompone en medidas, con categoría, colectivos, palancas, plazos, cifras y enlace a su fuente oficial. La portada agrupa los partidos de ámbito autonómico por comunidad.

## Uso

```sh
npm install
npm run dev       # http://localhost:4321
npm run build     # genera dist/
```

### Publicación (sitemap y robots.txt)

La compilación genera `sitemap-index.xml`, `sitemap-0.xml` y `robots.txt`. También pone la URL canónica y las etiquetas Open Graph en cada página. Todas usan la URL pública del sitio, que se pasa con `SITE_URL`:

```sh
SITE_URL=https://electosfera.es npm run build
```

Sin `SITE_URL`, las URL apuntan a `http://localhost:4321`.

### Publicación en Cloudflare (todas las elecciones en una compilación)

Una sola compilación publica todas las elecciones, cada una en su ruta: `electosfera.es/<año>/<tipo>/` (`/2026/generales/`, `/2027/municipales/`, `/2027/autonomicas/madrid/`). La ruta está en la carpeta de cada página (`src/pages/2026/generales/…`), no en una variable. La portada `/` lista todas las elecciones. Una ruta publicada no cambia.

Variables de compilación del Worker (Settings → Build → Variables):

| Variable | Valor |
|---|---|
| `SITE_URL` | `https://electosfera.es` |

**No pongas `BASE_PATH` ni `NESTED_OUTPUT`.** Eran de la compilación de una sola elección. Con `BASE_PATH=/2026/generales` la ruta saldría dos veces (`/2026/generales/2026/generales/`).

La compilación escribe en `dist/`, que Cloudflare sirve desde la raíz del dominio:

- `_headers` y `_redirects` (`public/`): `/2026` y `/2026/` llevan a `/2026/generales/`;
- `robots.txt` y `sitemap-index.xml`, en la raíz;
- el Worker (`worker/index.ts`) dibuja las tarjetas de los partidos, sirve las páginas de cada medida y de cada municipio, y lleva las direcciones antiguas de un partido (`/2026/generales/pp/`) a las nuevas (`/2026/generales/partidos/pp/`).

GitHub Pages ya no publica el sitio: solo una página que redirige a electosfera.es (ver «Dominio propio», paso 9).

### Dominio propio: electosfera.es y electosfera.com

Los dos dominios están registrados en IONOS. El dominio principal es **electosfera.es**: la web trata de elecciones en España y `.es` indica a los buscadores que es para España. `electosfera.com` y
`www.electosfera.es` redirigen a él con un 301 que conserva la ruta (`electosfera.com/2026/generales/pp/` →
`electosfera.es/2026/generales/pp/`). Así hay una sola URL canónica para los buscadores. La web no necesita cambios
de código: la URL canónica, el sitemap, `robots.txt` y Open Graph salen de `SITE_URL`.

El registro se queda en IONOS; la DNS pasa a Cloudflare, porque el Worker solo acepta un dominio propio si su zona
está en Cloudflare.

1. **Cloudflare**: *Add a domain* → `electosfera.es` (plan Free). Cloudflare importa los registros DNS que encuentra
   y da dos servidores de nombres. Repite con `electosfera.com`.
2. **Correo, antes de seguir**: si usas el correo de IONOS con estos dominios, comprueba que Cloudflare ha copiado los
   registros `MX`, `TXT` (SPF, DKIM, DMARC) y `CNAME` de autodiscover. Si falta uno, el correo deja de llegar.
3. **IONOS**: Dominios y SSL → `electosfera.es` → Servidores de nombres → «Usar servidores de nombres
   personalizados» → los dos de Cloudflare. Repite con `electosfera.com`. El cambio tarda de minutos a 24 horas;
   Cloudflare avisa cuando la zona está activa.
4. **Worker**: Settings → Domains & Routes → *Add* → *Custom domain* → `electosfera.es`.
5. **Variables de compilación** del Worker, y una compilación nueva:

   | Variable | Valor |
   |---|---|
   | `SITE_URL` | `https://electosfera.es` |

6. **www → dominio principal**: en la zona `electosfera.es`, DNS → registro `AAAA` `www` → `100::`, con proxy
   (nube naranja). Después, Rules → Redirect Rules → *Create rule*: si `Hostname` es `www.electosfera.es`, redirección
   dinámica a `concat("https://electosfera.es", http.request.uri.path)`, código 301, «Preserve query string».
7. **electosfera.com → electosfera.es**: en la zona `electosfera.com`, registros `AAAA` `@` y `www` → `100::`, con
   proxy. Después, una Redirect Rule para todas las peticiones: redirección dinámica a
   `concat("https://electosfera.es", http.request.uri.path)`, 301, «Preserve query string».
8. **HTTPS**: en las dos zonas, SSL/TLS → Edge Certificates → «Always Use HTTPS». Cuando todo funcione unas
   semanas, activa HSTS.
9. **GitHub Pages**: `.github/workflows/deploy.yml` ya no publica una copia del sitio, que competiría con el oficial en
   los buscadores. Publica solo `github-pages/redirect.html` como `index.html` y `404.html`: cada enlace antiguo
   (`josanri.github.io/29n2026/pp/`) lleva a la misma página de `electosfera.es/2026/generales/pp/`. La página dice
   `noindex` y su enlace canónico apunta al dominio oficial. El flujo se ejecuta solo cuando cambia esa página o el
   propio flujo.
10. **Buscadores**: en Google Search Console, añade la propiedad de dominio `electosfera.es` (verificación con un
    registro `TXT` en Cloudflare) y envía `https://electosfera.es/sitemap-index.xml` (antes estaba en `/2026/generales/`). Haz lo mismo en
    Bing Webmaster Tools.

Comprobación: `curl -sI https://electosfera.com/2026/generales/pp/` responde `301` con
`location: https://electosfera.es/2026/generales/pp/`, y `curl -sI https://electosfera.es/` responde `302` hacia
`/2026/generales/`.

### Una carpeta por elección

Los datos y los archivos públicos de cada elección están en su carpeta, `<año>/<tipo>`:

```
election.config.mjs           elección que se compila (ELECTION, por defecto «2026/generales»)
src/data/2026/generales/      datos de la elección: programas/, calendario, Congreso, mapa, presencia…
  eleccion.ts                 nombre corto (29N), nombre, fecha: la interfaz toma los textos de aquí
src/data/taxonomia.json       taxonomía común a todas las elecciones
public/2026/generales/        archivos públicos de la elección: programas/, datos-electorales/
  og/                         portada.png, la vista previa de los enlaces a la portada, y la de cada sección; las dibuja `npm run og:secciones` (`scripts/og_sections.ts`). `python scripts/og_images.py` también escribe portada.png: usa solo uno de los dos. Las de cada partido y cada medida las dibuja el Worker al pedirlas (`worker/`, en `/og/tarjetas/…`; cuadradas para WhatsApp); `npm run og:preview` las escribe todas en `.cache/og-tarjetas/`
public/comun/                 archivos públicos comunes: _headers, sw.js y los favicons en mapa de bits (favicon.ico, favicon-192.png, apple-touch-icon.png), que dibuja `python scripts/favicons.py`
scripts/                      solo código: extracción y análisis de los PDF
.cache/2026/generales/        resultados intermedios de la extracción (pp_raw.json…); no está en git
```

- El código importa los datos de la elección con `@eleccion/` (por ejemplo `@eleccion/calendario`). El plugin `election-modules` de `astro.config.mjs` busca el módulo en `src/data/<ELECTION>/` y, si no está, en `src/data/_por-defecto/` (sin encuestas, sin Senado, el calendario de la LOREG…). Así, cada elección solo tiene los datos que cambian. `tsconfig.json` repite las dos carpetas con la elección por defecto, para los tipos del editor.
- Los tipos de los datos (`CalendarEvent`, `Poll`, `ResultsParty`…) están una sola vez, en `src/lib/election-data.ts`.
- `src/pages/` tiene solo las páginas de todas las elecciones (calendario, accesibilidad, aviso legal, `elecciones/`). Las demás están en `src/secciones/<sección>/`, con las mismas reglas de rutas, y cada elección elige las suyas en `eleccion.ts` (`sections`; integración `integrations/sections.mjs`): `generales` (la web completa del 29N), `inicio` (la portada de una elección sin programas todavía) y `municipios`.
- La carpeta pública de Astro es `public/<ELECTION>/`. Una integración de `astro.config.mjs` añade `public/comun/`: la sirve en desarrollo y la copia en la compilación. Un archivo de la elección con el mismo nombre tiene prioridad.
- Los archivos de `public/` se publican en la misma ruta: `public/2026/generales/programas/pp.pdf` se publica en `/2026/generales/programas/pp.pdf`.
- Otra elección: crea `src/data/<elección>/eleccion.ts` y sus páginas en `src/pages/<elección>/`. La compilación las encuentra sola (`src/lib/elections.ts`); `ELECTION=<elección>` solo lo leen algunos scripts, como `npm run og:secciones`. `<elección>` es `<año>/<tipo>` (`2027/municipales`, para toda España) o `<año>/<tipo>/<lugar>` (`2027/autonomicas/madrid`).
- Varias elecciones en la misma web: una sola compilación publica todas. Cada elección tiene sus páginas en `src/pages/<elección>/`; la portada `/` (`src/pages/index.astro`) las lista. Antes se compilaba cada elección por separado con `NESTED_OUTPUT` y `BASE_PATH`: ya no se usan.
- Municipales: una sola elección para todos los municipios. `python scripts/municipios_ine.py` escribe `src/data/2027/municipales/municipios.json` (INE, tabla 29005: población y concejales por la LOREG, art. 179.1). La página de cada municipio (`/2027/municipales/<municipio>/`) no es un archivo: el Worker la compone con una línea de `/datos/municipios.json` y la plantilla `/municipio/` (`worker/municipality.ts`). Así, 8.132 municipios son 3 archivos en `dist/`. Cuando el INE publique la población del 1 de enero de 2026 (diciembre de 2026), vuelve a ejecutar el script: es la que usa el decreto de 2027. El pleno de 2023 sale de `concejales-2023.json`. Si un pleno cambió después (no adscritos, expulsiones), añade a mano su composición actual, con fecha y fuente, en `plenos-actuales.json`: la página muestra los dos. El dibujo es un hemiciclo, salvo si `salones.json` tiene el plano del salón de plenos del municipio.
- Programa de unas municipales pasadas (ERC-AM, 2023): no tiene web propia de elección. El JSON va en `src/data/<año>/municipales/programas/`, la elección se declara en `src/lib/program-election.ts` y sus páginas están en `src/pages/<año>/municipales/partidos/`. El historial del partido (`/partidos/<id>/`) enlaza el programa en la parada de esa elección.

## Páginas

| Ruta | Contenido |
|---|---|
| `/` | Portada, mapa seleccionable de provincias y candidaturas al Congreso y Senado, y lista de programas. Del 28 de noviembre a fin de año, un aviso de la elección enlaza con `/resultados/` (`ElectionBanner.astro`: el texto cambia el día antes, el día de la votación, la noche y los días del escrutinio) |
| `/pp/`, `/bng/`, `/cc/`, `/erc/`, `/salf/`, `/pfac/`, `/autonomos/`, `/ie/`, `/adelante/`, `/mundo-mas-justo/`, `/eaj-pnv/`, `/tercera-edad/`, `/vox/`, `/pacma/`, `/fa/`, `/cha-fa/`, `/upn/`, `/eh-bildu/`, `/fe-jons/`, `/pcte/`, `/pctc/`, `/pctg/`, `/convergents/`, `/psoe/`, `/teruel-existe/`, `/compromis-front-valencia/`, `/geroa-bai/`, `/upc/`, `/d21/`, `/lib/`, `/ixlg/`, `/nex/`, `/eguzkilore/`, `/fia/`, `/alhora/`, `/agenda-valenciana/`, `/comuns/`, `/podemos/`, `/jxcat/`, `/drago-canarias/`, `/formentera-viva/`, `/arames/` | Análisis: estructura, categorías, colectivos, palancas y medidas |
| `/pp/medidas/`, `/bng/medidas/`, `/cc/medidas/`, `/erc/medidas/`, `/salf/medidas/`, `/pfac/medidas/`, `/autonomos/medidas/`, `/ie/medidas/`, `/adelante/medidas/`, `/mundo-mas-justo/medidas/`, `/eaj-pnv/medidas/`, `/tercera-edad/medidas/`, `/vox/medidas/`, `/pacma/medidas/`, `/fa/medidas/`, `/cha-fa/medidas/`, `/upn/medidas/`, `/eh-bildu/medidas/`, `/fe-jons/medidas/`, `/pcte/medidas/`, `/pctc/medidas/`, `/pctg/medidas/`, `/convergents/medidas/`, `/psoe/medidas/`, `/teruel-existe/medidas/`, `/compromis-front-valencia/medidas/`, `/geroa-bai/medidas/`, `/upc/medidas/`, `/d21/medidas/`, `/lib/medidas/`, `/ixlg/medidas/`, `/nex/medidas/`, `/eguzkilore/medidas/`, `/fia/medidas/`, `/alhora/medidas/`, `/agenda-valenciana/medidas/`, `/comuns/medidas/`, `/podemos/medidas/`, `/jxcat/medidas/`, `/drago-canarias/medidas/`, `/formentera-viva/medidas/`, `/arames/medidas/` | Explorador con filtros (admite `?cat=`, `?col=`, `?pal=`, `?bloque=`, `?q=` y `#m-123`) |
| `/pp/bloque/1/` … `/4/`, `/bng/bloque/1/` … `/11/`, `/cc/bloque/1/` … `/10/`, `/erc/bloque/1/` … `/3/`, `/salf/bloque/1/` … `/10/`, `/pfac/bloque/1/`, `/autonomos/bloque/1/`, `/ie/bloque/1/` … `/15/`, `/adelante/bloque/1/` … `/12/`, `/mundo-mas-justo/bloque/1/` … `/32/`, `/eaj-pnv/bloque/1/` … `/5/`, `/tercera-edad/bloque/1/` … `/13/`, `/vox/bloque/1/` … `/13/`, `/pacma/bloque/1/` … `/3/`, `/fa/bloque/1/` … `/18/`, `/cha-fa/bloque/1/` … `/10/`, `/upn/bloque/1/` … `/12/`, `/eh-bildu/bloque/1/` … `/3/`, `/fe-jons/bloque/1/` … `/6/`, `/pcte/bloque/1/` … `/11/`, `/pctc/bloque/1/` … `/11/`, `/pctg/bloque/1/` … `/11/`, `/convergents/bloque/1/` … `/10/`, `/psoe/bloque/1/` … `/8/`, `/teruel-existe/bloque/1/` … `/12/`, `/compromis-front-valencia/bloque/1/` … `/7/`, `/geroa-bai/bloque/1/` … `/5/`, `/upc/bloque/1/` … `/16/`, `/d21/bloque/1/` … `/2/`, `/lib/bloque/1/` … `/6/`, `/ixlg/bloque/1/` … `/4/`, `/nex/bloque/1/` … `/11/`, `/eguzkilore/bloque/1/`, `/fia/bloque/1/` … `/2/`, `/alhora/bloque/1/` … `/6/`, `/agenda-valenciana/bloque/1/` … `/6/`, `/comuns/bloque/1/` … `/6/`, `/podemos/bloque/1/` … `/6/`, `/jxcat/bloque/1/` … `/3/`, `/drago-canarias/bloque/1/` … `/4/`, `/formentera-viva/bloque/1/` … `/10/`, `/arames/bloque/1/` … `/5/` | Lectura completa por bloque |
| `/categorias/` | Taxonomía común, comparable entre partidos |
| `/calendario/` | Fechas clave del 29N, con enlace a Google Calendar y archivos `.ics` (`/calendario.ics` y `/calendario/<id>.ics`) |
| `/simulador/` | Simulador de Congreso (350 escaños, hemiciclo) y de pactos de investidura (art. 99 de la Constitución); el estado va en la URL (`?e=`, `?c=`, `?v=`) |
| `/resultados/` | Resultados del Congreso y del Senado: escrutado, participación, hemiciclo, tabla por partido, mapa del más votado, «Escaños en el aire» (las provincias donde el último escaño está más cerca de cambiar) y reparto de cada provincia (`?provincia=28`), con el gráfico de cocientes D'Hondt, el último escaño, los votos que le faltan a la lista más cercana y la tabla de cocientes (`dhondtBreakdown` en `src/lib/results.ts`). Un interruptor Congreso/Senado cambia el mapa y la tabla del territorio (`?camara=senado`). «Abre el pactómetro con estos escaños» lleva a `/simulador/` con los escaños del momento que se ve. Una candidatura fuera de `resultsParties` toma el color de su ficha en `programas/` y, si no tiene ficha, el color oficial de la API. Con una provincia abierta, el mapa y la tabla de sus municipios (`?municipio=29067`). Hasta que se publiquen los datos, «Próximamente» con la cuenta atrás y el enlace a la web oficial (29neleccionesgenerales.es): no cubrimos el recuento al minuto (ver «Resultados de la noche electoral») |
| `/encuestas/` | Seguimiento de la estimación de voto (CIS, 40dB., Sigma Dos, SocioMétrica y GAD3), con gráfica de evolución y enlace a cada publicación |
| `/tests/` | Lista de los tests: «Sin siglas» (`/tests/sin-siglas/`) y «Temas que dividen» (`/tests/temas/`) |
| `/tests/temas/` | Test y comparador de los temas más polarizantes: la postura del lector frente a la de cada programa, con la medida que la prueba |
| `/agentes/partidos.json`, `/agentes/<partido>.json` | Datos para las herramientas WebMCP (ver «Herramientas para agentes») |

### Resultados de la noche electoral

La página `/resultados/` lee archivos JSON con el formato normalizado `electosfera-resultados/1` (descrito en `src/lib/results.ts`):

- `espana.json`: una entrada por circunscripción, con escrutado, censo escrutado, votantes, nulos, blancos y los votos (y, si la fuente los da, los escaños) de cada candidatura. El total de España es la suma de las provincias. Si una candidatura no trae escaños, la página los calcula con D'Hondt y el umbral del 3 % (LOREG, art. 163).
- `municipios-<provincia>.json`: los municipios de una provincia, con su código INE de cinco cifras. La página lo lee solo cuando el lector abre esa provincia.
- `senado.json` (formato `electosfera-senado/1`, opcional): una entrada por cada una de las 60 circunscripciones del Senado (`senateConstituencies` en `resultados.ts`: 47 provincias con 4 senadores, Ceuta y Melilla con 2 y 11 islas o agrupaciones de islas; desde el 29N, Eivissa y Formentera eligen un senador cada una), con los votos de cada candidato. Si la fuente no marca los electos, la página da los escaños a los candidatos más votados (LOREG, art. 166). La página muestra los 209 senadores elegidos por partido, con la diferencia con 2023, y los candidatos de la provincia abierta (o de cada isla).
- `participacion.json` (formato `electosfera-participacion/1`, en `src/lib/turnout.ts`, opcional): los avances de participación de las 14:00 y las 18:00 de España, de cada comunidad y de cada provincia, con la misma hora de 2023 (sin CERA en los dos casos). Los municipios de cada provincia van en `participacion-<provincia>.json` (formato `electosfera-participacion-municipios/1`). La sección **«Participación»** de `/resultados/` los lee desde el primer momento, también con «Próximamente»: una provincia (o `?participacion=<código>`) abre el mapa de sus municipios. Cuando aparecen los resultados, la sección baja debajo de ellos como «Detalles de la jornada».
- `evolucion.json` (formato `electosfera-evolucion/1`, opcional) e `historico/<marca>/`: serie cronológica de instantáneas tomadas durante el recuento, con totales nacionales de Congreso y Senado y referencia a los archivos completos (`espana.json` y `senado.json`) de cada momento. Cuando tiene 2 o más instantáneas, `/resultados/` muestra el panel interactivo **«Cómo fue el recuento»** (reproducción paso a paso, deslizador temporal, gráfica SVG de escaños y actualización del mapa y las tablas para cada instante).

El mapa de municipios sale de `public/<elección>/mapas/municipios/<provincia>.json`, que dibuja `python scripts/municipal_maps.py` (límites del IGN, paquete es-atlas 0.6.0). Los terrenos compartidos entre municipios (códigos 53xxx) van en la provincia con la que comparten más límite, sin votantes.

Los datos son archivos estáticos: los scripts escriben en `public/<elección>/resultados/datos/` y una compilación los publica en `/<elección>/resultados/datos/`. Mientras no existen, la página recibe un 404 y sigue con «Próximamente».

Estados, en `src/data/<elección>/resultados.ts`:

| `status` | La página muestra |
|---|---|
| `proximamente` | Antes de `opensAt`, «Próximamente» con la cuenta atrás y el enlace a la web oficial. Desde `opensAt` (20:00 del día de la votación), lee los datos cada `refreshSeconds` segundos y los muestra en cuanto existen |
| `provisional` | Los datos, desde el primer momento, cada `refreshSeconds` segundos |
| `definitivo` | Los datos del escrutinio general, una sola vez |

Ensayo (antes del domingo): `npm run resultados:importar -- --ensayo 100` y `npm run dev`. Abre `http://localhost:4321/2026/generales/resultados/?ensayo&provincia=29`. El ensayo genera también una evolución de 8 pasos (`evolucion.json` e `historico/ensayo-01`…`08`) para probar el reproductor. Sin `?ensayo`, la página no muestra nunca los datos de un ensayo. **Borra después `public/<elección>/resultados/datos/`** antes de empezar la captura real: un ensayo no se publica.

#### Guía para el 29N: captura desde la API oficial y evolución del recuento

El script `scripts/results_official.ts` (adaptador en `src/lib/results_official.ts`) consulta directamente la API oficial de difusión (`https://resultados.29neleccionesgenerales.es/backend-difu/`):

- **Configuración y ritmo de polling**: consulta `GET /backend-difu/web/getConfig` cada `polling.interval_MS` (por defecto 30 s). Mientras `isOpen` es `false`, espera sin escribir datos.
- **Catálogos en caché**: descarga `getNomenclator` y `getPartidosColorAgrup` una vez y solo los recarga si cambian `versionNomenclator` o `versionPartidosColor`.
- **Participación**: en cada actualización descarga los avances del día con dos consultas (`/getScopeData/{España}/1/2/0/1/30`, con las provincias, y `.../0/1/20`, con las comunidades) y escribe `participacion.json`; después, una consulta por provincia (`/getScopeData/{provincia}/1/2/0/1/90`) para `participacion-<provincia>.json` (no con `--sin-municipios`). Si un archivo del disco tiene más avances publicados que los datos nuevos, el script lo conserva: la participación del día no se pierde de noche. Un error aquí no para la captura del recuento.
- **Congreso, municipios y Senado**: en cada actualización descarga las 52 provincias del Congreso (`/getScopeData/{scopeId}/1/2/1/1/90`, que incluye sus municipios en la misma respuesta) y las 60 circunscripciones del Senado (`/getScopeData/{scopeId}/2/3/1/0`; Eivissa `073` y Formentera `074` son dos circunscripciones, con un senador cada una).
- **Partidos**: cada código de partido pasa a una candidatura de `resultsParties` por sus siglas (`aliases`). Si las siglas no están, el script usa la agrupación oficial (`agrupacion` en `getPartidosColorAgrup`; por ejemplo, la 13 reúne todas las listas del Frente Amplio) y después el nombre. Un partido que no está en `resultsParties` toma las siglas de su agrupación, para que sus listas (`F.I.A.` y `FIA`) sumen en una sola fila.
- **Histórico resistente a reinicios**: cada vez que cambian los datos, guarda una copia en `historico/<marca>/` (`espana.json` y `senado.json`) y añade una instantánea deduplicada a `evolucion.json`. Si el script se detiene o se reinicia a mitad de la noche, carga el `evolucion.json` existente y continúa añadiendo pasos sin perder nada.

Ensayo con una copia local de la API (`scripts/results_rehearsal_api.ts`):

1. Graba una vez las respuestas reales (112 consultas, unos 95 MB, en `.cache/29n-api-grabacion/`, fuera de git):
   ```sh
   npm run resultados:simulacro:grabar
   ```
2. En una terminal, arranca la copia local. Cada consulta a `getConfig` avanza un paso del recuento, de 0 % a 100 %; los votos de cada lista son sus votos de 2023, que da la propia API (`partidosEnfrentamiento`). No es una previsión.
   ```sh
   npm run resultados:simulacro:api -- --pasos 12
   ```
3. En otra terminal, captura con `--ensayo`, que marca los archivos como ensayo (`kind: 'simulacion'`):
   ```sh
   npm run resultados:oficial -- --base http://localhost:8787 --ensayo --cada 5
   ```
4. Con `npm run dev`, abre `/resultados/?ensayo`. Sin `?ensayo`, la página no muestra nunca los datos de un ensayo, y no hace falta cambiar `status`.
5. **Borra `public/2026/generales/resultados/datos/`** al terminar. Si quedan datos de un ensayo, la captura real lo avisa y empieza una evolución nueva.

##### Cómo llegan los datos a la web

- El script escribe en tu ordenador, en `public/2026/generales/resultados/datos/`. Nada de esa carpeta llega a electosfera.es por sí solo.
- Cloudflare compila la web desde git. Los datos se publican solo con **commit + push a `main`**; el push arranca una compilación (unos 2-3 minutos).
- La página publicada vuelve a leer los archivos cada 60 segundos (`refreshSeconds`). Por eso, cada push con datos nuevos aparece a los lectores sin recargar.
- Con `status: 'proximamente'` (el valor actual), la página empieza a leer los datos a las 20:00 (`opensAt`). **No hace falta cambiar `status` para la noche.**
- Los datos de un ensayo (`kind: 'simulacion'`) nunca se muestran sin `?ensayo`. Aun así, no los subas: la carpeta debe estar vacía antes de la captura real.

##### Pasos para el domingo 29N

Antes de las 20:00:

1. Actualiza el repositorio (`git pull`) y comprueba que `npm run build` termina sin errores.
2. Borra la carpeta de datos del ensayo, si existe. No está en git: solo existe en tu ordenador. Hazlo **antes** de capturar la participación del día; si ya la tienes, borra solo los archivos del ensayo y conserva `participacion*.json`.
   ```sh
   rm -rf public/2026/generales/resultados/datos
   ```
3. Comprueba la conexión con la API sin escribir nada:
   ```sh
   npm run resultados:oficial -- --forzar --una-vez --dry-run
   ```

Durante el día (participación, desde que el Ministerio publica el avance de las 14:00 y después del de las 18:00):

- Captura solo la participación, sin el recuento:
  ```sh
  npm run resultados:oficial -- --solo-participacion --una-vez
  ```
- Sube solo los archivos de participación. Si en la carpeta quedan archivos de un ensayo, no los añadas:
  ```sh
  git add public/2026/generales/resultados/datos/participacion*.json
  git commit -m "data: participación del 29N, avance de las 14:00"
  git push
  ```
- Sin `--una-vez`, el script repite la consulta cada `polling.interval_MS` y reescribe el archivo solo cuando cambia.

Desde las 20:00 (o antes: el script espera mientras `isOpen` es `false`):

4. En una terminal, arranca la captura y déjala abierta toda la noche:
   ```sh
   npm run resultados:oficial -- --raw .cache/29n-raw
   ```
   Opciones útiles:
   - `--cada <segundos>`: fuerza el intervalo entre consultas en lugar de `polling.interval_MS`.
   - `--raw <carpeta>`: guarda también las respuestas crudas de la API (por ejemplo en `.cache/29n-raw`, que está fuera de git).
   - `--historico-municipios`: guarda además `municipios-<provincia>.json` dentro de cada carpeta de `historico/<marca>/` (ocupa bastante más espacio).
   - `--solo-participacion` / `--sin-participacion`: captura solo los avances de participación / no los captura.
   - `--sin-senado` / `--sin-municipios`: omite Senado o municipios si quieres reducir peticiones.
   - `--forzar`: descarga aunque `isOpen` sea `false` (útil para comprobar conectividad).
   - `--una-vez` / `--dry-run`: ejecuta un solo ciclo / no escribe en `public/`.
   - `--definitivo`: fuerza la lectura de la fuente `def` en lugar de `pro`.
5. En otra terminal, con `npm run dev`, abre `/resultados/` y comprueba los datos. Si una candidatura sale como `x-…`, añade sus siglas a `aliases` en `src/data/2026/generales/resultados.ts` (la próxima vuelta del script ya la agrupa).

Para publicar (repítelo cada 10-15 minutos mientras dura el recuento; la captura sigue en marcha):

6. Actualiza la imagen de los enlaces: `og/resultados.png` pasa a mostrar el hemiciclo y el escrutado de ese momento.
   ```sh
   npm run og:secciones
   ```
7. Sube los datos y la imagen. El push arranca la compilación de Cloudflare.
   ```sh
   git add public/2026/generales/resultados/datos public/2026/generales/og/resultados.png
   git commit -m "data: resultados del 29N, <hora>"
   git push
   ```
8. Unos 3 minutos después, abre `https://electosfera.es/2026/generales/resultados/` y comprueba el escrutado.

Al terminar el recuento:

9. Para la captura (Ctrl+C) y haz un último ciclo de publicación (pasos 6-8). `evolucion.json` e `historico/` guardan toda la noche para el panel **«Cómo fue el recuento»**.
10. Tras el escrutinio general (días después), captura con `--definitivo --una-vez`, cambia `status` a `'definitivo'` en `src/data/2026/generales/resultados.ts` y publica.

Si el script se para o el ordenador se reinicia, vuelve a lanzar el paso 4: sigue la evolución donde la dejó. Las redes guardan la imagen de los enlaces un tiempo: un enlace ya compartido puede tardar en cambiar.

#### Importador genérico (fuente alternativa)

Si prefieres importar un JSON de otra fuente o un archivo local:

1. Ejecuta:
   ```sh
   npm run resultados:importar -- --fuente <url> --municipios <url con {provincia}> --senado <url>
   ```
   Si la fuente de los municipios es un solo archivo, quita `{provincia}`. Con `--cada 60`, repite cada 60 segundos y escribe solo los archivos que cambian. Con `--definitivo`, marca los datos como escrutinio general.
2. Si el script dice que no encuentra un campo, añade su nombre a `FIELD_ALIASES` en `src/lib/results.ts` y ejecuta `npm test`. Si una circunscripción del Senado no aparece, añade el nombre que usa la fuente a `aliases` de esa isla en `senateConstituencies`.

La página ya no muestra la simulación, pero `simulateNight` y `simulateMunicipalities` (`src/lib/results.ts`, con sus tests) y el ensayo del script (`--ensayo`) siguen disponibles para volver a ponerla. La simulación no es una previsión: parte de la media de encuestas, reparte el voto por provincias en proporción a sus escaños, da a cada partido autonómico su voto solo en su territorio y añade un error al azar por provincia. Los municipios tienen un tamaño al azar (la capital, mayor) y sus votos suman los de su provincia.

### Herramientas para agentes (WebMCP)

En un navegador con [WebMCP](https://webmachinelearning.github.io/webmcp/) (Chrome lo trae en pruebas), la web ofrece herramientas de solo lectura al agente de IA del navegador. Un navegador sin WebMCP no descarga nada: la comprobación está en `BaseLayout.astro`.

| Herramienta | Dónde | Qué hace |
|---|---|---|
| `listar_partidos` | Todas las páginas | Partidos, ámbito, comunidades y si tienen programa |
| `buscar_medidas` | Todas las páginas | Búsqueda con erratas (el mismo índice que `/buscar/`), con filtros por partido y categoría |
| `leer_medidas` | Todas las páginas | Texto completo de medidas, con página del PDF y enlaces |
| `ficha_partido` | Todas las páginas | Resumen de un programa: categorías, «Las claves», cifras, plazos, derogaciones y bloques |
| `listar_categorias` | Todas las páginas | La taxonomía común |
| `posturas_por_tema` | Todas las páginas | Los temas que dividen y la postura de cada partido, con sus medidas |
| `filtrar_medidas` | `/<partido>/medidas/` | Aplica los filtros del formulario en pantalla y devuelve lo que queda a la vista |
| `mostrar_busqueda` | `/buscar/` | API declarativa: el agente rellena el formulario y recibe los resultados |

Un error del agente (un partido o un valor que no existe) vuelve como `{ "error": "…" }`, con el mensaje que dice cómo corregirlo. Los tests «Sin siglas» y «Temas que dividen» no tienen herramientas a propósito: los responde el lector. Código: `src/lib/webmcp/` y `src/lib/agent-data.ts`.

## Datos

```
public/2026/generales/programas/pp-reconstruccion-nacional.pdf PDF original del PP
scripts/extract_pp.py                PDF → estructura (bloques, secciones, medidas) a partir de las fuentes
scripts/enrich_pp.py                 análisis: categoría, colectivos, palancas, plazos, cifras
src/data/2026/generales/programas/pp.json           resultado que consume la web
public/2026/generales/programas/bng-xerais-2026.pdf PDF oficial del BNG (91 páginas, publicado el 3 de noviembre de 2026)
scripts/extract_bng.py               PDF del BNG → estructura (bloques, secciones y medidas)
scripts/enrich_bng.py                análisis y adaptación del BNG al formato común
src/data/2026/generales/programas/bng.json          resultado que consume la web
public/2026/generales/programas/cc-defiende-canarias-2026.pdf PDF de la coalición Primero Canarias–Coalición Canaria (23 páginas, 9 de noviembre de 2026)
scripts/extract_cc.py                extracción y análisis de las 100 medidas del programa
src/data/2026/generales/programas/cc.json           resultado que consume la web
public/2026/generales/programas/erc-programa-electoral-2026.pdf PDF oficial del programa de ERC (48 páginas, 17 de noviembre de 2026; fuente oficial: https://esquerrarepublicana.cat/documents/e2026-programa.pdf)
scripts/extract_erc.py               extracción de ERC; clasifica las propuestas en la taxonomía común
src/data/2026/generales/programas/erc.json          resultado que consume la web
public/2026/generales/programas/salf-contrato-electoral-29n.pdf PDF oficial simplificado de SALF (40 páginas)
scripts/extract_salf.py              extracción y análisis de las 119 propuestas en diez compromisos
src/data/2026/generales/programas/salf.json        resultado que consume la web; los identificadores son consecutivos porque el PDF reinicia la numeración en cada compromiso
public/2026/generales/programas/iustitia-europa-contrato-2026.pdf PDF oficial de Iustitia Europa (28 páginas)
src/data/2026/generales/programas/ie.json          15 compromisos resumidos editorialmente y enlazados a su texto completo
programa.adelanteandalucia.org       programa oficial de Adelante Andalucía (29 medidas principales y desarrollo completo)
public/2026/generales/programas/programa-adelante-andalucia-29n.pdf PDF oficial completo de Adelante Andalucía (134 páginas)
public/2026/generales/programas/las-29-del-29n-adelante-andalucia.pdf PDF resumen de las 29 medidas principales (34 páginas)
scripts/extract_adelante.py          extracción de las 719 propuestas numeradas desde las 12 áreas oficiales
src/data/2026/generales/programas/adelante.json     resultado que consume la web
public/2026/generales/programas/mundo-mas-justo-29n-2026.pdf PDF oficial de M+J (95 páginas)
scripts/extract_mundo_mas_justo.py   extracción y análisis de 191 propuestas en 32 ejes
src/data/2026/generales/programas/mundo-mas-justo.json resultado que consume la web
public/2026/generales/programas/feministas-al-congreso-2026.pdf PDF oficial de Feministas al Congreso (2 páginas)
scripts/extract_pfac.py               extracción de las 14 propuestas numeradas
src/data/2026/generales/programas/pfac.json          resultado que consume la web; color tomado del degradado de la web oficial
src/data/2026/generales/programas/autonomos.json     10 desafíos y soluciones para las elecciones generales 2026, transcritos de la infografía oficial de [partidoautonomos.es](https://www.partidoautonomos.es/)
public/2026/generales/programas/en-accion-3e-2026.pdf PDF oficial de En Acción 3e (6 páginas)
scripts/extract_tercera_edad.py      extracción de 63 medidas en 13 áreas
src/data/2026/generales/programas/tercera-edad.json resultado que consume la web; el documento no se identifica expresamente como programa del 29N
public/2026/generales/programas/vox-es-sentido-comun-2026.pdf PDF oficial de VOX «Es sentido común» (55 páginas, 12 de noviembre de 2026), optimizado: 2,0 MB frente a los 14,5 MB del original
scripts/optimize_pdf.py              reduce un PDF antes de publicarlo: recomprime las fotos (también las que van dentro de objetos de formulario) y deja solo los glifos usados de cada fuente; el texto no cambia
scripts/extract_vox.py               extracción y análisis de las 115 medidas en 13 áreas
src/data/2026/generales/programas/vox.json          resultado que consume la web; diez medidas solo tienen título en el PDF
public/2026/generales/programas/drago-la-esperanza-2026.pdf PDF oficial de Drago Canarias «La esperanza vence al miedo» (32 páginas, 15 de noviembre de 2026), sin optimizar: pesa 1,2 MB
scripts/extract_drago_canarias.py   extracción de las 70 propuestas en cuatro ejes
src/data/2026/generales/programas/drago-canarias.json   resultado que consume la web
public/2026/generales/programas/pacma-programa-generales-2026.pdf PDF oficial de PACMA (82 páginas, 12 de noviembre de 2026), sin optimizar: pesa 1,1 MB
public/2026/generales/programas/fa-programa-electoral-2026.pdf  PDF del programa del Frente Amplio (151 páginas, 16 de noviembre de 2026), sin optimizar: pesa 1,1 MB; la web oficial aún no lo publica
scripts/extract_fa.py                extracción de 908 propuestas (cada viñeta) en 18 bloques y 75 secciones; comprueba las secciones contra el índice del PDF
src/data/2026/generales/programas/fa.json           resultado que consume la web; los epígrafes de cada sección son subapartados y el capítulo 5 abre con una sección «5.0» sin número en el PDF
public/2026/generales/programas/cha-fa-agenda-aragonesa-2026.pdf  PDF de la Agenda Aragonesa de CHA-Frente Amplio Aragón (40 páginas, facilitado en exclusiva a la redacción el 19 de noviembre de 2026): 7,2 MB → 0,5 MB con `scripts/optimize_pdf.py`
scripts/extract_cha_fa.py            extracción de 146 propuestas (cada párrafo que propone algo) en 10 bloques y 31 secciones; los bloques 2, 9 y 10 y el inicio del 5 no tienen epígrafes y forman una sección única
src/data/2026/generales/programas/cha-fa.json       resultado que consume la web; el PDF no tiene fecha y se toma la de su recepción; los títulos cortos sin rótulo en negrita son editoriales (tabla `TITULOS` del script)
scripts/extract_upn.py                                      los 36 compromisos de UPN (web upn-pp.es, sin PDF), con el texto literal y los títulos cortos editoriales
src/data/2026/generales/programas/upn.json                  resultado que consume la web; la fecha es la de consulta (19 de noviembre de 2026)
public/2026/generales/programas/podemos-paz-casa-y-trabajo-2026.pdf PDF de Podemos «Así de básico: Paz, casa y trabajo» (141 páginas, 17 de noviembre de 2026), copia de la web oficial de Podemos (podemos.info), sin optimizar: pesa 1,8 MB
scripts/extract_podemos.py           extracción de 442 medidas numeradas en 6 bloques (el quinto con 3 secciones); comprueba la numeración y los títulos de bloque y sección contra el PDF
src/data/2026/generales/programas/podemos.json      resultado que consume la web; las medidas 10-14 y 393 solo remiten a otro apartado
public/2026/generales/programas/eh-bildu-garantia-y-derechos-2026.pdf PDF del programa de EH Bildu «Garantía y derechos» (30 páginas, 16 de noviembre de 2026), tal como lo publica el diario Naiz; sin optimizar: pesa 0,6 MB
scripts/extract_ehbildu.py           extracción de 188 propuestas (cada viñeta, o cada párrafo en las secciones en prosa) en 3 capítulos y 21 secciones
src/data/2026/generales/programas/eh-bildu.json     resultado que consume la web; las propuestas no tienen número ni título, y la última de la sección 2.5 pierde su viñeta en el PDF
scripts/extract_pacma.py             extracción de 102 propuestas en 3 bloques; comprueba los apartados contra el índice del PDF
src/data/2026/generales/programas/pacma.json        resultado que consume la web; cada apartado de último nivel del PDF (1.1.8.1) es una propuesta
public/2023/generales/programas/pacma-programa-2023.pdf PDF de PACMA para el 23J (76 páginas, 6 de julio de 2023, fecha de los metadatos), copia de pacma.es sin optimizar: pesa 1,1 MB
scripts/extract_pacma_2023.py        extracción de 93 propuestas en 3 bloques y 30 secciones (PDF de Word, otra maqueta que la de 2026); comprueba los apartados contra el índice del PDF. `npm run data -- 2023/generales pacma`
src/data/2023/generales/programas/pacma.json        resultado que consume la web de 2023; mismo criterio de propuestas y de categorías que el programa de 2026
public/2019/generales/programas/pacma-reevolucion-28a-2019.pdf PDF de PACMA para el 28A (92 páginas, 8 de abril de 2019), copia de pacma.es sin optimizar: pesa 0,9 MB
public/repeticiones/2019/generales/programas/pacma-reevolucion-10n-2019.pdf PDF de PACMA para el 10N (91 páginas), copia de pacma.es sin optimizar; el texto es el mismo del 28A
scripts/extract_pacma_2019.py        extracción de 119 propuestas en 3 bloques, para el 28A y el 10N; corrige las ligaduras de la fuente. `npm run data -- 2019/generales pacma 28a`; el 10N, llamando al script con `10n`
src/data/{2019,repeticiones/2019}/generales/programas/pacma.json resultado que consume la web de cada elección
scripts/extract_vox_2019.py          vuelve a leer las 100 medidas de VOX de 2019 (el mismo documento en el 28A y el 10N), con cifras y plazos. `npm run data -- 2019/generales vox`
scripts/extract_plib.py              las 80 propuestas de P-LIB (tabla de cuatro fases) de 2015, 26J, 28A y 10N. `npm run data -- 2015/generales p-lib 2015` y `npm run data -- 2019/generales p-lib 2019`; las repeticiones, llamando al script con `repeticiones/2016` o `repeticiones/2019`
public/repeticiones/2016/generales/programas/vox-hacer-espana-grande-otra-vez-2016.pdf PDF de VOX «Hacer España grande otra vez» para el 26J (86 páginas, 10 de junio de 2016), copia de la web del partido en Internet Archive, sin optimizar: pesa 0,9 MB
scripts/extract_vox_2016.py          extracción de 506 medidas en 15 bloques y 94 secciones; `python scripts/extract_vox_2016.py <pdf> src/data/repeticiones/2016/generales/programas/vox.json`
src/data/repeticiones/2016/generales/programas/vox.json resultado que consume la web; el PDF repite los números 8 a 13 y muchas medidas no tienen título
public/2015/generales/programas/iu-cuadernos-unidad-popular-2015.pdf PDF oficial de Izquierda Unida «Cuadernos programáticos para la Unidad Popular» para el 20D (340 páginas, 1 de diciembre de 2015, fecha de los metadatos), copia del archivo histórico de izquierdaunida.org sin optimizar: pesa 0,95 MB
scripts/extract_iu_2015.py           extracción de 1.173 propuestas (cada viñeta «−» de primer nivel) en 10 cuadernos y 37 secciones; descarta los ladillos marginales del Cuaderno 5. `npm run data -- 2015/generales iu`
src/data/2015/generales/programas/iu.json resultado que consume la web; las propuestas no tienen número ni título propio
public/2015/generales/programas/vox-tu-voz-en-el-congreso-2015.pdf PDF de VOX «Tu voz en el Congreso» para el 20D (106 páginas, 7 de diciembre de 2015), copia de la web del partido en Internet Archive, optimizado: 0,5 MB frente a los 0,7 MB del original
scripts/extract_cs_2015.py           programa de Cs del 20D (338 páginas con el texto dibujado como imágenes, copia del PDF oficial en Internet Archive, 82 MB, sin copia en `public/`): lee el OCR de Windows (`scripts/ocr_pages.ps1`, tras `--render`) y corrige «a»/«o» por la forma de la letra (`scripts/ocr_glyphs.py`). `npm run data -- 2015/generales cs`
scripts/extract_erc_am_2023.py       programa marco de ERC-AM para las municipales de 2023 (160 páginas, viñetas sin numerar: 1.215 propuestas en 5 bloques y 36 temas; PDF optimizado de 3,5 MB a 1,1 MB). `npm run data -- 2023/municipales erc`
src/data/2015/generales/programas/cs.json resultado que consume la web
scripts/extract_vox_2015.py          extracción de 544 propuestas (cada punto de primer nivel de una lista) en 15 bloques; usa el lector de extract_vox_2016.py. `npm run data -- 2015/generales vox`
src/data/2015/generales/programas/vox.json resultado que consume la web; los títulos de los bloques son los mismos del 26J
public/2015/generales/programas/pacma-programa-20d-2015.pdf PDF de PACMA para el 20D (56 páginas, 26 de noviembre de 2015, fecha de los metadatos), copia de pacma.es sin optimizar: pesa 0,7 MB
public/repeticiones/2016/generales/programas/pacma-programa-26j-2016.pdf PDF de PACMA para el 26J (56 páginas, 7 de junio de 2016), copia de pacma.es sin optimizar: pesa 0,7 MB
scripts/extract_pacma_2015.py        extracción de 78 propuestas (2015) y 81 (2016) en 7 bloques. `npm run data -- 2015/generales pacma 2015`; el 26J, llamando al script con `2016`
src/data/{2015,repeticiones/2016}/generales/programas/pacma.json resultado que consume la web de cada elección; cada apartado de último nivel es una propuesta
public/2015/generales/programas/upyd-mas-espana-20d-2015.pdf PDF de UPyD «Más España» para el 20D (80 páginas, 2 de diciembre de 2015), copia de todoliteratura.es (no es una fuente del partido), sin optimizar: pesa 0,4 MB
scripts/extract_upyd_2015.py         extracción de 483 propuestas numeradas en 12 capítulos; `npm run data -- 2015/generales upyd`
src/data/2015/generales/programas/upyd.json resultado que consume la web; las propuestas no tienen título propio
public/repeticiones/2016/generales/programas/upyd-nuestro-pacto-es-contigo-26j-2016.pdf UPyD «Nuestro pacto es contigo» para el 26J (53 páginas): imágenes de una copia en SlideShare, subida por un usuario el 22 de junio de 2016 (no es una fuente del partido), reducidas a cuatro colores: 2,8 MB
scripts/extract_upyd_2016.py         parte de upyd.json del 20D, aplica los cambios de redacción y comprueba cada propuesta contra el texto del 26J; `python scripts/extract_upyd_2016.py <slideshare.html> src/data/2015/generales/programas/upyd.json src/data/repeticiones/2016/generales/programas/upyd.json --pdf <imágenes> <pdf>`
src/data/repeticiones/2016/generales/programas/upyd.json resultado que consume la web; 483 propuestas
public/2011/generales/programas/pacma-programa-20n-2011.pdf PDF de PACMA para el 20N (24 páginas, 31 de octubre de 2011, fecha de los metadatos), copia de pacma.es sin optimizar: pesa 0,1 MB
scripts/extract_pacma_2011.py        extracción de las 65 propuestas numeradas en 11 áreas. `npm run data -- 2011/generales pacma`
src/data/2011/generales/programas/pacma.json resultado que consume la web
public/2011/generales/programas/upyd-programa-20n-2011.pdf PDF de UPyD para el 20N (50 páginas, 26 de octubre de 2011), copia del servidor s01.s3c.es (no es una fuente del partido), sin optimizar: pesa 0,8 MB
scripts/extract_upyd_2011.py         extracción de 424 propuestas en 11 capítulos; el PDF repite los números 86 y 87 y salta el 232. `npm run data -- 2011/generales upyd`
src/data/2011/generales/programas/upyd.json resultado que consume la web; las propuestas no tienen título propio
public/2008/generales/programas/upyd-programa-9m-2008.pdf PDF de UPyD para el 9M (105 páginas, 16 de febrero de 2008), copia publicada por El Mundo (no es una fuente del partido), sin optimizar: pesa 0,6 MB
scripts/extract_upyd_2008.py         extracción de 311 propuestas en 10 capítulos: cada punto o viñeta de primer nivel de las listas de propuestas. `npm run data -- 2008/generales upyd`
src/data/2008/generales/programas/upyd.json resultado que consume la web; las propuestas no tienen número ni título propio
public/2026/generales/programas/fe-jons-programa-electoral-2026.pdf PDF de FE de las JONS (60 páginas, 13 de noviembre de 2026), facilitado a la redacción en Google Drive; optimizado: 3,3 MB frente a los 19,2 MB del original
scripts/extract_fe_jons.py           extracción de 262 medidas en 6 bloques: los puntos numerados (1.1, 1.2…) y las 25 piezas del Anexo I sin numerar; comprueba los capítulos contra el índice del PDF
src/data/2026/generales/programas/fe-jons.json      resultado que consume la web; las medidas no tienen título y el del anexo lleva la fase del plan como plazo
public/2026/generales/programas/pcte-programa-de-lucha-2026.pdf «Programa de lucha» del PCTE (24 páginas, sin fecha), versión impresa de su [web](https://oposicionobrera.pcte.es/es/); sin optimizar: pesa 0,3 MB
scripts/extract_pcte.py              extracción de 95 medidas en 11 bloques: cada ficha de «Ejes de lucha» es una medida; comprueba los bloques contra el índice del PDF
src/data/2026/generales/programas/pcte.json         resultado que consume la web
public/2026/generales/programas/pctc-programa-de-lluita-2026.pdf «Programa de lluita» del PCTC (24 páginas, sin fecha), edición en catalán del programa del PCTE (PDF [oficial](https://oposicionobrera.pcte.es/assets/docs/CAT-Programa-de-lluita-PCTC-d.pdf)); sin optimizar: pesa 0,3 MB
scripts/extract_pctc.py              extracción de 95 medidas en 11 bloques: cada ficha de «Eixos de lluita» es una medida; comprueba que hay las mismas fichas por bloque que en el PCTE
src/data/2026/generales/programas/pctc.json         resultado que consume la web
public/2026/generales/programas/pctg-programa-de-loita-2026.pdf «Programa de loita» del PCTG (24 páginas, sin fecha), edición en gallego del «Programa de lucha» del PCTE (PDF [oficial](https://oposicionobrera.pcte.es/assets/docs/GAL-Programa-de-loita-PCTG.pdf)); sin optimizar: pesa 0,3 MB
scripts/extract_pctg.py              extracción de 95 medidas en 11 bloques: cada ficha de «Eixos de loita» es una medida; comprueba que hay las mismas fichas por bloque que en el PCTE
src/data/2026/generales/programas/pctg.json         resultado que consume la web
public/2026/generales/programas/psoe-la-fuerza-de-seguir-avanzando-2026.pdf PDF oficial del PSOE «La fuerza de seguir avanzando» (114 páginas, 15 de noviembre de 2026), optimizado: 3,2 MB frente a los 12,0 MB del original
scripts/extract_psoe.py              extracción de los 500 compromisos numerados en 8 capítulos y 57 secciones; comprueba capítulos, secciones y apartados contra el índice del PDF
src/data/2026/generales/programas/psoe.json         resultado que consume la web; la negrita inicial de cada compromiso es su título cuando es una frase completa
public/2026/generales/programas/convergents-programa-electoral-2026.pdf PDF oficial de Convergents (48 páginas, en catalán, 27 de noviembre de 2025 según sus metadatos), sin optimizar: pesa 1,2 MB
scripts/extract_convergents.py       extracción de 300 propuestas en 10 compromisos y 48 objetivos: cada «✓» del PDF es una propuesta; comprueba los compromisos contra el índice del PDF
src/data/2026/generales/programas/convergents.json  resultado que consume la web; las propuestas no tienen número ni título en el PDF
public/2026/generales/programas/teruel-existe-programa-29n-2026.pdf PDF oficial completo de Teruel Existe (15 páginas, publicado el 13 de noviembre de 2026; sin fecha en sus metadatos), sin optimizar: pesa 0,2 MB
scripts/extract_teruel_existe.py     extracción de 140 medidas en 12 bloques y 20 secciones: cada viñeta es una medida y su comienzo en negrita, el título; comprueba los bloques contra el índice del PDF
src/data/2026/generales/programas/teruel-existe.json resultado que consume la web; las medidas 125 y 126 repiten casi literalmente la 7 y la 8
public/2026/generales/programas/compromis-front-valencia-programa-29n-2026.pdf PDF oficial completo de Compromís: Front Valencià (64 páginas, en valenciano, publicado el 13 de noviembre de 2026; sin fecha en el texto, la de creación del PDF), sin optimizar: pesa 0,3 MB
scripts/extract_compromis.py        extracción de 547 medidas en 7 bloques y 50 apartados: cada viñeta de primer nivel es una medida, sin número ni título (el título es su primera frase); comprueba los apartados contra el índice del PDF
src/data/2026/generales/programas/compromis-front-valencia.json resultado que consume la web; la categoría de cada medida es editorial (el deporte va a Lengua, cultura y memoria y los derechos de los animales a Campo, mar y mundo rural)
public/2026/generales/programas/geroa-bai-bases-politicas-29n-2026.pdf «Bases políticas» de Geroa Bai (14 páginas, publicado el 12 de noviembre de 2026; los metadatos dicen 13 de noviembre), sin optimizar: pesa 0,2 MB
scripts/extract_geroa_bai.py         17 compromisos en 5 capítulos, transcritos del texto en prosa y comprobados literalmente contra el PDF
src/data/2026/generales/programas/geroa-bai.json    resultado que consume la web; el texto de cada compromiso es literal y su título corto, editorial
public/2026/generales/programas/upc-programa-electoral-29n-2026.pdf programa electoral completo de Unidad del Pueblo Canario (19 páginas, 16 de noviembre de 2026; publicado el 20 de noviembre); sin optimizar: pesa 0,6 MB
scripts/extract_upc.py               extracción de las 143 propuestas en 5 bloques y 16 ejes
src/data/2026/generales/programas/upc.json          resultado que consume la web
public/2026/generales/programas/psc-la-forca-de-catalunya-2026.pdf manifiesto electoral del PSC «La força de Catalunya» (8 páginas, en catalán, 16 de noviembre de 2026), optimizado: 1,0 MB frente a los 3,0 MB del original
scripts/extract_psc.py               16 compromisos en 4 bloques, transcritos del texto en prosa y comprobados literalmente contra el PDF
src/data/2026/generales/programas/psc.json          resultado que consume la web
public/2026/generales/programas/d21-*.pdf            los cinco PDF de «Soluciones» de Democracia 21, tal como los publica mi.democracia21.es y sin optimizar (España Limpia 13 págs., Vivienda 9, Educación 8, Sanidad 6 y Potencia energética 4): pesan entre 0,2 y 0,5 MB; el de España Limpia es el del 11 de noviembre de 2026, con el mismo texto que la copia anterior
scripts/build_d21.py                 las 95 medidas de D21, escritas a mano como resumen de su PDF (los cinco PDF no comparten maqueta) y con un enlace a su documento
public/2026/generales/programas/lib-*.pdf            los seis PDF de Liberación Canaria, tal como los publica su web y sin optimizar (De RUP a PTU 33 págs., Regulación de la residencia 11, Estatuto PAI 17, Puertos y aeropuertos 7, Hacienda canaria 11 y Política Nacional Canaria de Vivienda 292): pesan entre 0,2 y 1,6 MB
scripts/extract_lib.py                50 propuestas de LIB: cada una es el pasaje del PDF entre una línea de inicio y otra de fin; el título corto es editorial (`--depurar <archivo>` vuelca el texto)
src/data/2026/generales/programas/lib.json          resultado que consume la web
src/data/2026/generales/programas/d21.json          resultado que consume la web
public/2026/generales/programas/ixlg-programa-senado-2026.pdf PDF oficial de Iniciativa por La Gomera para el Senado (11 páginas, 4 de noviembre de 2026); pesa 0,5 MB
scripts/extract_ixlg.py              extracción de 22 medidas en 4 bloques y 7 secciones; la medida 7 es un texto largo sobre el REF y la 12 lleva su título en mayúsculas
src/data/2026/generales/programas/ixlg.json         resultado que consume la web
public/2026/generales/programas/nex-programa-generales-29n-2026.pdf PDF del programa de Nuevo Extremeñismo - Adelante Extremadura (15 páginas, 16 de noviembre de 2026; fuente oficial: https://www.nuevoext.es/#/programa); pesa 0,5 MB
scripts/extract_nex.py               extracción de 150 propuestas en 11 bloques y 25 secciones; las propuestas no tienen número ni título (el título es su primera frase)
src/data/2026/generales/programas/nex.json          resultado que consume la web
public/2026/generales/programas/comuns-programa-29n-2026.pdf PDF oficial de Comuns-Front Ampli (134 páginas, 16 de noviembre de 2026), en catalán; pesa 2,0 MB
scripts/extract_comuns.py            extracción de 1.098 medidas en 6 bloques y 6 secciones: cada medida es una viñeta, sin número ni título (el título es su primera frase)
src/data/2026/generales/programas/comuns.json       resultado que consume la web; los textos están en catalán
public/2026/generales/programas/junts-programa-electoral-29n-2026.pdf PDF oficial de Junts per Catalunya (90 páginas, en catalán, 18 de noviembre de 2026 según sus metadatos; fuente oficial: https://www.tualcentre.cat/app/uploads/2026/11/PROGRAMA-ELECTORAL_JUNTS_29N.pdf), sin optimizar: pesa 1,3 MB
scripts/extract_junts.py             extracción de 620 propuestas en 3 bloques, 26 capítulos y 135 objetivos: solo cuentan los «punts de programa» (código 1.1., 1.2.…, que se repite en cada capítulo); comprueba los capítulos contra el índice del PDF y no cuenta las competencias, los objetivos, el «Retiment de comptes» ni el anexo
src/data/2026/generales/programas/jxcat.json       resultado que consume la web; los puntos no tienen título (el título es su primera frase) y el capítulo de animales usa la categoría más cercana
.cache/2026/generales/eguzkilore-web.html           página oficial de Eguzkilore (https://www.eguzkilore-na.org/sample-page/), guardada para el extractor; el programa es solo web, sin PDF ni fecha
scripts/extract_eguzkilore.py        extracción de 64 propuestas en un solo bloque y 7 secciones
src/data/2026/generales/programas/eguzkilore.json   resultado que consume la web
scripts/extract_fia.py               20 medidas en 2 bloques (diez compromisos y diez medidas del programa político), transcritas a mano de los dos carteles de https://www.fia-independientes.es/ELECCIONES-29N/ (imágenes sin texto, sin PDF ni fecha)
src/data/2026/generales/programas/fia.json          resultado que consume la web
.cache/2026/generales/alhora/                       una página de texto por política de https://alhora.cat/politiques/, guardadas para el extractor; el programa es solo web, sin PDF ni fecha
scripts/extract_alhora.py            extracción de 41 medidas en 6 bloques, en catalán; el título de cada una es el de la página
src/data/2026/generales/programas/alhora.json       resultado que consume la web; los textos están en catalán
.cache/2026/generales/agenda-valenciana-web.txt     texto de https://www.agendavalenciana.org/index.html#programa, guardado para el extractor; el programa es solo web, sin PDF ni fecha
scripts/extract_agenda_valenciana.py 16 medidas en 6 ejes, comprobadas literalmente contra el texto guardado
src/data/2026/generales/programas/agenda-valenciana.json resultado que consume la web
public/2026/generales/programas/formentera-viva-senado-2026.pdf PDF oficial bilingüe de Formentera Viva al Senado (28 páginas, sin fecha en metadatos), optimizado: 1,2 MB frente a los 5,2 MB del original
scripts/extract_formentera_viva.py     extracción de 30 medidas en 10 ejes (tres propuestas concretas por eje bajo «Qué defenderemos», páginas en castellano)
src/data/2026/generales/programas/formentera-viva.json resultado que consume la web
public/2026/generales/programas/arames-programa-29n-2026.pdf PDF oficial de Ara Més-Front Ampli (9 páginas en pliego doble, 17 impresas, en catalán, 17 de noviembre de 2026), sin optimizar: pesa 2,8 MB
scripts/extract_arames.py              extracción de 160 medidas numeradas en 5 bloques y 24 secciones (el título corto es la primera frase)
src/data/2026/generales/programas/arames.json resultado que consume la web; los textos están en catalán
src/data/2026/generales/programas/eaj-pnv.json      30 propuestas transcritas de la [página oficial del PNV](https://www.eaj-pnv.eus/es/programa-elecciones-generales-2026/)
public/2026/generales/datos-electorales/candidaturas-proclamadas-2026.pdf BOE, candidaturas proclamadas el 3 de noviembre
public/2026/generales/datos-electorales/candidaturas-proclamadas-2026-correccion.pdf BOE, corrección oficial del 7 de noviembre
public/2026/generales/datos-electorales/candidaturas-proclamadas-2026-correccion-2.pdf BOE, corrección oficial del 21 de noviembre (solo la firma de la Junta de Burgos; no cambia listas)
scripts/extract_candidaturas.py      extrae las listas, aplica las correcciones y genera la geometría del mapa
public/2026/generales/datos-electorales/candidaturas.json listas oficiales por provincia, circunscripción y cámara
src/data/2026/generales/provincias.json             geometrías simplificadas de las 52 provincias
public/2026/generales/datos-electorales/mapa-provincias.svg imagen base del mapa con áreas HTML interactivas
src/data/taxonomia.json              21 categorías, colectivos y palancas comunes
src/data/2026/generales/analysis.ts                 lectura editorial («Las claves») por programa
src/data/temas.ts                    temas que dividen: pregunta y dos posturas; común a todas las elecciones
src/data/2026/generales/posturas.ts  postura de cada partido en cada tema, con las medidas que la apoyan (la compilación las comprueba)
src/data/2026/generales/encuestas.ts encuestas (fecha, enlace a la publicación original y porcentajes) y páginas oficiales de cada encuestadora (la skill `.claude/skills/actualizar-encuestas/` explica cómo añadir las nuevas)
```

Para regenerar los datos de cualquier partido o elección (definidos en `scripts/data/<año>/<tipo>.json`):

```
npm run data -- 2026/generales pp
npm run data -- 2026/generales --list
```

Si omites `<año>/<tipo>`, usa `ELECTION` (por defecto `2026/generales`). Los scripts de PDF necesitan Python con PyMuPDF; los que admiten `--depurar <archivo>` escriben un volcado legible.

Para regenerar los datos del PP: `npm run data -- 2026/generales pp` (necesita Python con PyMuPDF).
Para regenerar los datos del BNG: `npm run data:bng` (necesita Python con PyMuPDF).
Para regenerar los datos de Coalición Canaria: `npm run data:cc` (necesita Python con PyMuPDF).
Para regenerar los datos de ERC: `npm run data:erc` (necesita Python con PyMuPDF).
Para regenerar los datos de SALF: `npm run data:salf` (necesita Python con PyMuPDF).
Para regenerar los datos de Por un Mundo Más Justo: `npm run data:mundo-mas-justo` (necesita Python con PyMuPDF).
Para regenerar los datos de Feministas al Congreso: `npm run data:pfac` (necesita Python con PyMuPDF).
Para regenerar los datos de En Acción 3e: `npm run data:tercera-edad` (necesita Python con PyMuPDF).
Para regenerar los datos de VOX: `npm run data:vox` (necesita Python con PyMuPDF).
Para regenerar los datos de Drago Canarias: `npm run data:drago-canarias` (necesita Python con PyMuPDF).
Para regenerar los datos del Frente Amplio: `npm run data:fa` (con `--depurar <archivo>` escribe un volcado legible de cada propuesta).
Para regenerar los datos de los compromisos de UPN: `npm run data:upn`.

Para regenerar los datos de la Agenda Aragonesa de CHA-Frente Amplio: `npm run data:cha-fa` (con `--depurar <archivo>` escribe un volcado legible de cada propuesta).
Para regenerar los datos de Podemos: `npm run data:podemos` (necesita Python con PyMuPDF; con `--depurar <archivo>` escribe un volcado legible de cada medida).

Para regenerar los datos de EH Bildu: `npm run data:eh-bildu` (necesita Python con PyMuPDF; con `--depurar <archivo>` escribe un volcado legible de cada propuesta).
Para regenerar los datos de PACMA: `npm run data:pacma` (necesita Python con PyMuPDF; con `--depurar <archivo>` escribe un volcado legible de cada propuesta).
Para regenerar los datos de Convergents: `npm run data:convergents` (necesita Python con PyMuPDF; con `--depurar <archivo>` escribe un volcado legible de cada bloque y cada propuesta).
Para regenerar los datos del PSOE: `npm run data:psoe` (necesita Python con PyMuPDF; con `--depurar <archivo>` escribe un volcado legible de cada compromiso).
Para regenerar los datos de Compromís: `npm run data:compromis` (necesita Python con PyMuPDF; con `--depurar <archivo>` escribe un volcado legible de cada medida).

Para regenerar los datos de Teruel Existe: `npm run data:teruel-existe` (necesita Python con PyMuPDF; con `--depurar <archivo>` escribe un volcado legible de cada medida).
Para regenerar los datos de Geroa Bai: `npm run data:geroa-bai` (necesita Python con PyMuPDF; con `--depurar <archivo>` escribe un volcado legible de cada compromiso).
Para regenerar los datos de Unidad del Pueblo Canario: `npm run data:upc` (necesita Python con PyMuPDF; con `--depurar <archivo>` escribe un volcado legible de cada eje).
Para regenerar los datos de Liberación Canaria: `npm run data:lib` (lee los seis PDF de `public/2026/generales/programas/`).

Para regenerar los datos de Democracia 21: `npm run data:d21` (solo Python: las medidas están en el propio script).
Para regenerar los datos de Iniciativa por La Gomera: `npm run data:ixlg` (necesita Python con PyMuPDF).
Para regenerar los datos de Nuevo Extremeñismo - Adelante Extremadura: `npm run data:nex` (necesita Python con PyMuPDF).
Para regenerar los datos de Junts per Catalunya: `npm run data:junts` (necesita Python con PyMuPDF; con `--depurar <archivo>` escribe un volcado legible de cada capítulo, objetivo y propuesta).
Traducciones al castellano (capa aparte, marcada, nunca sustituye al original): `src/data/2026/generales/traducciones/<partido>.json`, que lee `src/lib/translations.ts` y muestra `MeasureCard` como un bloque plegable. Proceso: `python scripts/traducir.py preparar <id> <carpeta> 78` corta las medidas en trozos; un modelo traduce cada trozo (`out-NN.json`); un segundo modelo lo revisa contra el original (`rev-NN.json`); `python scripts/traducir.py unir <id> <carpeta> <idioma>` junta el resultado y para si faltan medidas o si cambian las cifras, los párrafos o las viñetas. Además de las medidas, el archivo lleva `bloques`, `secciones` y `citas` (las citas cortas de «Los números del programa»), que la ficha usa con el interruptor «Original / Castellano» (`LanguageToggle.astro`, `Bilingual.astro`, `data-tooltip-es`): por defecto se ve el idioma original. Hecho para Junts (620 medidas), ERC (227), Convergents (300), Alhora (41), BNG (518), Compromís (547), Comuns (1098) y Ara Més-Front Ampli (160). Las medidas 1013 a 1093 de Comuns las tradujo un modelo y las revisó otro. La 1053 de Comuns unía dos propuestas porque el PDF no tiene la viñeta de la segunda (página 128): el extractor la separa, y la nueva 1054 es la segunda propuesta. Los títulos de bloques, lemas, secciones y citas de ERC, Alhora, BNG, Convergents, Compromís y Comuns los tradujo un solo modelo, y los revisó otro agente, que no encontró errores. Los de Ara Més-Front Ampli los revisó también otro agente, que corrigió tres citas. Una sección de ERC («pagesia») se cambió a «campesinado» tras esa revisión. No es una traducción oficial ni la ha revisado una persona, y la ficha lo dice.
Para regenerar los datos de Eguzkilore: `npm run data:eguzkilore` (lee `.cache/2026/generales/eguzkilore-web.html`, la página guardada).
Para regenerar los datos de la FIA: `npm run data:fia` (solo Python: las medidas están en el propio script).
Para regenerar los datos de Alhora: `npm run data:alhora` (lee las páginas guardadas en `.cache/2026/generales/alhora/`).
Para regenerar los datos de Agenda Valenciana: `npm run data:agenda-valenciana` (lee `.cache/2026/generales/agenda-valenciana-web.txt`).
Para regenerar los datos de Comuns-Front Ampli: `npm run data:comuns` (necesita Python con PyMuPDF).
Para regenerar los datos de Formentera Viva: `npm run data:formentera-viva` (necesita Python con PyMuPDF; con `--depurar <archivo>` escribe un volcado legible).
Para regenerar los datos de Ara Més-Front Ampli: `npm run data:arames` (necesita Python con PyMuPDF; con `--depurar <archivo>` escribe un volcado legible).
Para regenerar los datos del PCTG: `npm run data:pctg`. Para regenerar los datos del PCTE: `npm run data:pcte` (necesita Python con PyMuPDF; con `--depurar <archivo>` escribe un volcado legible de cada bloque y cada medida).
Para regenerar los datos del PCTC: `npm run data:pctc` (necesita Python con PyMuPDF; con `--depurar <archivo>` escribe un volcado legible de cada bloque y cada medida).
Para regenerar los datos de FE de las JONS: `npm run data:fe-jons` (necesita Python con PyMuPDF; con `--depurar <archivo>` escribe un volcado legible de cada medida).
Para regenerar los datos de Adelante Andalucía: `npm run data:adelante` (consulta las páginas oficiales por área; procesa 637 propuestas temáticas y 82 territoriales, numeradas del 1 al 719. Las 29 prioridades del resumen no se cuentan de nuevo).
Para regenerar candidaturas y mapa: `npm run data:candidaturas` (necesita Python con PyMuPDF y conexión para obtener el GeoJSON de provincias). Se usan las proclamaciones del BOE del 3 de noviembre y todas las correcciones de la resolución del 7 de noviembre; las circunscripciones insulares se muestran separadas. El mapa emplea áreas HTML (`<map>`) y se deriva de la capa de provincias del Ministerio de Transportes y Movilidad Sostenible (Sistema de Información Urbana, servicio `SIU/ENTIDADES_TERRITORIALES_EGRN`). En Ceuta y Melilla, el script quita los diques del puerto, que a esa escala son picos finos.
La portada agrupa los partidos autonómicos por comunidad y muestra los tres temas más frecuentes de cada programa. El PDF aportado de ERC salta de la propuesta 167 a la 198 y de la 250 a la 252; el análisis incluye solo las 227 propuestas presentes en el documento.

## Markdown para agentes

Cada página de un partido tiene una versión en Markdown: `/<partido>/index.md` (`src/lib/markdown.ts`, `src/pages/[party]/index.md.ts`). La página HTML la anuncia con `<link rel="alternate" type="text/markdown">`.

## Estructura del código

Todo el código (variables, funciones, tipos, clases CSS) está en inglés. Los textos de la web, las URL públicas y las claves de los JSON de datos siguen en español.

```
src/
  content.config.ts       colección «programs»: valida cada JSON y lo traduce al modelo en inglés
  lib/
    program-schema.ts     esquema Zod: claves españolas del JSON → modelo en inglés (Program, Measure, Block…)
    programs.ts           carga y consulta de programas
    presence.ts           dónde se presenta cada partido; estatales y autonómicos
    taxonomy.ts           categorías, colectivos (target groups) y palancas (levers)
    geography.ts          geometría del mapa de provincias
    routes.ts             todas las URL del sitio (no se escribe ninguna ruta a mano)
    agent-data.ts         datos de /agentes/*.json para las herramientas WebMCP
    webmcp/               context.ts (detecta la API y registra) y tools.ts (las herramientas de todo el sitio)
    format.ts, color.ts, collections.ts, tooltip.ts, blocks.ts, site.ts
  styles/                 tokens.css, base.css, objects.css (ver «Sistema de diseño»)
  components/
    ui/                   Button, Tag, Panel, SectionHeading, BlockChip, Tooltip
    layout/               SiteHeader, SiteFooter
    charts/               BarList, BlockBar, MeasureMap, DeadlineTimeline
    candidacies/          CandidacyMap, PresenceMap
    party/, measures/     ProgramCard, UnpublishedNotice, MeasureCard
  layouts/BaseLayout.astro
  pages/                  [party]/ (programa, medidas, bloques), categorias/, design-system/
```

Reglas:

- Las páginas y los componentes importan con el alias `@/` (por ejemplo `@/lib/routes`).
- Los datos nunca se leen con claves españolas fuera de `program-schema.ts`, `taxonomy.ts`, `geography.ts` y `presence.ts`.
- Antes de entregar un cambio: `npm run check` y `npm run build`.

## Sistema de diseño

La documentación viva está en `/design-system/`: color, contraste en los dos temas, tipografía, espacio, bordes y componentes. Los colores y las razones de contraste se leen de `src/styles/tokens.css` al compilar, así que la página no puede quedar desactualizada.

- **Tokens** (`src/styles/tokens.css`): el único sitio con valores de color, tipografía, espacio, bordes, sombras, capas y movimiento. Cada color usa `light-dark()`: el tema claro y el oscuro se definen en una sola línea.
- **Temas**: sin atributo, el tema sigue al sistema. `data-theme="light"` o `"dark"` en `<html>` lo fija. El botón de la cabecera guarda la elección.
- **Páginas de partido**: `BaseLayout` redefine `--color-accent`, `--color-highlight` y `--color-brand`. El texto sobre el color del partido se calcula (negro o blanco) para cumplir WCAG.
- **Contraste**: 4,5:1 en texto pequeño y 3:1 en texto grande en negrita, en los dos temas. Una pieza que invierte tinta y papel no usa un color de acento como texto.

## Añadir otro programa

La skill del proyecto `.claude/skills/analizar-programa/` describe el proceso completo (fuente oficial, compresión del PDF, extractor, clasificación, claves, posturas y comprobaciones). Resumen:

1. Copia el PDF a `public/2026/generales/programas/`.
2. Escribe un extractor para su maquetación (el de PP usa las fuentes Anth/Montserrat del documento).
3. Asigna las categorías con los mismos `id` de `src/data/taxonomia.json`.
4. Guarda el JSON en `src/data/2026/generales/programas/<id>.json`. La web lo detecta sola y crea sus páginas.
5. Añade sus claves en `src/data/2026/generales/analysis.ts`.
