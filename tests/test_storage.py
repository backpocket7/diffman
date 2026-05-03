from diffman.storage import load_saved_diff, save_diff_config


def test_save_load_round_trip(tmp_path):
    database = tmp_path / "diffs.sqlite3"
    config = {
        "version": 1,
        "left": {"text": "a", "source": {"mode": "paste", "path": ""}},
        "right": {"text": "b", "source": {"mode": "path", "path": "/tmp/b"}},
        "options": {},
    }

    diff_id = save_diff_config(str(database), config)

    assert diff_id
    assert load_saved_diff(str(database), diff_id) == config
    assert load_saved_diff(str(database), "missing") is None

