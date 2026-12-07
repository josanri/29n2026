# Electosfera

Aplicación web construida con [Astro](https://astro.build/) para leer, analizar y comparar programas electorales, candidaturas, encuestas, debates y resultados electorales en España. Publicada en [electosfera.es](https://electosfera.es).

Cada programa se descompone en medidas con categoría, colectivos, palancas, plazos, cifras y enlace a su documento oficial. El sitio agrupa múltiples convocatorias (generales, archivo histórico y municipales) en una sola compilación.

## Qué incluye

- **Programas y medidas**: lectura por bloques, explorador con filtros, búsqueda tolerante a erratas y traducciones al castellano como capa aparte para programas en lenguas cooficiales.
- **Comparación y análisis**: taxonomía común, temas que dividen, tests interactivos («Sin siglas» y «Temas que dividen») y seguimiento de debates y encuestas.
- **Territorio y resultados**: mapas interactivos de candidaturas, simulador de Congreso y pactos de investidura, resultados de Congreso, Senado, municipios, distritos, secciones censales y evolución del recuento.
- **Acceso para agentes**: versiones en Markdown (`index.md`) y herramientas WebMCP de solo lectura.

## Inicio rápido

Requisitos:

- Node.js (para la aplicación Astro, tests y scripts de resultados)
- Python 3 con `pymupdf` (solo necesario para regenerar datos desde PDF)

```sh
npm install
npm run dev       # servidor local en http://localhost:4321
npm run check     # comprobación de tipos de Astro y TypeScript
npm test          # batería de tests (Vitest)
npm run build     # compilación estática en dist/
```

Para compilar con URLs canónicas, `sitemap` y `robots.txt` de producción:

```sh
SITE_URL=https://electosfera.es npm run build
```

## Documentación

- [Arquitectura](docs/arquitectura.md) — Organización por elección, estructura del código, rutas principales y Cloudflare Worker.
- [Sistema de diseño](docs/sistema-de-diseno.md) — Tokens, componentes reutilizables, mapa de archivos y reglas técnicas de interfaz.
- [Datos y extracción](docs/datos.md) — Regeneración de programas (`npm run data`), candidaturas, mapas, traducciones, imágenes Open Graph y guía para añadir un programa.
- [Resultados electorales](docs/resultados.md) — Formatos JSON, estados de la página, captura desde la API oficial, importador genérico y simulacros locales.
- [Soporte para agentes](docs/agentes.md) — Versiones `index.md` y herramientas WebMCP de solo lectura.
- [Compilación y despliegue](docs/despliegue.md) — Producción con `SITE_URL`, despliegue en Cloudflare Workers y configuración de dominio canónico.

## Contribuir

Antes de proponer cambios, comprueba que pasan las verificaciones del proyecto:

```sh
npm run check
npm test
npm run build
```

Consulta las convenciones del repositorio en [docs/arquitectura.md](docs/arquitectura.md) y [AGENTS.md](AGENTS.md).

## Licencia

Distribuido bajo licencia [MIT](LICENSE).
