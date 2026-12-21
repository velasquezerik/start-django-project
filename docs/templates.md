# Templates

Pages use Bootstrap 5, loaded from a CDN. HTMX is not included yet.

| File | Purpose |
| --- | --- |
| `templates/base.html` | Page shell |
| `templates/partials/navbar.html` | Navigation bar, included by `base.html` |
| `templates/partials/messages.html` | Django messages drawn as alerts, included by `index.html` and the allauth layouts |
| `templates/index.html` | Home page |
| `templates/allauth/layouts/entrance.html` | Signup, sign in and similar pages |
| `templates/allauth/layouts/manage.html` | Account pages with a side menu |
| `templates/allauth/elements/` | Buttons, forms, fields and other widgets on account pages |
| `templates/error.html` | Layout of the 403, 404 and 429 pages: code, title, explanation and a link home |
| `templates/403.html`, `404.html`, `429.html` | One line each, giving `error.html` its code, title and text |
| `templates/500.html` | Server error page. It is plain HTML on purpose: it does not extend `base.html`, so it still renders when the app is broken |

A new page extends the shell and fills the `content` block:

```django
{% extends "base.html" %}
{% block head_title %}About{% endblock %}
{% block content %}
  <div class="container py-4">...</div>
{% endblock %}
```

To change how account pages look, edit the elements or layouts. The account pages, emails and messages themselves (`account/` and `usersessions/`) come from allauth, so they are not in `templates/` and an upgrade applies on its own. To change one, copy it from `.venv/lib/python3.14/site-packages/allauth/templates/` to the same path under `templates/` and edit the copy; it then needs comparing with allauth after upgrades.

With the local and development settings you can preview the error pages at `/error/403/`, `/error/404/`, `/error/429/` and `/error/500/`.

## Small screens and dark mode

The account pages stack on small screens: the menu sits above the page as a row of pills and becomes a side menu from the `md` breakpoint up.

Pages follow the system's light or dark setting. A small script in `base.html` sets `data-bs-theme` on `<html>` before the page is drawn, and updates it if the setting changes. The navigation bar is dark in both. Use `bg-body` and the other `*-body-*` Bootstrap classes, not `bg-white`, so new pages follow the theme; a test fails if `bg-white` appears in a template. `500.html` is standalone, so it has its own `prefers-color-scheme` rule. There is no toggle yet.

## Translations

The site is in English and Spanish. `LocaleMiddleware` picks the language from the browser's `Accept-Language`, and `LANGUAGE_CODE` is used when nothing matches. allauth and Django bring their own Spanish for their pages; this project's own text is in `locale/es/LC_MESSAGES/django.po`.

- Mark text in templates with `{% load i18n %}` and `{% translate "..." %}` (or `{% blocktranslate %}` for text with variables), and in Python with `gettext_lazy`.
- `make messages` updates the `.po` files, `make compilemessages` builds the `.mo` files that Django reads. **Commit both**: the Docker image has no GNU gettext, so it cannot compile them. On macOS, `brew install gettext` provides the tools. A test fails if `django.mo` is stale or any entry is untranslated or fuzzy.
- To add a language, add it to `LANGUAGES` in `conf/settings/base.py`, run `make messages` after creating its catalog with `uv run --env-file .env python manage.py makemessages -l fr --add-location=file --ignore .venv`, translate the entries and compile.
- `500.html` is plain HTML in English only, so that it never depends on the app. Model field names and the constraint message in `apps/users/models.py` are not marked, because changing them needs a migration.
- There is no language switcher. To add one, enable `path("i18n/", include("django.conf.urls.i18n"))` in `conf/urls.py` and post to it from the navigation bar.

The layout links to `img/favicon.png`. The one in `apps/misc/static/img/` is a placeholder, so replace it with your own.
