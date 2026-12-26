# Configuration

Settings are in `conf/settings/` and are read from environment variables with [django-environ](https://django-environ.readthedocs.io/).

## Settings modules

`DJANGO_SETTINGS_MODULE` selects one:

| Module | For | Differences from `base.py` |
| --- | --- | --- |
| `conf.settings.local` | Your machine | Emails printed, django-extensions, error page previews, built-in secret key |
| `conf.settings.development` | A shared development server | `production`, plus django-extensions and error page previews |
| `conf.settings.test` | pytest, which selects it itself | Built-in secret key |
| `conf.settings.production` | Real users. **The default** | Requires `SECRET_KEY`, `ALLOWED_HOSTS` and `DATABASE_URL`, and uses HTTPS |

`base.py` holds everything shared and is not selected directly. Each behaviour has its own variable, and a module only changes its default, so you can turn any of them on or off without changing modules. Put a value that changes between deploys in a variable, not in a module. A `qa` or staging server uses `production`, with `ENV=qa`.

## Where variables come from

The settings file does not read `.env` itself:

- The `make` targets that run Django load `.env` (`make test` does not).
- Docker Compose loads `.env` in development and `.env.production` in production. The variables set in the Compose file win over both.
- A bare `uv run python manage.py ...` sees only your shell. Add `--env-file .env` after `uv run` to load the file.

Start them from `.env.example` and `.env.production.example`. The copies are ignored by Git. Booleans accept `on` and `off`; lists are comma-separated.

## Django

| Name | Default | Description |
| --- | --- | --- |
| `DJANGO_SETTINGS_MODULE` | `conf.settings.production` | See [Settings modules](#settings-modules) |
| `ENV` | the module's name | A label for the deploy, such as `qa`, sent to Sentry. It changes no behaviour |
| `DEBUG` | `off` | Django debug mode |
| `WEB_CONCURRENCY` | `1` | Number of Gunicorn workers. Gunicorn reads it itself, and does not start if it is set but empty |
| `PORT` | `8000` | Port the web server listens on, read by Gunicorn, `make runserver` and Compose, which publishes the same one |
| `ERROR_PAGE_PREVIEWS` | `on` in `local` and `development`, otherwise `off` | Show the error pages at `/error/<code>/` |
| `USE_DJANGO_EXTENSIONS` | `on` in `local` and `development`, otherwise `off` | Add django-extensions' commands, such as `shell_plus`. It is a development dependency, so the production image cannot turn it on |
| `SECRET_KEY` | insecure value in `local` and `test` | Signing key. **Required in `development` and `production`** |
| `ALLOWED_HOSTS` | empty | Host names the site may serve. **Required in `development` and `production`** |
| `CSRF_TRUSTED_ORIGINS` | empty | Origins trusted for form posts, with scheme |
| `DATABASE_URL` | `sqlite:///db.sqlite3` in `local` and `test` | See [Database](database.md). **Required in `development` and `production`** |
| `LANGUAGE_CODE` | `en-us` | Language used when the browser's does not match `LANGUAGES` (English and Spanish). See [Translations](templates.md#translations) |
| `TIMEZONE` | `UTC` | Time zone name, such as `America/Santiago` |
| `USE_I18N` | `on` | Translations |
| `USE_TZ` | `on` | Time zone aware dates |
| `DEFAULT_FROM_EMAIL` | `no-reply@example.com` | Sender address |
| `EMAIL_BACKEND` | `apps.misc.email.EmailBackend` with the local settings, otherwise SMTP | Backend used in `MAILERS` |
| `EMAIL_HOST` / `EMAIL_PORT` | `localhost` / `25` | SMTP server |
| `EMAIL_HOST_USER` / `EMAIL_HOST_PASSWORD` | empty | SMTP credentials |
| `EMAIL_USE_TLS` | `off` | Use STARTTLS, usually on port 587 |
| `LOGIN_URL` | `/accounts/login/` | Where to send users who must sign in |
| `LOGIN_REDIRECT_URL` | `/` | Where to go after signing in |

### Brand

A brand belongs to the project rather than to a deploy, so set its defaults in `conf/settings/base.py`. The variables override them.

| Name | Default | Description |
| --- | --- | --- |
| `BRAND_NAME` | `Start Django` | Name in the sidebar, sign-in pages, footer, home page and admin. Set by `make rename` |
| `BRAND_LOGO` | empty | Static file, such as `img/logo.png`, or URL of a logo shown next to the name |
| `BRAND_FAVICON` | `img/favicon.png` | Static file or URL of the favicon |
| `BRAND_COLOR` | empty (AdminLTE's blue) | Main color as `#rrggbb`: buttons, links, focus, checked boxes and the current menu item. In `.env`, keep it in quotes |

### HTTPS

The defaults below are those of the `production` and `development` settings. With `local`, all of them are off unless set, and `test` ignores them.

| Name | Default | Description |
| --- | --- | --- |
| `SECURE_SSL_REDIRECT` | `on` | Redirect HTTP to HTTPS |
| `SESSION_COOKIE_SECURE` / `CSRF_COOKIE_SECURE` | `on` | Send these cookies only over HTTPS |
| `SECURE_HSTS_SECONDS` | `3600` | How long browsers insist on HTTPS. Raise it, for example to `31536000`, once HTTPS works |
| `SECURE_HSTS_INCLUDE_SUBDOMAINS` | `off` | Apply HSTS to all subdomains |
| `SECURE_HSTS_PRELOAD` | `off` | Allow the domain in browser preload lists |
| `USE_X_FORWARDED_PROTO` | `off` | Trust the proxy's `X-Forwarded-Proto` header |

If a proxy or load balancer handles HTTPS and forwards plain HTTP, set `USE_X_FORWARDED_PROTO=on`, or every request is redirected forever. Do so only if the proxy always sets or removes that header, because clients can send it too.

### Email

With the local settings, messages are printed in the server output, as plain text with links unbroken. Other modules send them through SMTP, using the `EMAIL_*` variables above. These are environment variables that fill `MAILERS`, not Django settings.

If `EMAIL_BACKEND` is set, it wins over the default of the settings module. With SMTP and no server listening, pages that send email fail with "connection refused".

## Cache

| Name | Default | Description |
| --- | --- | --- |
| `CACHE_URL` | `locmemcache://` | Django's cache, such as `redis://localhost:6379/2`. Compose sets it |

The default keeps the cache in the memory of each process. allauth counts sign-ins and other requests there to limit them, so with several Gunicorn workers or servers each one counts on its own. Point them all at one Redis, with a database number that Celery does not use.

With Redis set and not reachable, the pages that use the cache, such as signing in, fail with an error. The [health checks](deployment.md#health-checks) do not check it.

## Celery

| Name | Default | Description |
| --- | --- | --- |
| `CELERY_BROKER_URL` | `redis://cache` | `cache` is the Redis host name inside Docker |
| `CELERY_TASK_ALWAYS_EAGER` | `off` | Run tasks immediately, in the calling process |
| `CELERY_RESULT_BACKEND` | unset | Where [return values](celery.md#results) are kept, such as `redis://cache/1`. Compose sets it |
| `CELERY_WORKER_CONCURRENCY` | the number of CPUs | Processes of each Celery worker. Celery reads it itself; `-c` on the command line wins |
| `CELERY_WORKER_SOFT_SHUTDOWN_TIMEOUT` | `20` | Seconds a stopped worker gives running tasks before returning them to the queue. See [Interrupted tasks](celery.md#interrupted-tasks) |
| `CELERY_TASK_SOFT_TIME_LIMIT` | `300` | Seconds before a task gets `SoftTimeLimitExceeded` |
| `CELERY_TASK_TIME_LIMIT` | `360` | Seconds before a task is killed |

## Files

| Name | Default | Description |
| --- | --- | --- |
| `STATIC_URL` / `STATIC_ROOT` | `/static/` / `staticfiles/` | Address of static files, and where `collectstatic` puts them |
| `MEDIA_URL` / `MEDIA_ROOT` | `/media/` / `media/` | Uploaded files |
| `STATIC_MANIFEST` | `on` in `production` and `development`, otherwise `off` | With `local` storage, compress static files and put a hash in their names. Needs `collectstatic` |
| `STORAGE_BACKEND` | `local` | Where static and uploaded files are kept: `local`, `s3` (Amazon S3) or `gcs` (Google Cloud Storage) |
| `AWS_STORAGE_BUCKET_NAME` | none | Private bucket for uploads, required with `s3` |
| `AWS_STATIC_BUCKET_NAME` | none | Public bucket for static files, required with `s3` |
| `AWS_STATIC_CUSTOM_DOMAIN` | unset | Domain serving the static bucket, such as a CDN |
| `AWS_S3_REGION_NAME` | unset | Region of the bucket |
| `AWS_S3_ENDPOINT_URL` | unset | Address of an S3-compatible service |
| `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` | unset | Credentials. Without them, boto3 uses the server's role |
| `GS_BUCKET_NAME` | none | Private bucket for uploads, required with `gcs` |
| `GS_STATIC_BUCKET_NAME` | none | Public bucket for static files, required with `gcs` |
| `GOOGLE_APPLICATION_CREDENTIALS` | unset | Path of a service account key file. Without it, the server's identity is used |
| `GS_IAM_SIGN_BLOB` | `off` | Sign upload links through Google's API, needed without a key file |
| `GS_SA_EMAIL` | unset | Service account that signs, if not the credentials' own |

## Logging and Sentry

| Name | Default | Description |
| --- | --- | --- |
| `LOG_TO_FILE` | `off` | Also write the logs to a file |
| `LOGS_ROOT` | `logs/` | Folder for `django.log`, used with `LOG_TO_FILE` |
| `USE_SENTRY` | `off` | Send errors to Sentry |
| `SENTRY_DSN` | none | Required when `USE_SENTRY` is on |
| `SENTRY_RELEASE` | none | Version of the code |
| `SENTRY_SAMPLE_RATE` | `1.0` | Share of errors sent, from 0 to 1 |
| `SENTRY_TRACES_SAMPLE_RATE` | unset | Share of requests and tasks traced; unset turns tracing off |
| `SENTRY_SEND_PII` | `off` | Send [personal data](logging-and-sentry.md#personal-data) |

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
| `ALLAUTH_TRUSTED_PROXY_COUNT` | `0` | Proxies in front of the site, see [Behind a proxy](#behind-a-proxy) |
| `ADMIN_LOGIN_USING_ALLAUTH` | `on` | Use the allauth login for the admin |
| `USERSESSIONS_TRACK_ACTIVITY` | `on` | Keep each session's last activity updated |

`SITE_ID` is fixed at `1` in the settings.

### Behind a proxy

allauth limits sign-ins and other requests by the visitor's IP address. Behind a proxy or load balancer, the address of the connection is the proxy's, so all visitors share one limit. Set `ALLAUTH_TRUSTED_PROXY_COUNT` to the number of proxies the request passes through, such as `1` for the setup in [Deployment](deployment.md#docker-compose-on-one-server) or `2` with a CDN in front of it. allauth then reads the address from `X-Forwarded-For`.

Each of those proxies must set that header or append to it, and visitors must not be able to reach the site around them: otherwise they can send any address and avoid the limits. A count higher than the number of addresses in the header makes those pages fail with an error.
