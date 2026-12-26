# Templates

Pages use [AdminLTE](https://adminlte.io) 4.10.5 (MIT), built on Bootstrap 5. The Django admin keeps its own style. Pages also load [htmx](https://htmx.org) 2.0.11 (see [HTMX](#htmx)).

The files come from jsDelivr, with versions pinned and integrity hashes in `base.html`: AdminLTE's CSS (which includes Bootstrap's) and JavaScript, Bootstrap's JavaScript, htmx, Bootstrap Icons and the Source Sans 3 font. To upgrade one, change its version and its hash together:

```bash
curl -sS URL | openssl dgst -sha384 -binary | openssl base64 -A
```

| File | Purpose |
| --- | --- |
| `templates/base.html` | Page shell: top bar, sidebar, content and footer |
| `templates/partials/navbar.html` | Top bar, with the menu button and either the sign-in buttons or the user menu |
| `templates/partials/user_menu.html` | Dropdown with the signed-in user, account, admin (staff) and sign out |
| `templates/partials/sidebar.html` | Side menu. It marks the current page from its address, and shows staff the administration links they have permission for |
| `templates/partials/brand.html` | Logo and name, shown in the sidebar and sign-in pages |
| `templates/partials/brand_style.html` | Styles that apply `BRAND_COLOR` |
| `templates/partials/preferences.html` | Theme and language selectors, in the top bar and on the sign-in pages |
| `templates/partials/messages.html` | Django messages drawn as toasts, included by `base.html` |
| `templates/partials/confirm_dialog.html` | The confirmation dialog |
| `templates/partials/scripts.html` | JavaScript for the toasts and the dialog |
| `templates/index.html` | Home page |
| `templates/partials/htmx_example.html` | The htmx example on the home page |
| `templates/allauth/layouts/entrance.html` | Signup, sign in and similar pages: a centered card without the app shell |
| `templates/allauth/layouts/manage.html` | Account pages, inside the app shell |
| `templates/allauth/elements/` | Buttons, forms, fields and other widgets on account pages |
| `templates/error.html` | Layout of the 400, 403, 404 and 429 pages: code, title, explanation and a link home |
| `templates/400.html`, `403.html`, `403_csrf.html`, `404.html`, `429.html` | One line each, giving `error.html` its code, title and text |
| `templates/500.html` | Server error page. It is plain HTML on purpose: it does not extend `base.html`, so it still renders when the app is broken |

A new page extends the shell and fills the `content` block:

```django
{% extends "base.html" %}
{% block head_title %}About{% endblock %}
{% block content %}
  <div class="card"><div class="card-body">...</div></div>
{% endblock %}
```

To change how account pages look, edit the elements or layouts. The account pages, emails and messages themselves (`account/` and `usersessions/`) come from allauth, so they are not in `templates/` and an upgrade applies on its own. To change one, copy it from `.venv/lib/python3.14/site-packages/allauth/templates/` to the same path under `templates/` and edit the copy; it then needs comparing with allauth after upgrades.

With the local and development settings you can preview the error pages at `/error/400/`, `/error/403/`, `/error/403-csrf/`, `/error/404/`, `/error/429/` and `/error/500/`.

## HTMX

[django-htmx](https://django-htmx.readthedocs.io/) adds `request.htmx`, so a view can answer htmx with a fragment and a normal request with the whole page. `<body>` in `base.html` sets `hx-headers` with the CSRF token, so htmx can send `POST` and other unsafe requests from any page. If you replace the `body` block, the attribute stays, as it is on the tag around the block.

The home page has one example: a form in `templates/partials/htmx_example.html` posts to `apps.misc.views.greeting`, which returns only the `greeting` [template partial](https://docs.djangoproject.com/en/6.1/ref/templates/language/#template-partials). To remove it, delete that template, its `include` in `index.html`, the view, its URL in `conf/urls.py` and its tests in `apps/misc/tests/test_htmx.py`, keeping the first test there.

htmx comes from jsDelivr like the other files, not from django-htmx's `{% htmx_script %}`, which needs static files (STOR-5). By default htmx does not swap in the body of 4xx and 5xx responses.

## Brand

The name, logo, favicon and main color come from the `BRAND_*` settings (see [Configuration](configuration.md#brand)). Templates read them as `brand.name`, `brand.logo` and `brand.favicon`.

Put a logo or favicon in `apps/misc/static/img/` and name it `img/<file>`. Like other local static files, they are not served in production yet (STOR-5 in the [roadmap](roadmap.md)).

`BRAND_COLOR` picks black or white text on buttons for you. It is also used for links, so a very light color is hard to read as text on a light background. The Django admin and `500.html` keep their own colors.

## Small screens and dark mode

The sidebar is hidden on small screens, below the `lg` breakpoint, and the button in the top bar opens it.

Pages follow the system's light or dark setting. A small script in `base.html` sets `data-bs-theme` on `<html>` before the page is drawn, and AdminLTE's color mode updates it if the setting changes. The sidebar is dark in both. Use `bg-body` and the other `*-body-*` Bootstrap classes, not `bg-white`, so new pages follow the theme; a test fails if `bg-white` appears in a template. `500.html` is standalone, so it has its own `prefers-color-scheme` rule. The selector in the top bar can force light or dark instead; the choice is kept in the browser's `localStorage`.

## Messages and confirmations

Django messages appear as toasts in the bottom corner. Success and information close after a few seconds; warnings and errors stay until closed. Messages added during an htmx request show on the next full page.

To ask before an action, add `data-confirm` to a form, a submit button or a link. With htmx, use its own `hx-confirm`:

```django
<form method="post" action="..." data-confirm="{% translate 'Delete this item?' %}">
<button hx-delete="..." hx-confirm="{% translate 'Delete this item?' %}">
```

This only asks in the browser: the view still has to check the method and permissions. Without JavaScript the action runs without asking.

## Translations

The site is in English and Spanish. `LocaleMiddleware` picks the language from the browser's `Accept-Language`, and `LANGUAGE_CODE` is used when nothing matches. allauth and Django bring their own Spanish for their pages; this project's own text is in `locale/es/LC_MESSAGES/django.po`.

- Mark text in templates with `{% load i18n %}` and `{% translate "..." %}` (or `{% blocktranslate %}` for text with variables), and in Python with `gettext_lazy`.
- `make messages` updates the `.po` files, `make compilemessages` builds the `.mo` files that Django reads. **Commit both**: the Docker image has no GNU gettext, so it cannot compile them. On macOS, `brew install gettext` provides the tools. A test fails if `django.mo` is stale or any entry is untranslated or fuzzy.
- To add a language, add it to `LANGUAGES` in `conf/settings/base.py`, run `make messages` after creating its catalog with `uv run --env-file .env python manage.py makemessages -l fr --add-location=file --ignore .venv`, translate the entries and compile.
- `500.html` is plain HTML in English only, so that it never depends on the app. Model field names and the constraint message in `apps/users/models.py` are not marked, because changing them needs a migration.
- The selector in the top bar posts to Django's `set_language` view, which keeps the choice in a cookie that wins over the browser's language.

The default favicon is `img/favicon.png`. The one in `apps/misc/static/img/` is a placeholder, so replace it with your own.
