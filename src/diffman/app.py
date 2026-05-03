from __future__ import annotations

from pathlib import Path
from typing import Any

from flask import Flask, abort, jsonify, render_template, request, url_for

from .diff import build_diff
from .sources import SourceReadError, read_source_path
from .storage import init_db, load_saved_diff, save_diff_config


def create_app(test_config: dict[str, Any] | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        DATABASE=str(Path(app.instance_path) / "diffman.sqlite3"),
        MAX_IMPORT_BYTES=2 * 1024 * 1024,
    )
    if test_config:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    init_db(app.config["DATABASE"])

    @app.get("/")
    def index():
        return render_template(
            "index.html",
            left_text="",
            right_text="",
            left_source={"mode": "paste", "path": ""},
            right_source={"mode": "paste", "path": ""},
            diff=None,
            saved_url="",
        )

    @app.post("/api/import")
    def import_source():
        data = request.get_json(silent=True) or {}
        path = str(data.get("path") or "")
        try:
            result = read_source_path(path, app.config["MAX_IMPORT_BYTES"])
        except SourceReadError as exc:
            return jsonify({"ok": False, "error": str(exc)}), 400

        return jsonify(
            {
                "ok": True,
                "text": result.text,
                "path": result.path,
                "bytes": result.byte_count,
                "replacement_characters": result.replacement_characters,
            }
        )

    @app.post("/api/diff")
    def api_diff():
        data = request.get_json(silent=True) or {}
        left_text = str(data.get("left_text") or "")
        right_text = str(data.get("right_text") or "")
        diff_result = build_diff(left_text, right_text)
        html = render_template("_diff.html", diff=diff_result)
        return jsonify({"html": html, "stats": diff_result.stats})

    @app.post("/api/save")
    def api_save():
        data = request.get_json(silent=True) or {}
        config = _normalize_save_config(data)
        diff_id = save_diff_config(app.config["DATABASE"], config)
        return jsonify(
            {
                "id": diff_id,
                "url": url_for("view_saved_diff", diff_id=diff_id),
            }
        )

    @app.get("/diff/<diff_id>")
    def view_saved_diff(diff_id: str):
        config = load_saved_diff(app.config["DATABASE"], diff_id)
        if config is None:
            abort(404)

        left = config["left"]
        right = config["right"]
        diff_result = build_diff(left["text"], right["text"])
        return render_template(
            "index.html",
            left_text=left["text"],
            right_text=right["text"],
            left_source=left["source"],
            right_source=right["source"],
            diff=diff_result,
            saved_url=url_for("view_saved_diff", diff_id=diff_id),
        )

    return app


def _normalize_save_config(data: dict[str, Any]) -> dict[str, Any]:
    left = _normalize_side(data.get("left"))
    right = _normalize_side(data.get("right"))
    return {
        "version": 1,
        "left": left,
        "right": right,
        "options": data.get("options") if isinstance(data.get("options"), dict) else {},
    }


def _normalize_side(raw: Any) -> dict[str, Any]:
    side = raw if isinstance(raw, dict) else {}
    source = side.get("source") if isinstance(side.get("source"), dict) else {}
    mode = source.get("mode") if source.get("mode") in {"paste", "path"} else "paste"
    return {
        "text": str(side.get("text") or ""),
        "source": {
            "mode": mode,
            "path": str(source.get("path") or ""),
        },
    }


def main() -> None:
    app = create_app()
    app.run(host="127.0.0.1", port=5000, debug=True)


if __name__ == "__main__":
    main()

