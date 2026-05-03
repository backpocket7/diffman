from diffman.app import create_app


def make_app(tmp_path):
    return create_app(
        {
            "TESTING": True,
            "DATABASE": str(tmp_path / "diffs.sqlite3"),
            "MAX_IMPORT_BYTES": 100,
        }
    )


def test_index_loads(tmp_path):
    client = make_app(tmp_path).test_client()

    response = client.get("/")

    assert response.status_code == 200
    assert b"Diffman" in response.data


def test_diff_endpoint_returns_rendered_html(tmp_path):
    client = make_app(tmp_path).test_client()

    response = client.post("/api/diff", json={"left_text": "a", "right_text": "b"})

    assert response.status_code == 200
    data = response.get_json()
    assert data["stats"]["substituted"] == 1
    assert "diff-replace" in data["html"]


def test_import_endpoint_reads_absolute_path(tmp_path):
    source = tmp_path / "left.txt"
    source.write_text("loaded", encoding="utf-8")
    client = make_app(tmp_path).test_client()

    response = client.post("/api/import", json={"side": "left", "path": str(source)})

    assert response.status_code == 200
    assert response.get_json()["text"] == "loaded"


def test_import_endpoint_reports_errors(tmp_path):
    client = make_app(tmp_path).test_client()

    response = client.post("/api/import", json={"side": "left", "path": "relative"})

    assert response.status_code == 400
    assert response.get_json()["ok"] is False


def test_save_then_load_saved_diff(tmp_path):
    client = make_app(tmp_path).test_client()
    payload = {
        "left": {"text": "one", "source": {"mode": "paste", "path": ""}},
        "right": {"text": "two", "source": {"mode": "paste", "path": ""}},
        "options": {},
    }

    save_response = client.post("/api/save", json=payload)
    saved = save_response.get_json()
    load_response = client.get(saved["url"])

    assert save_response.status_code == 200
    assert load_response.status_code == 200
    assert b"diff-replace" in load_response.data
    assert b'class="home-link" href="/"' in load_response.data
