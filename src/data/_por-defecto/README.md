# Módulos por defecto

`@eleccion/<módulo>` busca primero el módulo en la carpeta de la elección (`src/data/<elección>/`) y, si no lo
encuentra, aquí (plugin `election-modules` en `astro.config.mjs`). Así, cada elección solo tiene los datos que
cambian: una elección sin encuestas no necesita `encuestas.ts`, y una sin Senado no necesita `senado.ts`.

- Los tipos de los datos están en `src/lib/election-data.ts`, una vez para todas las elecciones.
- `eleccion.ts` no tiene módulo por defecto: cada elección lo necesita.
- Un módulo de aquí importa los otros con `@eleccion/…`: así usa los de la elección cuando existen.
