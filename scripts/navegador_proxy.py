"""Proxy local para leer la API oficial de resultados a través de un navegador de verdad.

La noche del 29N la web del Ministerio puso un desafío del cortafuegos de AWS (`x-amzn-waf-action: challenge`, HTTP 202
sin cuerpo) que solo pasa un navegador. Este proxy abre la web oficial en Chromium (Playwright), espera a que el
navegador pase el desafío y responde cada GET local con un `fetch()` hecho dentro de esa página, con su testigo.

Uso:
  python scripts/navegador_proxy.py [--puerto 8787] [--ver]     (--ver abre la ventana del navegador)
  npm run resultados:oficial -- --base http://127.0.0.1:8787 --concurrencia 4
Las peticiones van de una en una por el navegador: el proxy no multiplica la carga sobre la web oficial.
"""
import json
import sys
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

from playwright.sync_api import sync_playwright

BASE = 'https://resultados.29neleccionesgenerales.es'
PRUEBA = '/backend-difu/web/getConfig'
PUERTO = int(sys.argv[sys.argv.index('--puerto') + 1]) if '--puerto' in sys.argv else 8787

LEER = """async (path) => {
  const r = await fetch(path, { headers: { Accept: 'application/json, text/plain, */*' }, cache: 'no-store' });
  return { status: r.status, waf: r.headers.get('x-amzn-waf-action'), body: await r.text() };
}"""


def abrir(pagina):
    """Carga la web oficial hasta que la API responde con datos (el navegador ha pasado el desafío)."""
    for intento in range(1, 7):
        pagina.goto(BASE + '/', wait_until='domcontentloaded', timeout=60_000)
        for _ in range(30):
            try:
                r = pagina.evaluate(LEER, PRUEBA)
                if r['status'] == 200 and r['body']:
                    print(f"{time.strftime('%H:%M:%S')} · navegador listo (intento {intento})", flush=True)
                    return
            except Exception:
                pass  # la página se recarga sola al pasar el desafío
            time.sleep(1)
    raise SystemExit('El navegador no pasa el desafío de la web oficial. Prueba con --ver.')


def main():
    with sync_playwright() as p:
        navegador = p.chromium.launch(headless='--ver' not in sys.argv)
        contexto = navegador.new_context(locale='es-ES', user_agent=None)
        pagina = contexto.new_page()
        abrir(pagina)

        class Manejador(BaseHTTPRequestHandler):
            def do_GET(self):
                for intento in range(2):
                    try:
                        r = pagina.evaluate(LEER, self.path)
                    except Exception as error:
                        r = {'status': 599, 'waf': None, 'body': str(error)}
                    if r['status'] == 200 and r['body']:
                        break
                    if r['waf'] or r['status'] in (202, 403, 599):
                        print(f"{time.strftime('%H:%M:%S')} · {r['status']} {self.path}: vuelvo a pasar el desafío", flush=True)
                        abrir(pagina)
                        continue
                    break
                cuerpo = r['body'].encode('utf-8')
                self.send_response(r['status'] if r['status'] < 599 else 502)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.send_header('Content-Length', str(len(cuerpo)))
                self.end_headers()
                self.wfile.write(cuerpo)

            def log_message(self, formato, *args):
                pass

        print(f'Proxy en http://127.0.0.1:{PUERTO} -> {BASE}', flush=True)
        # Un solo hilo (Playwright no admite varios), con una cola larga: el script de captura abre muchas conexiones a la vez.
        HTTPServer.request_queue_size = 256
        HTTPServer(('127.0.0.1', PUERTO), Manejador).serve_forever()


if __name__ == '__main__':
    main()
