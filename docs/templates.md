# Templates

Pages use Bootstrap 5, loaded from a CDN. HTMX is not included yet.

| File | Purpose |
| --- | --- |
| `templates/base.html` | Page shell and navigation bar |
| `templates/index.html` | Home page |
| `templates/allauth/layouts/entrance.html` | Signup, sign in and similar pages |
| `templates/allauth/layouts/manage.html` | Account pages with a side menu |
| `templates/allauth/elements/` | Buttons, forms, fields and other widgets on account pages |
| `templates/403.html`, `404.html`, `429.html`, `500.html` | Error pages |

A new page extends the shell and fills the `content` block:

```django
{% extends "base.html" %}
{% block head_title %}About{% endblock %}
{% block content %}
  <div class="container py-4">...</div>
{% endblock %}
```

To change how account pages look, edit the elements or layouts. Some files in `templates/account/` and `templates/usersessions/` are unmodified copies of allauth's own, so compare them with allauth after upgrading it.

With the local and development settings you can preview the error pages at `/error/403/`, `/error/404/`, `/error/429/` and `/error/500/`.

The layout links to `img/favicon.png`. The one in `apps/misc/static/img/` is a placeholder, so replace it with your own.
