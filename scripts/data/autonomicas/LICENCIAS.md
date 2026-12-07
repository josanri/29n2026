# Fuentes y licencias de los datos autonómicos

Datos descargados el 6 de diciembre de 2026. `scripts/build_autonomicas_archive.py` los convierte en `public/archivo/autonomicas/` y cada resumen lleva el campo `license`, que la página de resultados muestra al pie.

| Territorio | Fuente | Licencia |
| --- | --- | --- |
| Aragón | [Open Data Aragón](https://opendata.aragon.es/ckan/dataset/resultados-electorales-agrupados-a-escala-autonomica-historico) | CC BY 4.0 |
| Castilla y León (1983, votos por mesa) | [Datos abiertos Junta de Castilla y León](https://datos.gob.es/es/catalogo/a07002862-datos-basicos-de-elecciones-a-las-cortes) | CC BY 4.0 |
| Castilla y León (1987–2026, resultados oficiales) | [Junta Electoral de CyL](https://juntaelectoral.ccyl.es/resultadoselectorales.html) · BOCYL | Acto oficial: sin propiedad intelectual (art. 13 LPI); se cita la fuente |
| País Vasco | [Open Data Euskadi · Procesos electorales](https://hauteskundeak.euskadi.eus/informacion/descargas-de-ficheros-de-resultados-de-elecciones/webelec00-content/es/) | Reconocimiento de autoría ([aviso legal](https://www.euskadi.eus/gobierno-vasco/-/informacion-legal-opendata/)) |
| Cataluña | [Dades obertes gencat · Processos electorals](https://analisi.transparenciacatalunya.cat/d/ntc4-rnwr) | [Llicència oberta d'ús d'informació - Catalunya](https://administraciodigital.gencat.cat/ca/dades/dades-obertes/informacio-practica/llicencies/) |
| Cantabria | [ICANE](https://datos.icane.es/en_GB/dataset/elecciones-regional) | No declarada en el conjunto; se cita la fuente |
| Ceuta y Melilla | [Infoelectoral](https://infoelectoral.interior.gob.es/es/elecciones-celebradas/resultados-electorales/) (Ministerio del Interior) | CC BY 4.0 (aviso legal de Infoelectoral) |
| Andalucía 2026 | [Resultados Elecciones Andalucía](https://resultadoseleccionesandalucia.es/) (CSV de datos abiertos) | [CC BY 3.0 ES](https://creativecommons.org/licenses/by/3.0/es/) ([aviso legal](https://resultadoseleccionesandalucia.es/aviso-legal.html)). La página muestra la fórmula que pide: «Información obtenida del Portal de la Junta de Andalucía» |
| Andalucía 2012–2022 | Junta Electoral de Andalucía: BOJA núm. 74/2012, 71/2015, 248/2018 y 132/2022 | Acto oficial: sin propiedad intelectual ([art. 13 LPI](https://www.boe.es/buscar/act.php?id=BOE-A-1996-8930#a13)); se cita la junta y el boletín |
| Andalucía 1986 y 1994–2008 | Junta Electoral de Andalucía: BOJA núm. 78/1986, 104/1994, 38/1996, 38/2000, 62/2004 y 63/2008 | Acto oficial (art. 13 LPI); se cita la junta y el boletín |
| Andalucía 1982 y 1990 | [Resultados Elecciones Andalucía](https://resultadoseleccionesandalucia.es/) (SIEL de la Junta) | CC BY 3.0 ES, con la fórmula «Información obtenida del Portal de la Junta de Andalucía» |
| Galicia 2024 | [Xunta Electoral de Galicia, DOG núm. 47, 06/03/2024](https://www.xunta.gal/dog/Publicados/2024/20240306/AnuncioG2453-050324-1_es.html) | Acto oficial (art. 13 LPI). El IGE y el portal de la Xunta permiten además reutilizar citando la fuente ([aviso legal](https://www.xunta.gal/aviso-legal-do-portal-da-xunta)) |
| Comunidad de Madrid 2023 | [Junta Electoral Provincial de Madrid, BOCM núm. 136, 09/06/2023](https://www.bocm.es/bocm-20230609-72) | Acto oficial (art. 13 LPI) |
| Comunitat Valenciana 2023 | [Junta Electoral de la Comunitat Valenciana, DOGV núm. 9618, 15/06/2023](https://dogv.gva.es/datos/2023/06/15/pdf/2023_6826.pdf) | Acto oficial (art. 13 LPI) |

Notas de método:

- Castilla y León 2011, 2015 y 2019 se tomaron de las resoluciones de la Junta Electoral del BOCYL (`oficial.json`). 1987–2007 se leyeron de PDF escaneados con OCR y revisión visual; 2022 y 2026 se leyeron de los anexos del BOCYL. 1983 (sin voto CERA, que se creó en 1985) se calcula con D'Hondt provincial a partir de los votos por mesa de la Junta.
- En `oficial.json` constan los partidos con escaño y los de más del 1 % de los votos válidos que se pudieron leer.
- Cantabria: votos válidos = votos totales - votos nulos, porque las columnas de partidos del ICANE no recogen todas las candidaturas menores.

- Comprobación de las cifras tecleadas a mano (07-12-2026): Madrid 2023 coincide con el BOCM salvo el censo, corregido a 5.211.710; Galicia 2024 coincide con el DOG salvo los votos válidos, corregidos a 1.501.857; la Comunitat Valenciana 2023 coincide con el DOGV (el censo es la suma de las tres provincias).
- Andalucía 1982–2008 (07-12-2026): las cifras antiguas venían de las memorias del Parlamento de Andalucía, que reserva sus derechos, y varias no coincidían con el BOJA (por ejemplo, IULV-CA 2000: 227.354 frente a 327.435; participación 2000: 60,70 % frente a 68,71 %). Se sustituyen por las resoluciones de la Junta Electoral de Andalucía, que coinciden con el SIEL. En 1986 el BOJA da solo los votos por provincia: los totales de partido son la suma (coinciden con el SIEL) y los votos válidos = votos a candidaturas + blancos. En 1990 el BOJA núm. 69 excluye cinco mesas de Almería anuladas por sentencia (se repitió la votación) y da 61 escaños al PSOE-A y 27 al PP; el resultado final, con 62 y 26 (BOJA núm. 61, relación de diputados), se toma del SIEL. No se encontró en el BOJA la resolución de resultados de 1982. Los porcentajes se calculan sobre los votos válidos.
- Andalucía 2012–2022 (07-12-2026): 2018 y 2022 coinciden con el BOJA. En 2012 los votos de partido coinciden, pero el censo, los votantes y los votos válidos eran otros (6.379.803 frente a 6.392.620 electores); se toman los del BOJA. En 2015 el BOJA no cuadra por dentro: las filas de provincia de los cinco partidos con escaño suman menos que la fila TOTAL (PSOE-A 1.411.278 frente a 1.411.755), aunque los votos a candidaturas por provincia sí suman el total. Se toma la fila TOTAL, que es el resultado proclamado; antes había una mezcla (PSOE-A con la suma de provincias y Podemos con 590.011, que no sale en el BOJA).
