# Votaciones del Congreso

`/legislaturas/` y `/legislaturas/<id>/` (de la X, 2011, a la XV, 2026; antes, solo los totales: ver abajo) muestran lo que votó cada partido en el Pleno del Congreso. La ficha de cada partido (`/partidos/<id>/#votaciones`) tiene sus votaciones de todas las legislaturas.

| Qué | Dónde |
|---|---|
| Partidos, grupos y listas de cada legislatura | `src/lib/congress-legislatures.ts` |
| Cómo se cuenta cada partido | `src/lib/congress-votes.ts` (y sus pruebas) |
| Datos de cada legislatura (en git) | `src/data/congreso/<id>/votaciones.json` (por partido) y `diputados.json` (por diputado) |
| Script que hace los datos | `scripts/congreso/votaciones.ts` (`npm run congreso:votaciones`, o `-- --legislatura xiv`) |
| Lista de votaciones (un año cada vez) | `src/components/congress/VoteList.astro`, que carga `/legislaturas/<id>/datos/<año>.json` |
| Descarga en bruto (fuera de git) | `.cache/congreso/votaciones-<id>.json`, `diputados-xv.json` y `diputados-x-xiv.json` |

## Antes de 2011: solo los totales (I a IX)

Los datos abiertos empiezan en la X legislatura. Para la I a la IX (1979–2011) solo hay el Diario de Sesiones de cada pleno, en PDF, con los totales de cada votación y sin el voto de cada diputado: no se sabe qué votó cada partido. `/legislaturas/<id>/` de esas legislaturas (`src/pages/legislaturas/[antigua]/`) muestra las cifras, el resultado y el enlace al diario de cada votación; no hay tabla por partidos ni hemiciclo.

| Qué | Dónde |
|---|---|
| Legislaturas y número de diarios | `TOTALS_LEGISLATURES` en `src/lib/congress-legislatures.ts` |
| Lectura del texto de un diario | `src/lib/congress-session-text.ts` (y sus pruebas) |
| Datos (en git) | `src/data/congreso/<id>/totales.json` |
| Script | `scripts/congreso/diarios.ts` (`npm run congreso:diarios`, o `-- --legislatura ix`) |
| Lista de votaciones | `src/components/congress/TotalsList.astro`, que carga `/legislaturas/<id>/datos/<año>.json` |
| Diarios en bruto (fuera de git) | `.cache/congreso/ds/L<n>/PL_<nnn>.pdf` y su texto (`.txt`, de `pdftotext`) |

- Cada diario está en `https://www.congreso.es/public_oficiales/L<n>/CONG/DS/PL/PL_<nnn>.PDF` (de `PL_001` al último, sin huecos). La legislatura constituyente (1977–1979) no está en esa ruta.
- De cada votación se lee: el título del punto («— Del Grupo Parlamentario…»), la frase antes de «Comienza la votación», el resultado («Efectuada la votación, dio el siguiente resultado: votos emitidos, 333; a favor, 154; en contra, 170; abstenciones, nueve») y lo que dice la Presidencia después («Queda rechazada»).
- Los diarios de los años ochenta son escaneos con errores de lectura (OCR). El lector acepta las claves mal escritas («votos mnitidm») y la letra O en un número. Si las cifras no suman los votos emitidos, la votación lleva `revisar` y la página lo dice.
- Las páginas a dos columnas a veces mezclan el texto: entonces falta el texto de la votación o el resultado. Ante la duda, vale el PDF.
- Los últimos diarios de una legislatura pueden ser de la Diputación Permanente (`permanente`), que actúa con las Cortes disueltas.
- Descarga: como la de los datos abiertos, en un navegador con una página de congreso.es abierta. Cada PDF se descarga con `fetch` y se guarda con la descarga del navegador (`download.saveAs` de Playwright), con 0,3 s de pausa: unos 2.400 diarios, unos 1,5 GB, en algo más de una hora.

## Los dos ficheros de cada legislatura

- `votaciones.json`: cada votación (fecha, texto, punto, totales) y, por partido, cuántos diputados votaron sí, no, abstención o no votaron. Es lo que leen las páginas.
- `diputados.json`: el voto de cada diputado, para dibujar el Congreso escaño a escaño. `votos[i]` tiene un carácter por diputado (`S`, `N`, `A`, `X` no vota, `.` no era diputado ese día), en el orden de `votaciones` de `votaciones.json`. Cada diputado tiene `tramos`: su grupo, su partido y su asiento desde una votación hasta el siguiente tramo. Las páginas aún no lo leen.

## Cómo se cuenta

- El voto de un partido es la opción (sí, no, abstención) de la mayoría de sus diputados que votaron. «No votó»: ningún diputado votó.
- «Dividido»: la segunda opción tiene al menos dos diputados y una décima parte de los votos del partido, o empata con la primera. Un voto suelto en contra suele ser un error de un diputado.
- El partido de cada diputado es su grupo en cada votación. Un grupo con varios partidos (Grupo Mixto, Grupo Plural: `split`) se separa por la lista que eligió a cada diputado (`lists`), y algunos diputados van a mano (`deputies`: listas conjuntas como CC-NC).
- En un grupo separado, un diputado de la lista de un partido con grupo propio ha dejado ese partido: cuenta en «otros» (Gómez de la Serna en 2016, Ábalos en 2024).
- En las primeras votaciones (sin grupos aún) cada diputado cuenta con su lista (`noGroupLists` primero).
- Faltan las votaciones por llamamiento: su ZIP solo trae una imagen, sin el voto de cada diputado (en la XV, las investiduras de 2023 y otros tres días). Están en `soloImagen` del fichero y en la nota de la página. No se añaden a mano.
- Una votación secreta (un suplicatorio) tiene los totales y ningún voto por diputado.
- No se dice si una votación se aprobó: algunas necesitan mayoría absoluta y los datos no lo indican. Se dan los totales.

## Cómo volver a descargar

El servidor del Congreso (Akamai) bloquea las peticiones que no vienen de un navegador. La descarga se hace en un navegador con la página `https://www.congreso.es/es/opendata/votaciones` abierta:

1. La página de la legislatura (`/es/opendata/votaciones?p_p_id=votaciones&p_p_lifecycle=0&p_p_state=normal&p_p_mode=view&targetLegislatura=XIV&currentLegislatura=XV`) tiene en un script la lista de días con votaciones (`diasVotaciones`).
2. La página de cada día (`…&targetLegislatura=XIV&targetDate=DD/MM/AAAA`) enlaza un ZIP con un JSON por votación, y también el JSON de cada votación por separado. Algunos ZIP de la X dan 404: entonces se baja el JSON de cada votación.
3. Cada JSON tiene `informacion` (sesión, número, título, texto, punto), `totales` y `votaciones` (asiento, diputado, grupo, voto).
4. Se guarda todo en `.cache/congreso/votaciones-<id>.json`: `diputados`, `grupos`, `votos` y `asientos` son listas, y cada votación tiene en `v` cuartetos de índices (diputado, grupo, voto, asiento). `imagenes` son los días cuyo ZIP solo trae imágenes.

Los diputados salen de `https://www.congreso.es/es/opendata/diputados`: para la XV, «Diputados en Activo» y «Diputados de Baja» (`diputados-xv.json`, `{ activos, baja }`); para la X a la XIV, `odsDiputados10` a `odsDiputados14` (`diputados-x-xiv.json`, `{ X: [...], … }`). Se guardan sin `BIOGRAFIA`.

Con dos legislaturas a la vez y pausas de 0,5 s, las seis legislaturas (unos 620 días) tardan unas dos horas.

Después:

```sh
npm run congreso:votaciones
```

El script avisa si la descarga no terminó, si hubo errores, si un grupo no está en la tabla de la legislatura y qué diputados cuentan como «otros». Si un diputado está mal, se corrige en `src/lib/congress-legislatures.ts`.
