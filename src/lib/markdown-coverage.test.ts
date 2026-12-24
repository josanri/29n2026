/**
 * Every valid public URL of the site must support its `/index.md` Markdown version.
 * Static pages get `index.md` either from a dedicated `.md.ts` endpoint or from `integrations/markdown-pages.mjs`
 * (which also fails `astro build` if any public `index.html` lacks a sibling `index.md`).
 * Dynamic Worker routes (`/medidas/<n>/` and `/municipales/<slug>/`) serve their own `/index.md`.
 */
import { readdirSync, readFileSync } from 'node:fs';
import { join, relative } from 'node:path';
import { describe, expect, it } from 'vitest';
import { extractMetaRefreshTarget, htmlToMarkdown, isInternalTemplate, makeConverter } from '../../integrations/markdown-pages.mjs';

const ALLOWED_MARKDOWN_PROP = new Set([
  'src/pages/2027/municipales/municipio/index.astro',
  'src/pages/[year]/municipales/municipio/index.astro',
  'src/pages/2026/generales/datos/medidas/[party].astro',
  // The page of an address that does not exist (`/404.html`): it is not a URL of the site, so it has no `index.md`.
  'src/pages/404.astro',
]);

const astroFilesIn = (dir: string): string[] =>
  readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const full = join(dir, entry.name);
    if (entry.isDirectory()) return astroFilesIn(full);
    return entry.name.endsWith('.astro') ? [full] : [];
  });

describe('index.md coverage for all valid URLs', () => {
  it('no public Astro page or component disables the markdown alternate link', () => {
    const root = process.cwd();
    const offenders = astroFilesIn(join(root, 'src'))
      .map((file) => ({ rel: relative(root, file).replace(/\\/g, '/'), text: readFileSync(file, 'utf8') }))
      .filter(({ rel }) => !ALLOWED_MARKDOWN_PROP.has(rel))
      .filter(({ text }) => /\bmarkdown=\{/.test(text))
      .map(({ rel }) => rel);

    expect(offenders).toEqual([]);
  });

  it('extractMetaRefreshTarget reads Astro and manual redirect targets', () => {
    expect(extractMetaRefreshTarget('<meta http-equiv="refresh" content="0;url=/1977/generales/resultados/">')).toBe(
      '/1977/generales/resultados/',
    );
    expect(extractMetaRefreshTarget('<meta http-equiv="refresh" content="0; url=/2026/generales/tests/sin-siglas/" />')).toBe(
      '/2026/generales/tests/sin-siglas/',
    );
    expect(extractMetaRefreshTarget('<main><h1>Hola</h1></main>')).toBeNull();
  });

  it('isInternalTemplate exempts only the two Worker HTML templates', () => {
    expect(isInternalTemplate('2026/generales/datos/medidas/pp/index.html')).toBe(true);
    expect(isInternalTemplate('2027/municipales/municipio/index.html')).toBe(true);
    expect(isInternalTemplate('1977/generales/resultados/index.html')).toBe(false);
    expect(isInternalTemplate('2026/generales/buscar/index.html')).toBe(false);
    expect(isInternalTemplate('design-system/index.html')).toBe(false);
    expect(isInternalTemplate('2027/municipales/index.html')).toBe(false);
  });

  it('htmlToMarkdown converts advertised pages and rejects missing <main>', () => {
    const converter = makeConverter(new URL('https://electosfera.es'));
    const html = [
      '<!doctype html><html><head>',
      '<title>Resultados | Electosfera</title>',
      '<meta name="description" content="Resultados de 1977.">',
      '<link rel="canonical" href="https://electosfera.es/1977/generales/resultados/">',
      '<link rel="alternate" type="text/markdown" href="/1977/generales/resultados/index.md">',
      '</head><body><main><h1>Resultados</h1><p>Contenido.</p></main></body></html>',
    ].join('');

    const md = htmlToMarkdown(html, converter);
    expect(md).toContain('title: "Resultados | Electosfera"');
    expect(md).toContain('# Resultados');
    expect(md).toContain('Contenido.');

    const noMain = html.replace('<main><h1>Resultados</h1><p>Contenido.</p></main>', '<div>Sin main</div>');
    expect(htmlToMarkdown(noMain, converter)).toBe('missing-main');
  });

  it('htmlToMarkdown keeps button labels inside table cells while removing standalone buttons', () => {
    const converter = makeConverter(new URL('https://electosfera.es'));
    const html = [
      '<!doctype html><html><head>',
      '<title>Referéndum | Electosfera</title>',
      '<meta name="description" content="Resultados por provincia.">',
      '<link rel="canonical" href="https://electosfera.es/2005/referendum/resultados/">',
      '<link rel="alternate" type="text/markdown" href="/2005/referendum/resultados/index.md">',
      '</head><body><main>',
      '<button type="button">Volver a España</button>',
      '<table><thead><tr><th><button type="button">Provincia</button></th><th>SÍ</th></tr></thead>',
      '<tbody><tr><td><button type="button" class="prov-btn">Álava</button></td><td>66,3 %</td></tr></tbody></table>',
      '</main></body></html>',
    ].join('');

    const md = htmlToMarkdown(html, converter);
    expect(md).not.toContain('Volver a España');
    expect(md).toContain('| Provincia | SÍ |');
    expect(md).toContain('| Álava | 66,3 % |');
  });

  it('htmlToMarkdown omits hidden and data-md-omit elements including paragraphs and links', () => {
    const converter = makeConverter(new URL('https://electosfera.es'));
    const html = [
      '<!doctype html><html><head>',
      '<title>Referéndum | Electosfera</title>',
      '<meta name="description" content="Resultados.">',
      '<link rel="canonical" href="https://electosfera.es/2007/referendum-autonomico/andalucia/resultados/">',
      '<link rel="alternate" type="text/markdown" href="/2007/referendum-autonomico/andalucia/resultados/index.md">',
      '</head><body><main>',
      '<h1>Referéndum</h1>',
      '<p hidden>El mapa por mesa no se ha podido cargar: ves el mapa sencillo.</p>',
      '<p data-md-omit>Pulsa una provincia para ver los resultados por municipio.</p>',
      '<section data-md-omit><h2>Andalucía</h2><p>Señala o pulsa una provincia.</p></section>',
      '<p>Resumen oficial.</p>',
      '</main></body></html>',
    ].join('');

    const md = htmlToMarkdown(html, converter);
    expect(md).toContain('# Referéndum');
    expect(md).toContain('Resumen oficial.');
    expect(md).not.toContain('El mapa por mesa');
    expect(md).not.toContain('Pulsa una provincia');
    expect(md).not.toContain('Andalucía');
    expect(md).not.toContain('Señala o pulsa');
  });

  it('htmlToMarkdown converts summary tables with thead and row headers into Markdown tables', () => {
    const converter = makeConverter(new URL('https://electosfera.es'));
    const html = [
      '<!doctype html><html><head>',
      '<title>Referéndum | Electosfera</title>',
      '<meta name="description" content="Resultados.">',
      '<link rel="canonical" href="https://electosfera.es/2006/referendum-autonomico/cataluna/resultados/">',
      '<link rel="alternate" type="text/markdown" href="/2006/referendum-autonomico/cataluna/resultados/index.md">',
      '</head><body><main>',
      '<h2>Participación sobre el censo</h2>',
      '<table><thead><tr><th>Concepto</th><th>Electores</th><th>% censo</th></tr></thead>',
      '<tbody><tr><th scope="row"><i aria-hidden="true"></i>Participación</th><td>2.594.167</td><td>48,85 %</td></tr>',
      '<tr><th scope="row"><i aria-hidden="true"></i>Abstención</th><td>2.715.936</td><td>51,15 %</td></tr>',
      '<tr><th scope="row"><i aria-hidden="true"></i>SÍ sobre el censo</th><td>1.899.897</td><td>35,78 %</td></tr></tbody></table>',
      '</main></body></html>',
    ].join('');

    const md = htmlToMarkdown(html, converter);
    expect(md).not.toContain('<table');
    expect(md).toContain('| Concepto | Electores | % censo |');
    expect(md).toContain('| Participación | 2.594.167 | 48,85 % |');
    expect(md).toContain('| Abstención | 2.715.936 | 51,15 % |');
    expect(md).toContain('| SÍ sobre el censo | 1.899.897 | 35,78 % |');
  });
});
