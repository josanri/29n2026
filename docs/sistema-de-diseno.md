# Sistema de diseño

Referencia técnica de los tokens, componentes y reglas de interfaz de Electosfera. La versión pública con muestras vivas de color, contraste, tipografía y componentes está en `/design-system/` (`src/pages/design-system/index.astro`).

## Dónde está cada cosa

- `src/styles/tokens.css`: todos los tokens (color, tipografía, espacio, bordes, capas y movimiento). Único archivo con valores literales.
- `src/styles/base.css`: reinicio, barras de desplazamiento, foco y elementos HTML base.
- `src/styles/objects.css`: clases de estructura y superficie (`.container`, `.headline`, `.box`, `.box--interactive`, `.trama`, `.grid`, `.grid--2`, `.grid--3`, `.grid--cards`).
- `src/components/ui/`: piezas reutilizables sin datos: `Button.astro`, `Tag.astro`, `Panel.astro`, `SectionHeading.astro`, `BlockChip.astro`, `Icon.astro`, `ElectionMark.astro`, `Bilingual.astro`, `DuoDefs.astro` y `Tooltip.astro`.
- `src/components/home/`: portada de elección (`Hero.astro`, `HalftoneSphere.astro`, `ElectionBanner.astro`).
- `src/components/hub/`: portada general de Electosfera y archivo histórico desde 1976 (`HubNext.astro`, `HubResults.astro`, `HubArchive.astro`, `HubTimeline.astro`).
- `src/components/charts/`: gráficos de un programa (`BarList.astro`, `CategoryBars.astro`, `CategoryDonut.astro`, `CategoryRose.astro`, `BlockBar.astro`, `DeadlineTimeline.astro`, `MeasureMap.astro`).
- `src/components/candidacies/`: mapas de provincias y candidaturas (`CandidacyMap.astro`, `PresenceMap.astro`, `ProvinceMap.astro`).
- `src/components/simulator/`: simulador de escaños (`Hemicycle.astro`, `ShareIcon.astro`).
- `src/components/layout/`: cabecera, pie y logotipo (`SiteHeader.astro`, `SiteFooter.astro`, `Wordmark.astro`).
- `src/lib/color.ts`: cálculo de contraste (`readableTextColor()`, `shiftForContrast()`, `partyScaleStyle()`, `partyHighlightStyle()`).
- `src/lib/design-tokens.ts`: lectura de `src/styles/tokens.css` en compilación (`colorToken()`, `contrastBetween()`).
- `src/lib/tooltip.ts`: construcción segura de atributos `data-tooltip` (`tooltip(titulo, ...lineas)`).
- `src/lib/tests.ts`: lista de tests del menú «Tests» y de `/tests/`.
- `src/data/temas.ts`: temas que dividen, comunes a todas las elecciones; las posturas viven en `src/data/<año>/<tipo>/posturas.ts`.
- `src/data/<año>/<tipo>/encuestas.ts`: encuestas (porcentaje, muestra, escaños y enlace a la fuente).

## Componentes reutilizables

| Componente | Archivo | Props y uso |
| --- | --- | --- |
| `Button` | `src/components/ui/Button.astro` | `variant: 'default' \| 'ink'`, `size: 'md' \| 'sm'`, `as?: 'a' \| 'button' \| 'span'`. Renderiza `<a>` con `href` y `<button>` sin él. |
| `Tag` | `src/components/ui/Tag.astro` | `variant: 'default' \| 'ink' \| 'bold' \| 'highlight' \| 'party'`, `size: 'sm' \| 'md' \| 'lg'`. |
| `BlockChip` | `src/components/ui/BlockChip.astro` | `blockId`: combina muestra de trama y texto para los bloques de un programa. |
| `Panel` | `src/components/ui/Panel.astro` | `title`, `lead`, `as?: 'h2' \| 'h3'`, slot opcional `icon`. |
| `SectionHeading` | `src/components/ui/SectionHeading.astro` | `title`, `headingId` y slot por defecto para descripción o botón. |
| `Icon` | `src/components/ui/Icon.astro` | Rejilla `20 × 20`, trazo `2.2`, puntas cuadradas. `inline` ajusta el tamaño a `1em`. |
| `ElectionMark` | `src/components/ui/ElectionMark.astro` | `kind: 'generales' \| 'autonomicas' \| 'municipales'`, `size`. Usa `--mark-accent`. |
| `Tooltip` | `src/components/ui/Tooltip.astro` | Activa `data-tooltip` en cualquier elemento con `tooltip()` de `src/lib/tooltip.ts`. |
| `BarList` | `src/components/charts/BarList.astro` | Lista de barras en trama (`items`, `total`, `unit`, `singularUnit`). |
| `CategoryBars` | `src/components/charts/CategoryBars.astro` | Barras enlazadas por categoría (`items`, `unit`, `label`). |

## Reglas técnicas

- **Tokens obligatorios**: los componentes leen `var(--color-*)`, `var(--space-*)`, `var(--border-*)` y `var(--text-*)`. Nunca escribir colores ni medidas literales fuera de `src/styles/tokens.css`.
- **Dos temas con `light-dark()`**: cada token de color responde a `color-scheme: light dark` y a `data-theme="light" | "dark"` en `<html>`.
- **Sin texto sobre trama**: `.trama` (`--trama-light`, `--trama-medium`, `--trama-dense`) solo se usa como fondo decorativo o de barras; cualquier texto encima va en una placa sólida.
- **Flechas como icono**: nunca escribir caracteres de flecha en marcado ni en scripts. Usar `<Icon name="arrow-right" inline />` (o `arrow-left`, `arrow-down`). Lo verifica `src/lib/no-text-arrows.test.ts`.
- **Cifras en placa dentro de frases**: en Astro, añadir los espacios alrededor con `{' '}` cuando una etiqueta empieza en línea nueva.
- **Barras proporcionales**: en barras con `flex-grow`, no aplicar `padding` horizontal a los segmentos y ocultar segmentos vacíos para evitar huecos al final.
- **Transición de la esfera**: el mismo `view-transition-name` en origen y destino solo se anima bajo `prefers-reduced-motion: no-preference`.
- **Contraste de partido**: las superficies con color de partido calculan su texto con `readableTextColor()` y el mapa de presencia ajusta el color hasta 3:1 con `shiftForContrast()`.
