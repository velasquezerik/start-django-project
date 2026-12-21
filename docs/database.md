# Database

The database is set with one variable, `DATABASE_URL`.

## SQLite

Used by the `local` and `test` settings when `DATABASE_URL` is not set. The file is `db.sqlite3` in the folder you run commands from. It is suitable for trying the template out. The `development` and `production` settings refuse to start without `DATABASE_URL`, because a SQLite file inside a container is lost with it. Use a `sqlite:///` URL there only if you mean to.

## PostgreSQL

Django 6.1 needs PostgreSQL 15 or newer. The driver (psycopg 3) is already installed. Create a database, then set:

```text
DATABASE_URL=postgres://<user>:<password>@<host>:5432/<database>
```

Percent-encode special characters in the password (`@` becomes `%40`).

For Docker, see [Docker](docker.md).

## Other databases

django-environ also understands [other URL schemes](https://django-environ.readthedocs.io/en/latest/types.html), such as MySQL. You would need to add the driver with `uv add`, and these are not tested with this template.

## Migrations

```bash
make makemigrations
make migrate
```
