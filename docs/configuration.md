# Configuration

All settings are in `conf/settings.py` and are read from environment variables with [django-environ](https://django-environ.readthedocs.io/).

## Where variables come from

The settings file does not read `.env` itself:

- The `make` targets that run Django load `.env` (`make test` does not).
- Docker Compose loads `.env`, then `.env.docker`, which wins.
- A bare `uv run python manage.py ...` sees only your shell. Add `--env-file .env` after `uv run` to load the file.

Both files are ignored by Git. Booleans accept `on` and `off`; lists are comma-separated.

## Django

| Name | Default | Description |
| --- | --- | --- |
| `ENV` | `prod` | `dev`, `test`, `qa` or `prod`. `dev` adds django-extensions and the error page previews. `qa` and `prod` are deployed environments, with stricter defaults |
| `DEBUG` | `off` | Django debug mode |
| `SECRET_KEY` | insecure value in `dev` and `test` | Signing key. **Required in `qa` and `prod`** |
| `ALLOWED_HOSTS` | empty | Host names the site may serve. **Required in `qa` and `prod`** |
| `CSRF_TRUSTED_ORIGINS` | empty | Origins trusted for form posts, with scheme |
| `DATABASE_URL` | `sqlite:///db.sqlite3` | See [Database](database.md) |
| `DEFAULT_AUTO_FIELD` | `django.db.models.BigAutoField` | Primary key type |
| `LANGUAGE_CODE` | `en-us` | Default language |
| `TIMEZONE` | `UTC` | Time zone name, such as `America/Santiago` |
| `USE_I18N` | `on` | Translations |
| `USE_TZ` | `on` | Time zone aware dates |
| `DEFAULT_FROM_EMAIL` | `no-reply@example.com` | Sender address |
| `EMAIL_BACKEND` | `apps.misc.email.EmailBackend` when `ENV=dev`, otherwise SMTP | Backend used in `MAILERS` |
| `EMAIL_HOST` / `EMAIL_PORT` | `localhost` / `25` | SMTP server |
| `EMAIL_HOST_USER` / `EMAIL_HOST_PASSWORD` | empty | SMTP credentials |
| `EMAIL_USE_TLS` | `off` | Use STARTTLS, usually on port 587 |
| `LOGIN_URL` | `/accounts/login/` | Where to send users who must sign in |
| `LOGIN_REDIRECT_URL` | `/` | Where to go after signing in |
| `ROOT_URLCONF` | `conf.urls` | URL module |
| `WSGI_APPLICATION` | `conf.wsgi.application` | WSGI application |

### HTTPS

| Name | Default in `qa` and `prod` | Description |
| --- | --- | --- |
| `SECURE_SSL_REDIRECT` | `on` | Redirect HTTP to HTTPS |
| `SESSION_COOKIE_SECURE` / `CSRF_COOKIE_SECURE` | `on` | Send these cookies only over HTTPS |
| `SECURE_HSTS_SECONDS` | `3600` | How long browsers insist on HTTPS. Raise it, for example to `31536000`, once HTTPS works |
| `SECURE_HSTS_INCLUDE_SUBDOMAINS` | `off` | Apply HSTS to all subdomains |
| `SECURE_HSTS_PRELOAD` | `off` | Allow the domain in browser preload lists |
| `USE_X_FORWARDED_PROTO` | `off` | Trust the proxy's `X-Forwarded-Proto` header |

In `dev` and `test` all of these are off (`SECURE_HSTS_SECONDS` is `0`).

If a proxy or load balancer handles HTTPS and forwards plain HTTP, set `USE_X_FORWARDED_PROTO=on`, or every request is redirected forever. Do so only if the proxy always sets or removes that header, because clients can send it too.

### Email

With `ENV=dev`, messages are printed in the server output, as plain text with links unbroken. Other environments send them through SMTP, using the `EMAIL_*` variables above. These are environment variables that fill `MAILERS`, not Django settings.

If `EMAIL_BACKEND` is set, it wins over the default for the environment. With SMTP and no server listening, pages that send email fail with "connection refused".

## Celery

| Name | Default | Description |
| --- | --- | --- |
| `CELERY_BROKER_URL` | `redis://cache` | `cache` is the Redis host name inside Docker |
| `CELERY_TASK_ALWAYS_EAGER` | `off` | Run tasks immediately, in the calling process |

## Files

| Name | Default | Description |
| --- | --- | --- |
| `STATIC_URL` / `STATIC_ROOT` | `/static/` / `static/` | Static files |
| `MEDIA_URL` / `MEDIA_ROOT` | `/media/` / `media/` | Uploaded files |
| `USE_STORAGE` | `off` | Use Google Cloud Storage |
| `GS_BUCKET_NAME` | placeholder | Bucket name |

## Logging and Sentry

| Name | Default | Description |
| --- | --- | --- |
| `LOGS_ROOT` | `logs/` | Folder for `django.log` |
| `USE_SENTRY` | `off` | Send errors to Sentry |
| `SENTRY_DSN` | none | Required when `USE_SENTRY` is on |

## Accounts (django-allauth)

| Name | Default | Description |
| --- | --- | --- |
| `ACCOUNT_LOGIN_METHODS` | `email` | What users sign in with. The user model has no username |
| `ACCOUNT_SIGNUP_FIELDS` | `email*,password1*,password2*` | Signup form fields; `*` marks required ones |
| `ACCOUNT_EMAIL_VERIFICATION` | `mandatory` | `mandatory`, `optional` or `none` |
| `ACCOUNT_CHANGE_EMAIL` | `on` | One address per user, replaced once the new one is verified |
| `ACCOUNT_UNIQUE_EMAIL` | `on` | One account per address |
| `ACCOUNT_EMAIL_NOTIFICATIONS` | `on` | Email users about security changes |
| `ACCOUNT_LOGOUT_ON_GET` | `off` | Sign out without a confirmation page. Leave off, so other sites cannot sign users out |
| `ACCOUNT_LOGOUT_ON_PASSWORD_CHANGE` | `on` | Sign out after a password change |
| `ACCOUNT_USER_MODEL_USERNAME_FIELD` | none | Username field of the user model |
| `ADMIN_LOGIN_USING_ALLAUTH` | `on` | Use the allauth login for the admin |
| `USERSESSIONS_TRACK_ACTIVITY` | `on` | Keep each session's last activity updated |

`SITE_ID` is fixed at `1` in the settings file.
