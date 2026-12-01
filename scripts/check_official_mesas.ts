/**
 * Checks whether the Ministerio del Interior has published official 29N 2026 polling-station («mesa electoral»)
 * download files on `resultados.29neleccionesgenerales.es` (`downloads.groups[id="resultados"]`) or
 * `infoelectoral.interior.gob.es` (`02202611_MESA.zip`).
 *
 * Usage:
 *   npm run resultados:mesas:comprobar
 */
export {};

const HEADERS: Record<string, string> = {
  Accept: 'application/json, text/plain, */*',
  'Accept-Language': 'es-ES,es;q=0.9',
  'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
  Origin: 'https://resultados.29neleccionesgenerales.es',
  Referer: 'https://resultados.29neleccionesgenerales.es/',
};

interface DownloadLink {
  id?: string;
  path?: string;
  title?: { es?: string };
}

interface OfficialConfig {
  source?: string;
  scrutinyRecordsAvailable?: boolean;
  downloads?: {
    origin?: string;
    groups?: Array<{ id?: string; links?: DownloadLink[] }>;
  };
}

let foundOfficial = false;

try {
  const response = await fetch('https://resultados.29neleccionesgenerales.es/backend-difu/web/getConfig', {
    headers: HEADERS,
    signal: AbortSignal.timeout(15_000),
  });
  if (!response.ok) {
    console.log(`resultados.29neleccionesgenerales.es: HTTP ${response.status}`);
  } else {
    const config = (await response.json()) as OfficialConfig;
    const group = config.downloads?.groups?.find((entry) => entry.id === 'resultados');
    const links = group?.links ?? [];
    console.log(
      `resultados.29neleccionesgenerales.es: source=${config.source ?? 'desconocido'}, scrutinyRecordsAvailable=${Boolean(config.scrutinyRecordsAvailable)}, enlaces de mesas=${links.length}`,
    );
    if (links.length > 0) {
      foundOfficial = true;
      const origin = (config.downloads?.origin ?? 'https://resultados.29neleccionesgenerales.es').replace(/\/+$/, '');
      for (const link of links) {
        console.log(`  - ${link.title?.es ?? link.id ?? 'Archivo'}: ${origin}${link.path ?? ''}`);
      }
    }
  }
} catch (error) {
  console.log(`resultados.29neleccionesgenerales.es: error de red (${error instanceof Error ? error.message : String(error)})`);
}

try {
  const infoUrl = 'https://infoelectoral.interior.gob.es/estaticos/docxl/apliextr/02202611_MESA.zip';
  const head = await fetch(infoUrl, {
    method: 'HEAD',
    headers: { 'User-Agent': HEADERS['User-Agent'] },
    signal: AbortSignal.timeout(15_000),
  });
  if (head.ok) {
    foundOfficial = true;
    console.log(`Infoelectoral: DISPONIBLE (${infoUrl}, ${head.headers.get('content-length') ?? '?'} bytes)`);
  } else {
    console.log(`Infoelectoral (${infoUrl}): HTTP ${head.status} (compruébalo también en el navegador si el WAF bloquea peticiones automáticas)`);
  }
} catch (error) {
  console.log(`Infoelectoral: error de red (${error instanceof Error ? error.message : String(error)})`);
}

if (!foundOfficial) {
  console.log('Todavía no constan archivos públicos oficiales por mesa del 29N 2026.');
  console.log('Cuando estén disponibles, descarga 02202611_MESA.zip en .cache/interior/ y ejecuta:');
  console.log('  npm run mapas:secciones');
  console.log('  npm run resultados:mesas');
}
