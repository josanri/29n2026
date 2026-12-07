# Fuentes y licencias de los datos autonómicos

Datos descargados el 6 de diciembre de 2026. `scripts/build_autonomicas_archive.py` los convierte en `public/archivo/autonomicas/` y cada resumen lleva el campo `license`, que la página de resultados muestra al pie.

| Territorio | Fuente | Licencia |
| --- | --- | --- |
| Aragón | [Open Data Aragón](https://opendata.aragon.es/ckan/dataset/resultados-electorales-agrupados-a-escala-autonomica-historico) | CC BY 4.0 |
| Castilla y León (1983, votos por mesa) | [Datos abiertos Junta de Castilla y León](https://datos.gob.es/es/catalogo/a07002862-datos-basicos-de-elecciones-a-las-cortes) | CC BY 4.0 |
| Castilla y León (1987–2026, resultados oficiales) | [Junta Electoral de CyL](https://juntaelectoral.ccyl.es/resultadoselectorales.html) · BOCYL | Publicación oficial; se cita la fuente |
| País Vasco | [Open Data Euskadi · Procesos electorales](https://hauteskundeak.euskadi.eus/informacion/descargas-de-ficheros-de-resultados-de-elecciones/webelec00-content/es/) | Reconocimiento de autoría ([aviso legal](https://www.euskadi.eus/gobierno-vasco/-/informacion-legal-opendata/)) |
| Cataluña | [Dades obertes gencat · Processos electorals](https://analisi.transparenciacatalunya.cat/d/ntc4-rnwr) | [Llicència oberta d'ús d'informació - Catalunya](https://administraciodigital.gencat.cat/ca/dades/dades-obertes/informacio-practica/llicencies/) |
| Cantabria | [ICANE](https://datos.icane.es/en_GB/dataset/elecciones-regional) | No declarada en el conjunto; se cita la fuente |
| Ceuta y Melilla | [Infoelectoral](https://infoelectoral.interior.gob.es/es/elecciones-celebradas/resultados-electorales/) (Ministerio del Interior) | CC BY 4.0 (aviso legal de Infoelectoral) |
| Andalucía 2026 | [Resultados Elecciones Andalucía](https://resultadoseleccionesandalucia.es/) (CSV de datos abiertos) | [CC BY 3.0 ES](https://creativecommons.org/licenses/by/3.0/es/) ([aviso legal](https://resultadoseleccionesandalucia.es/aviso-legal.html); habla de los «textos» del portal) |
| Andalucía 1982–2022 | Memorias del Parlamento de Andalucía y BOJA | No declarada; se cita la fuente |
| Galicia, Comunidad de Madrid, Comunitat Valenciana | IGE, BOCM, ARGOS / DOGV | No comprobada: las páginas de la fuente no se pudieron leer o no declaran licencia. Los portales de datos abiertos de Galicia (CC BY-SA 4.0) y de Madrid (CC BY 4.0) no son la fuente de estos datos |

Notas de método:

- Castilla y León 2011, 2015 y 2019 se tomaron de las resoluciones de la Junta Electoral del BOCYL (`oficial.json`). 1987–2007 se leyeron de PDF escaneados con OCR y revisión visual; 2022 y 2026 se leyeron de los anexos del BOCYL. 1983 (sin voto CERA, que se creó en 1985) se calcula con D'Hondt provincial a partir de los votos por mesa de la Junta.
- En `oficial.json` constan los partidos con escaño y los de más del 1 % de los votos válidos que se pudieron leer.
- Cantabria: votos válidos = votos totales - votos nulos, porque las columnas de partidos del ICANE no recogen todas las candidaturas menores.
