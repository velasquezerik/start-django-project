#!/usr/bin/env python3
"""Rename a project started from this template.

    python3 scripts/rename_project.py "My Shop"
    python3 scripts/rename_project.py "My Shop" --slug my-shop --dry-run

The display name ("My Shop") goes in the page title, navigation bar, home page, admin and README
heading. The slug ("my-shop") is the package name in pyproject.toml and the prefix of the Docker
image names. It defaults to the display name in lowercase, with dashes between words.

Only the standard library is used, so it runs before dependencies are installed. It can be run
again with another name. The Python package stays `conf`, and LICENSE is not touched.
Delete `scripts/` in your project once you no longer need it.
"""
import argparse
import html
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORBIDDEN = set('{}<>%\n\r\t')


def make_slug(name):
    return re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')


def check(name, slug):
    if not name.strip():
        raise ValueError('The name is empty')
    if FORBIDDEN & set(name):
        raise ValueError('The name cannot contain any of { } < > % or tabs and line breaks')
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', slug):
        raise ValueError(f'"{slug}" is not a valid slug: use lowercase letters, digits and dashes')


def edits(name, slug):
    """Yield (file, pattern, replacement, required) for each place the name appears."""
    # Values go into regex replacement templates, where a backslash is special
    text = html.escape(name, quote=False).replace('\\', '\\\\')
    quoted = json.dumps(name, ensure_ascii=False).replace('\\', '\\\\')
    admin = json.dumps(f'{name} admin', ensure_ascii=False).replace('\\', '\\\\')
    yield 'pyproject.toml', r'(?m)^(name = )".*"$', rf'\g<1>"{slug}"', True
    yield 'pyproject.toml', r'(?m)^(description = )".*"$', rf'\g<1>{quoted}', True
    yield 'docker-compose.yml', r'(?m)^(  web:\n    image: ).+$', rf'\g<1>{slug}-web', False
    yield 'docker-compose.yml', r'(?m)^(  worker:\n    image: ).+$', rf'\g<1>{slug}-worker', False
    yield 'templates/base.html', r'(<a class="navbar-brand" href="/">)[^<]*(</a>)', rf'\g<1>{text}\g<2>', False
    yield 'templates/index.html', r'(\{% block head_title %})[^|{]*( \| Home Page)', rf'\g<1>{text}\g<2>', False
    yield 'templates/index.html', r'(<h1>)[^<]*(</h1>)', rf'\g<1>{text}\g<2>', False
    yield 'templates/index.html', r'(<p>Welcome to )[^<]*(</p>)', rf'\g<1>{text}.\g<2>', False
    for attribute in ('site_title', 'site_header', 'index_title'):
        yield 'conf/admin.py', rf'(?m)^(    {attribute} = ).*$', rf'\g<1>{admin}', False
    yield 'README.md', r'\A# .*', rf'# {text}', False


def rename(root, name, slug, dry_run=False):
    """Apply the edits under `root`. Returns the files changed and the edits that matched nothing."""
    check(name, slug)
    pending = {}
    changed, missing = [], []
    for filename, pattern, replacement, required in edits(name, slug):
        path = root / filename
        if not path.exists():
            if required:
                raise FileNotFoundError(f'{filename} not found: run this from a copy of the template')
            missing.append(filename)
            continue
        content = pending.get(path, path.read_text(encoding='utf-8'))
        new, count = re.subn(pattern, replacement, content, count=1)
        if not count:
            if required:
                raise ValueError(f'No match for {pattern!r} in {filename}')
            missing.append(f'{filename} ({pattern[:40]}...)')
            continue
        pending[path] = new
    for path, content in pending.items():
        if content != path.read_text(encoding='utf-8'):
            changed.append(str(path.relative_to(root)))
            if not dry_run:
                path.write_text(content, encoding='utf-8')
    return changed, missing


def main(argv=None):
    parser = argparse.ArgumentParser(description='Rename a project started from this template.')
    parser.add_argument('name', help='display name, for example "My Shop"')
    parser.add_argument('--slug', help='package and image prefix, for example my-shop (default: from the name)')
    parser.add_argument('--dry-run', action='store_true', help='show what would change and write nothing')
    parser.add_argument('--no-lock', action='store_true', help='do not run `uv lock` afterwards')
    args = parser.parse_args(argv)
    name = args.name.strip()
    slug = args.slug or make_slug(name)
    try:
        changed, missing = rename(ROOT, name, slug, args.dry_run)
    except (ValueError, FileNotFoundError) as error:
        sys.exit(f'Error: {error}')
    verb = 'Would change' if args.dry_run else 'Changed'
    print(f'{name!r}, slug {slug!r}')
    for filename in changed:
        print(f'  {verb}: {filename}')
    if not changed:
        print('  Nothing to change')
    for item in missing:
        print(f'  Not found, left as it is: {item}')
    if changed and not (args.dry_run or args.no_lock):
        if subprocess.run(['uv', 'lock'], cwd=ROOT).returncode:
            print('`uv lock` failed: run it yourself to update uv.lock with the new name')
    return 0


if __name__ == '__main__':
    sys.exit(main())
