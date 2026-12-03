# Soporte para agentes

Electosfera expone versiones en Markdown de sus páginas y herramientas de solo lectura mediante WebMCP.

## Páginas en Markdown

Las páginas del sitio ofrecen una versión en texto Markdown en `<ruta>/index.md` y la anuncian en el HTML mediante `<link rel="alternate" type="text/markdown">`.

- Las páginas estáticas generan su `index.md` en compilación mediante `integrations/markdown-pages.mjs` y endpoints dedicados (`src/pages/**/index.md.ts`, lógica compartida en `src/lib/markdown/`).
- Las rutas dinámicas de medidas (`/<elección>/partidos/<partido>/medidas/<n>/index.md`) y municipios (`/<año>/municipales/<municipio>/index.md`) se renderizan al vuelo en el Worker (`worker/measure.ts` y `worker/municipality.ts`).

## Herramientas WebMCP

En navegadores compatibles con [WebMCP](https://webmachinelearning.github.io/webmcp/), el sitio registra herramientas de solo lectura para agentes integrados en el navegador. Si el navegador no soporta la API, no se descarga ningún script adicional (comprobación en `BaseLayout.astro`).

| Herramienta | Ámbito | Descripción |
|---|---|---|
| `listar_partidos` | Todas las páginas | Partidos, ámbito, comunidades y disponibilidad de programa |
| `buscar_medidas` | Todas las páginas | Búsqueda tolerante a erratas (mismo índice que `/buscar/`), con filtros por partido y categoría |
| `leer_medidas` | Todas las páginas | Texto completo de medidas con página del PDF y enlaces |
| `ficha_partido` | Todas las páginas | Resumen del programa: categorías, «Las claves», cifras, plazos, derogaciones y bloques |
| `listar_categorias` | Todas las páginas | Taxonomía común de categorías |
| `posturas_por_tema` | Todas las páginas | Temas que dividen y postura de cada partido con sus medidas |
| `filtrar_medidas` | `/<elección>/partidos/<partido>/medidas/` | Aplica filtros al explorador en pantalla y devuelve los resultados visibles |
| `mostrar_busqueda` | `/<elección>/buscar/` | API declarativa vinculada al formulario de búsqueda |

Detalles de implementación:

- Los datos consumidos por las herramientas se generan en `/<elección>/agentes/partidos.json` y `/<elección>/agentes/<partido>.json` (`src/lib/agent-data.ts`).
- El registro de herramientas reside en `src/lib/webmcp/` (`context.ts` y `tools.ts`).
- Los errores de parámetros devuelven `{ "error": "…" }` con indicaciones de corrección.
- Los tests interactivos («Sin siglas» y «Temas que dividen») no exponen herramientas deliberadamente.
