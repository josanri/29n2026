# Compilación y despliegue

## Compilación para producción

La compilación genera `dist/`, incluyendo `sitemap-index.xml`, `sitemap-0.xml`, `robots.txt`, URL canónicas y etiquetas Open Graph. Todas se construyen a partir de la variable de entorno `SITE_URL`:

```sh
SITE_URL=https://electosfera.es npm run build
```

Sin `SITE_URL`, las URL apuntan por defecto a `http://localhost:4321`.

No definas `BASE_PATH` para el despliegue multi-elección en raíz: cada elección ya vive en su propia ruta (`src/pages/<año>/<tipo>/`).

## Cloudflare Workers

El proyecto se despliega como sitio estático con Cloudflare Workers (`wrangler.jsonc`):

- **Activos estáticos**: Cloudflare sirve `dist/` desde la raíz del dominio, junto con `public/_headers` y `public/_redirects`.
- **Variable de compilación**: configurar `SITE_URL` con el dominio público (por ejemplo `https://electosfera.es`).
- **Worker (`worker/index.ts`)**: se ejecuta cuando no existe un archivo estático para la ruta solicitada (y antes de los activos en las tarjetas OG configuradas en `run_worker_first`):
  - Genera tarjetas Open Graph dinámicas (`/og/tarjetas/…`) y sirve variantes cuadradas para WhatsApp.
  - Renderiza páginas HTML y Markdown de medidas individuales (`/<elección>/partidos/<partido>/medidas/<n>/`) y municipios (`/<año>/municipales/<municipio>/`).
  - Redirige rutas antiguas de partidos (`/2026/generales/<partido>/`) a `/2026/generales/partidos/<partido>/`.

Durante el desarrollo local con `npm run dev`, la integración `workerRoutesDev` de `astro.config.mjs` replica las rutas dinámicas de medidas, municipios y redirecciones antiguas del Worker.

## Dominio canónico y redirecciones

Para evitar contenido duplicado en buscadores:

- Define un único dominio principal en `SITE_URL` (en producción, `https://electosfera.es`).
- Redirige variantes secundarias (`www` u otros dominios) al dominio principal con código `301` preservando ruta y parámetros de consulta.
- Activa HTTPS obligatorio en el proveedor de DNS/CDN.
- Si existe un despliegue heredado en GitHub Pages, `.github/workflows/deploy.yml` publica `github-pages/redirect.html` como `index.html` y `404.html` (con `noindex` y enlace canónico al dominio principal) para redirigir enlaces antiguos sin competir en buscadores.
