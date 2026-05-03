# Diffman

A local Flask webapp for side-by-side text diffs.

## Features

- Paste text directly into the left and right editors.
- Import text from absolute local source paths.
- Render side-by-side diffs with delete, insert, and substitution highlighting.
- Save a reproducible diff snapshot and reopen it from a short local URL.

## Screenshots

### Editor and diff view

![Diffman editor and side-by-side diff](docs/screenshots/diffman-main.png)

### Saved diff link

![Diffman saved diff page](docs/screenshots/diffman-saved.png)

## Development

```sh
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/flask --app diffman.app run --host 127.0.0.1 --port 5000
```

Run tests:

```sh
.venv/bin/pytest
```

## License

MIT
