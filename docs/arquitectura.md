# Arquitectura

Electosfera es una aplicación estática generada con Astro acompañada de un Cloudflare Worker para rutas dinámicas de gran volumen (medidas individuales, municipios y tarjetas Open Graph).

## Organización por elección

Una sola compilación publica todas las elecciones, cada una en su ruta: `/<año>/<tipo>/` (por ejemplo `/2026/generales/` o `/2027/municipales/`) o `/<año>/<tipo>/<lugar>/` (por ejemplo `/2027/autonomicas/madrid/`). La portada `/` lista todas las elecciones detectadas automáticamente por `src/lib/elections.ts`.

```text
src/data/
  taxonomia.json              taxonomía común a todas las elecciones
  temas.ts                    temas que dividen (pregunta y dos posturas)
  _por-defecto/               módulos por defecto (calendario LOREG, sin encuestas…)
  <año>/<tipo>/
    eleccion.ts               metadatos de la elección (nombre, fecha, tipo)
    programas/<id>.json       programas electorales de la elección
    analysis.json             lectura editorial («Las claves»)
    posturas.ts               posturas por tema con medidas de soporte
    encuestas.ts              estimaciones de voto
    resultados.ts             configuración de resultados y candidaturas
public/
  _headers, _redirects        reglas de cabeceras y redirecciones
  favicon.*, sw.js            recursos comunes del sitio
  og/                         imágenes Open Graph generales
  <año>/<tipo>/
    programas/                PDF oficiales de los programas
    datos-electorales/        candidaturas, BOE y mapas
    og/                       imágenes Open Graph de las secciones
    resultados/datos/         archivos JSON estáticos de resultados
scripts/                      extracción de PDF, mapas, resultados y utilidades
.cache/                       descargas y archivos intermedios (fuera de git)
```

- **Resolución `@eleccion/`**: el plugin `election-modules` de `astro.config.mjs` resuelve `@eleccion/<módulo>` buscando primero en `src/data/2026/generales/` y después en `src/data/_por-defecto/`. `tsconfig.json` replica esas rutas para el tipado.
- **Tipos compartidos**: los tipos de datos electorales (`CalendarEvent`, `Poll`, `ResultsParty`, etc.) se centralizan en `src/lib/election-data.ts`.
- **Archivos públicos**: los archivos de `public/` se sirven en su misma ruta relativa (por ejemplo, `public/2026/generales/programas/pp.pdf` se publica en `/2026/generales/programas/pp.pdf`).
- **Añadir una elección**: crea `src/data/<elección>/eleccion.ts` y sus páginas bajo `src/pages/<elección>/`. La portada la detecta automáticamente al compilar.

### Elecciones municipales y programas históricos

- **Municipales**: una sola elección agrupa todos los municipios de España. `npm run municipios:ine` genera `src/data/2027/municipales/municipios.json` a partir del INE (tabla 29005, población y concejales según la LOREG, art. 179.1). Cada página `/2027/municipales/<municipio>/` se compone en el Worker (`worker/municipality.ts`) combinando `/datos/municipios.json` y la plantilla `/municipio/`. El pleno de 2023 proviene de `concejales-2023.json`; si un pleno cambió posteriormente, puede registrarse su composición actual en `plenos-actuales.json`. El gráfico usa un hemiciclo salvo que `salones.json` defina el plano del salón de plenos.
- **Programas de municipales pasadas**: pueden publicarse sin una web completa de elección colocando su JSON en `src/data/<año>/municipales/programas/`, con su `src/data/<año>/municipales/eleccion.json` (la elección y los nombres de descarga) y su `analysis.json`. `src/lib/program-election.ts` encuentra la carpeta, y las páginas salen de `src/pages/[year]/municipales/partidos/` (igual para `europeas` y para `autonomicas/[comunidad]`). El historial de cada partido (`/partidos/<id>/`) enlaza estos programas.

## Estructura del código

Todo el código (variables, funciones, tipos y clases CSS) está en inglés. Los textos de la interfaz, las URL públicas y las claves de los archivos JSON de datos están en español.

```text
src/
  content.config.ts       colecciones de Astro (`programs`, `programs2023`, `debates`)
  lib/
    program-schema.ts     esquema Zod: claves JSON en español → modelo en inglés
    programs.ts           carga y consulta de programas
    elections.ts          descubrimiento y resumen de elecciones
    presence.ts           ámbito y presencia territorial de cada partido
    taxonomy.ts           categorías, colectivos y palancas
    geography.ts          geometría del mapa de provincias
    routes.ts             generación centralizada de URL del sitio
    results.ts            normalización, D'Hondt y cálculos de resultados
    agent-data.ts         datos JSON para las herramientas WebMCP
    webmcp/               detección y registro de herramientas WebMCP
  styles/                 tokens.css, base.css, objects.css
  components/
    ui/                   componentes base (Button, Tag, Panel, Icon, Tooltip…)
    layout/               SiteHeader, SiteFooter
    charts/               gráficas y visualizaciones
    candidacies/          CandidacyMap, PresenceMap
    party/, measures/     tarjetas y vistas de programas y medidas
  layouts/BaseLayout.astro
  pages/                  rutas estáticas por elección y páginas globales
integrations/
  markdown-pages.mjs      generación de versiones `index.md` en compilación
worker/
  index.ts                Worker de Cloudflare (OG dinámicas, medidas, municipios y redirecciones)
  measure.ts              renderizado HTML y Markdown de medidas individuales
  municipality.ts         renderizado HTML y Markdown de municipios
  og/                     generación dinámica de tarjetas Open Graph
```

### Convenciones

- Las páginas y componentes importan módulos internos mediante el alias `@/` (por ejemplo `@/lib/routes`).
- Las claves en español de los JSON solo se leen en los módulos de adaptación (`program-schema.ts`, `taxonomy.ts`, `geography.ts`, `presence.ts`).
- No se escriben flechas Unicode (`→`, `←`, `↑`, `↓`) en textos de la interfaz; se utiliza `<Icon name="arrow-right" inline />` (comprobado por `src/lib/no-text-arrows.test.ts`).
- Antes de proponer un cambio, ejecuta `npm run check`, `npm test` y `npm run build`.

## Rutas principales

| Ruta | Contenido |
|---|---|
| `/` | Portada general con el índice de todas las elecciones |
| `/<elección>/` | Portada de una elección, mapa de provincias, candidaturas y lista de programas |
| `/<elección>/partidos/<partido>/` | Ficha y análisis del programa: estructura, categorías, colectivos, palancas y medidas |
| `/<elección>/partidos/<partido>/medidas/` | Explorador filtrable (`?cat=`, `?col=`, `?pal=`, `?bloque=`, `?q=`, `#m-123`) |
| `/<elección>/partidos/<partido>/medidas/<n>/` | Página individual de una medida (renderizada por el Worker) |
| `/<elección>/partidos/<partido>/bloque/<n>/` | Lectura completa de un bloque del programa |
| `/<elección>/categorias/` | Taxonomía común comparable entre partidos |
| `/<elección>/calendario/` | Fechas clave con exportación `.ics` (`/calendario.ics` y `/calendario/<id>.ics`) |
| `/<elección>/simulador/` | Simulador de Congreso y pactos de investidura (estado en `?e=`, `?c=`, `?v=`) |
| `/<elección>/resultados/` | Resultados de Congreso, Senado, participación, municipios, distritos, secciones y evolución |
| `/<elección>/encuestas/` | Seguimiento de estimaciones de voto con evolución y enlaces a fuentes |
| `/<elección>/tests/` | Tests interactivos («Sin siglas» y «Temas que dividen») |
| `/<elección>/debates/` | Transcripciones y análisis de debates |
| `/<elección>/buscar/` | Buscador de medidas |
| `/<elección>/agentes/*.json` | Índices JSON consumidos por las herramientas WebMCP |
| `/partidos/` y `/partidos/<partido>/` | Directorio e historial electoral de cada partido |
| `/<año>/municipales/<municipio>/` | Ficha municipal (renderizada por el Worker) |
| `/design-system/` | Documentación viva del sistema de diseño (no indexada) |

## Sistema de diseño

La documentación viva está disponible en `/design-system/` (colores, contraste en ambos temas, tipografía, espaciado, bordes y componentes). Los colores y las razones de contraste se leen directamente de `src/styles/tokens.css` en compilación.

- **Tokens** (`src/styles/tokens.css`): fuente única para color, tipografía, espaciado, bordes, sombras, capas y movimiento. Cada color usa `light-dark()` para definir el tema claro y el oscuro en una sola declaración.
- **Temas**: por defecto sigue la preferencia del sistema; `data-theme="light"` o `"dark"` en `<html>` fija el tema elegido por el usuario.
- **Colores por partido**: `BaseLayout` redefine `--color-accent`, `--color-highlight` y `--color-brand`. El color del texto sobre el color del partido se calcula automáticamente (negro o blanco) para cumplir WCAG.
- **Contraste**: mínimo 4,5:1 en texto pequeño y 3:1 en texto grande en negrita en ambos temas.
