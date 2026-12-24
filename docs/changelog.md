# Changelog

## Pending

## 2026-12-24 · feat/brand-settings

- Add `BRAND_NAME`, `BRAND_LOGO`, `BRAND_FAVICON` and `BRAND_COLOR`, so each project can set its brand in one place. The default name is now "Start Django" everywhere, including the admin, and `make rename` changes it in `conf/settings/base.py` (UI-10).

## 2026-12-24 · feat/adminlte-ui

- Restyle the pages with AdminLTE 4.10.5, loaded from jsDelivr with integrity hashes: an app shell with a top bar and sidebar, a centered card for the sign-in pages, AdminLTE's color mode and a matching `500.html`. The account menu moves into the sidebar, and `make rename` now edits `templates/partials/brand.html` (UI-9).

## 2026-12-24 · docs/roadmap-visual-style

- Add UI-9 to the roadmap: improve the visual style using AdminLTE 4.10.5 as the base for all HTML.
- Add UI-10 to UI-14 to the roadmap: configurable brand, theme and language selectors, user and side menus, and toasts with a confirmation dialog.

## 2026-12-21 · feat/templates-ui

- Make the account menu stack above the page on small screens, and add a dark mode that follows the system (`data-bs-theme` set from `prefers-color-scheme`), replacing `bg-white` with `bg-body` (UI-7).
- Add `LocaleMiddleware` and `LOCALE_PATHS`, mark the text of the templates and the admin fieldsets for translation, add the Spanish catalog (`locale/es`, `.po` and `.mo`), the `make messages` and `make compilemessages` targets, and tests (UI-8). The home page text no longer includes the project name, so `make rename` edits only the title and heading.
- Move the navigation bar and the messages loop into `templates/partials/navbar.html` and `templates/partials/messages.html`, replacing three copies of the loop (UI-5). `make rename` now edits the brand in the navbar partial.
- Rewrite the error pages: `error.html` shows the code, a title, an explanation and a link home for 403, 404 and 429, which are one-line wrappers; `500.html` is standalone HTML that does not extend `base.html`; remove `error_base.html` (UI-6).
- Delete the 77 files in `templates/account/` and `templates/usersessions/` that were byte-for-byte copies of allauth's own (38 of them HTML), so `templates/` holds only real customizations and allauth upgrades apply on their own (UI-4).

## 2026-12-21 · fix/require-database-url

- Make the `production` and `development` settings require `DATABASE_URL`, so they no longer fall back to a SQLite file inside the container, with tests and documentation (FAC-10).
- Re-check the twelve-factor audit in `docs/roadmap.md` against the code: add `FAC-10` (production requires `DATABASE_URL`), note the logging start-up failure under `PROD-5` and unpinned images under `PROD-1` and `PROD-2`, and update the status of factors IV, V, VI, X and XI.

## 2026-12-21 · feat/rename-project

- Add `scripts/rename_project.py` and `make rename NAME="..."` to rename a project started from the template, with tests and documentation (DX-6).

## 2026-12-21 · chore/ci-and-cleanup

- Add GitHub Actions CI (`.github/workflows/ci.yml`): flake8 and isort, pytest, migration check and Docker build (DX-1).
- Remove the unused `django-imagekit`, `django-webpack-loader`, `pillow` and `django-debug-toolbar` dependencies (DX-4).
- Remove the obsolete `default_app_config`, the empty `models.py`, `views.py` and `admin.py` of `apps.misc`, and fix the help text of `test_celery` and a typo in `task_dummy` (DX-5).
