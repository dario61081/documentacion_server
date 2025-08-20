# Guía de Modo Oscuro y Sidebar

Esta guía documenta cómo funciona el modo oscuro y el sidebar de la aplicación, incluyendo variables CSS, JavaScript, accesibilidad, buenas prácticas y cómo manejar iconos.

## Visión general
- El tema (light/dark) se aplica en `document.documentElement` vía el atributo `data-theme`.
- El estado colapsado del sidebar se maneja con la clase `sidebar-collapsed` en `<body>`.
- Las preferencias de usuario (tema y sidebar) se persisten cliente (localStorage) y servidor (endpoints en `auth_controller`).
- Los tooltips del sidebar se activan automáticamente cuando el sidebar está colapsado y se desactivan en expandido.

## Variables y estilos CSS
Archivo: `static/css/fiori.css`

- Tema por atributo: `:root[data-theme='dark'] { ... }` para overrides de dark mode.
- Variables útiles:
  - `--icon-size`: tamaño base para iconos en sidebar.
  - `--sidebar-icon-gap`: separación entre icono y texto.
- Accesibilidad de foco:
  - Reglas globales `:focus-visible` para `.btn`, `.nav-link`, `.dropdown-item`, `a`, `.form-control`, etc.
- Contraste dark mode mejorado para enlaces, badges, alerts, tablas y controles.

## Estructura relevante en la plantilla base
Archivo: `templates/base.html`

- Botones y selectores clave:
  - Toggle de tema: `.theme-toggle`
  - Colapso de sidebar (desktop): `#sidebarCollapseBtn`
  - Toggle móvil del sidebar: `#sidebarToggle`
  - Contenedor del sidebar: `.fiori-sidebar`
- Iconos: se usan PrimeIcons (`<i class="pi pi-...">`). Font Awesome quedó deshabilitable por bloque.

### Bloque para deshabilitar Font Awesome
Para vistas que no requieran Font Awesome, se puede deshabilitar así:

```jinja
{% extends "base.html" %}
{% block icon_fonts %}{% endblock %}
```

> Nota: El proyecto está migrando a PrimeIcons. Remover el CDN global de FA cuando ya no queden usos `fa-` en otros módulos.

## Lógica JavaScript
Archivo: `templates/base.html` (al final del `<body>`)

- Aplicación inicial del tema respetando `localStorage` o `prefers-color-scheme`.
- Funciones:
  - `setTheme(theme)`: aplica y persiste el tema, y hace POST a `/auth/api/preferences`.
  - `toggleTheme()`: alterna entre `dark`/`light`.
  - `updateThemeToggleIcons()`: sincroniza íconos del botón con el tema actual.
- Sidebar (desktop):
  - Lee `localStorage['sidebar-collapsed']`.
  - Alterna clase `sidebar-collapsed` en `<body>`.
  - Tooltips: inicializa/dispone `bootstrap.Tooltip` en `.fiori-sidebar .nav-link` y avatar en `.sidebar-footer` según colapsado/expandido.

## Persistencia y APIs
Archivo: `controllers/auth_controller.py`

- GET `/auth/api/preferences` → retorna `theme_preference` y `sidebar_collapsed` del usuario autenticado.
- POST `/auth/api/preferences` → actualiza parcial: `{ theme_preference: 'light'|'dark', sidebar_collapsed: true|false }`.

Ejemplo POST desde el cliente (simplificado):
```js
fetch('/auth/api/preferences', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ theme_preference: 'dark' })
});
```

## Accesibilidad (A11y)
- Sidebar `nav` con `role="navigation"` y `aria-label="Sidebar principal"`.
- Botón de menú de usuario convertido a `<button>` con `aria-haspopup`, `aria-expanded`, `aria-controls` y `aria-labelledby` en el menú.
- `alt` descriptivo en avatares.
- `:focus-visible` aplicado globalmente para indicadores de foco claros.
- Tooltips sólo en colapsado para evitar ruido sensorial al navegar.

## Buenas prácticas
- Usar PrimeIcons (`pi`) en lugar de Font Awesome (`fa-`).
- Mantener JavaScript al final del `<body>`; usar el bloque `scripts` para JS por vista.
- Evitar estilos inline; centralizar en `static/css/fiori.css`.
- Respetar `prefers-reduced-motion` si se añaden animaciones.
- Probar accesibilidad: foco visible, `aria-*` coherentes, contraste suficiente en dark mode.

## Testing
- UI smoke tests con Playwright:
  - `tests/ui/login.spec.ts`: render de `/auth/login`.
  - `tests/ui/preferences_and_tooltips.spec.ts`: login, toggle de tema, colapso/expansión y tooltips.
- CI (`.gitea/workflows/run-tests-and-pr.yml`): instala navegadores y ejecuta los smoke tests automáticamente en PRs.

## Migración de iconos
- Preferir `<i class="pi pi-...">`.
- Para vistas que aún necesiten FA temporalmente, dejar el bloque `{% block icon_fonts %}` sin override.
- Cuando no se requiera FA, override vacío para no cargar el CDN.

---

Última actualización: 19-08-2025
