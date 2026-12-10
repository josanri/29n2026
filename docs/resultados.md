# Resultados electorales

La página `/<elección>/resultados/` consume archivos JSON estáticos desde `public/<elección>/resultados/datos/`. Mientras los archivos no existen, la página recibe un `404` y mantiene el estado de espera.

## Formatos de datos

Los formatos están definidos y validados en `src/lib/results.ts` y `src/lib/turnout.ts`:

- `espana.json` (`electosfera-resultados/1`): una entrada por circunscripción con escrutado, censo escrutado, votantes, nulos, blancos y votos (y escaños, si la fuente los incluye) por candidatura. El total nacional es la suma de las circunscripciones. Si faltan escaños, se calculan mediante D'Hondt con umbral del 3 % (LOREG, art. 163).
- `municipios-<provincia>.json`: resultados municipales de una provincia (código INE de 5 cifras). Se carga bajo demanda al abrir la provincia.
- `distritos-<municipio>.json`: resultados por distrito en grandes ciudades (`districtTowns` en `resultados.ts`).
- `secciones-<municipio>.json` y `secciones-indice.json`: resultados por sección censal y mesa electoral (`npm run resultados:mesas`).
- `senado.json` (`electosfera-senado/1`, opcional): resultados por candidato en las 60 circunscripciones del Senado (`senateConstituencies` en `resultados.ts`). Si la fuente no marca electos, se asignan a los candidatos más votados (LOREG, art. 166).
- `participacion.json` (`electosfera-participacion/1`, opcional) y `participacion-<provincia>.json`: avances de participación de las 14:00 y las 18:00 para España, comunidades, provincias y municipios, con la comparativa de la elección anterior.
- `evolucion.json` (`electosfera-evolucion/1`, opcional) e `historico/<marca>/`: serie cronológica de instantáneas (`espana.json` y `senado.json`). Con 2 o más instantáneas, `/resultados/` habilita el reproductor «Cómo fue el recuento».

## Estados de la página

Se configuran mediante `resultsConfig.status` en `src/data/<elección>/resultados.ts`:

| Estado | Comportamiento |
|---|---|
| `proximamente` | Antes de `opensAt`, muestra la cuenta atrás y el enlace oficial. A partir de `opensAt`, consulta los datos cada `refreshSeconds` segundos y los muestra en cuanto están disponibles |
| `provisional` | Carga los datos desde el primer momento y refresca cada `refreshSeconds` segundos |
| `definitivo` | Carga los datos del escrutinio general una sola vez |

## Captura desde la API oficial

El script `scripts/resultados/results_official.ts` (adaptador en `src/lib/results_official.ts`) consulta la API oficial de difusión del Ministerio del Interior y escribe los archivos normalizados en `public/<elección>/resultados/datos/`:

```sh
# Comprobar conectividad sin escribir archivos
npm run resultados:oficial -- --forzar --una-vez --dry-run

# Capturar solo avances de participación
npm run resultados:oficial -- --solo-participacion --una-vez

# Captura continua guardando respuestas crudas fuera de git
npm run resultados:oficial -- --raw .cache/29n-raw

# Captura del escrutinio general definitivo
npm run resultados:oficial -- --definitivo --una-vez
```

Características del capturador:

- **Ritmo de consulta**: lee `getConfig` respetando `polling.interval_MS` (30 s por defecto) y espera sin escribir mientras `isOpen` es `false`.
- **Caché de catálogos**: descarga `getNomenclator` y `getPartidosColorAgrup` una vez y los recarga solo si cambia su versión.
- **Conservación de participación**: si en disco hay más avances publicados que en la respuesta nueva, se conservan.
- **Agrupación de candidaturas**: asigna cada partido a `resultsParties` por `aliases`, después por su código de `agrupacion` oficial y finalmente por nombre. Si aparece una candidatura sin agrupar (`x-…`), añade sus siglas a `aliases` en `src/data/<elección>/resultados.ts`.
- **Histórico resistente a reinicios**: ante cada cambio guarda una instantánea deduplicada en `evolucion.json` e `historico/<marca>/`. Si el proceso se reinicia, continúa sobre el `evolucion.json` existente.

Opciones CLI disponibles:

| Opción | Efecto |
|---|---|
| `--cada <segundos>` | Fuerza el intervalo entre consultas |
| `--raw <carpeta>` | Guarda las respuestas crudas de la API (por ejemplo en `.cache/`) |
| `--historico-municipios` | Guarda también `municipios-<provincia>.json` en cada paso de `historico/` |
| `--solo-participacion` / `--sin-participacion` | Captura solo participación o la omite |
| `--sin-senado` / `--sin-municipios` | Omite Senado o municipios |
| `--forzar` | Descarga aunque `isOpen` sea `false` |
| `--una-vez` / `--dry-run` | Ejecuta un solo ciclo / no escribe en disco |
| `--definitivo` | Lee la fuente `def` en lugar de `pro` |
| `--base <url>` | Apunta a un servidor alternativo (por ejemplo el simulacro local) |
| `--ensayo` | Marca los archivos generados como simulación (`kind: 'simulacion'`) |

## Importador genérico

Para importar resultados desde otra fuente JSON o archivos locales:

```sh
npm run resultados:importar -- --fuente <url> --municipios <url-con-{provincia}> --senado <url>
```

Si los municipios vienen en un único archivo, omite `{provincia}`. Admite `--cada <segundos>` y `--definitivo`. Si la fuente usa otros nombres de campo o circunscripciones, añádelos a `FIELD_ALIASES` en `src/lib/results.ts` o a `aliases` en `senateConstituencies`.

## Simulacros y pruebas locales

Los datos de ensayo se marcan con `kind: 'simulacion'` y nunca se muestran en la interfaz salvo que la URL incluya `?ensayo`. No deben publicarse en producción.

### Ensayo sintético

```sh
npm run resultados:importar -- --ensayo 100
npm run dev
```

Abre `http://localhost:4321/2026/generales/resultados/?ensayo&provincia=29`. Genera también una evolución de 8 pasos para probar el reproductor.

### Simulacro con copia local de la API

1. Grabar una vez las respuestas reales en `.cache/` (fuera de git):
   ```sh
   npm run resultados:simulacro:grabar
   ```
2. Servir la copia local avanzando el escrutinio en pasos (usa los datos de referencia de la elección anterior incluidos en la propia API):
   ```sh
   npm run resultados:simulacro:api -- --pasos 12
   ```
3. En otra terminal, capturar en modo ensayo:
   ```sh
   npm run resultados:oficial -- --base http://localhost:8787 --ensayo --cada 5
   ```
4. Abrir `/resultados/?ensayo` con `npm run dev`. Al terminar, borra los archivos de ensayo de `public/<elección>/resultados/datos/`.
