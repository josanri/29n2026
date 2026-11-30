# Reglas para agentes

Reglas de Electosfera que un agente (Claude, Codex u otro) tiene que seguir al cambiar el código.

## Interfaz

### Flechas

- No escribas una flecha como carácter (→ ← ↑ ↓) en un texto de la interfaz, ni en el marcado ni en un script que escribe texto.
- Usa el icono del sitio, que tiene el mismo trazo que los demás iconos: `<Icon name="arrow-right" inline />` (o `arrow-left`, `arrow-down`), de `src/components/ui/Icon.astro`.
- Si un script cambia el texto de un enlace con flecha, el icono va en el marcado y el script cambia solo el texto de un `<span>`.
- Un comentario sí puede nombrar los caracteres.
- Lo comprueba `src/lib/no-text-arrows.test.ts`.
