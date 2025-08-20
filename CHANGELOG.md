# Changelog

## 0.9.0-rc.1 - 2025-08-19

### Added
- Playwright UI smoke tests: `tests/ui/login.spec.ts`, `tests/ui/preferences_and_tooltips.spec.ts`.
- CI: Node toolchain + Stylelint + Playwright browsers install + UI tests execution.
- CI: switched Python tests to pytest with pip cache and upload of Playwright artifacts on failure.
- Accessibility: focus-visible styles, ARIA improvements en `templates/base.html`.
- Documentación: `documentacion/MODO_OSCURO_Y_SIDEBAR.md`.

### Changed
- Migración parcial de Font Awesome a PrimeIcons (Documentación module y base).
- `playwright.config.ts`: habilitado trace y screenshots on-failure; `GIT_SYNC_ENABLED=0` en tests.

### Pending for GA
- Completar migración a PrimeIcons en módulos restantes y remover CDN de Font Awesome global.
- Seguridad: headers, cookies, CSRF y rate limiting.
- Docker producción con Gunicorn y healthcheck.
- Linting Python (ruff/black) y ESLint/Prettier para TS/JS.
