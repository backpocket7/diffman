# Diffman

A local Flask webapp for side-by-side text diffs.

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
