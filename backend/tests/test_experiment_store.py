from __future__ import annotations

import pytest

from backend import experiment_store


def _isolated_store(monkeypatch, tmp_path):
    monkeypatch.setenv("SIONNA_RT_STUDIO_DATA_DIR", str(tmp_path))
    experiment_store.init_experiment_store()


def test_experiment_create_update_list_delete(monkeypatch, tmp_path):
    _isolated_store(monkeypatch, tmp_path)
    created = experiment_store.create_experiment({
        "name": "Test link solve",
        "kind": "link_solve",
        "status": "running",
        "configuration": {"freqGhz": 3.4896, "maxDepth": 3},
        "parameters": {"tx": "tx_1"},
        "results": {},
        "seed": 42,
    })
    assert created["status"] == "running"
    assert len(created["configurationFingerprint"]) == 64
    assert created["seed"] == 42

    updated = experiment_store.update_experiment(created["id"], {
        "status": "done", "durationMs": 123.4,
        "results": {"numPaths": 7, "receivedPowerDbm": -81.2},
    })
    assert updated is not None
    assert updated["status"] == "done"
    assert updated["results"]["numPaths"] == 7
    updated = experiment_store.update_experiment(created["id"], {"configurationFingerprint": "a" * 64})
    assert updated is not None and updated["configurationFingerprint"] == "a" * 64
    assert experiment_store.list_experiments()[0]["id"] == created["id"]
    assert experiment_store.delete_experiment(created["id"]) is True
    assert experiment_store.list_experiments() == []


def test_presets_are_persistent_and_names_are_unique(monkeypatch, tmp_path):
    _isolated_store(monkeypatch, tmp_path)
    preset = experiment_store.create_preset(
        "Campus n78", "Validated test configuration", {"freqGhz": 3.4896, "maxDepth": 5},
    )
    assert preset["configuration"]["maxDepth"] == 5
    assert preset["configurationFingerprint"]
    assert experiment_store.list_presets()[0]["id"] == preset["id"]
    with pytest.raises(ValueError, match="already exists"):
        experiment_store.create_preset("Campus n78", "duplicate", {"freqGhz": 3.5})
    assert experiment_store.delete_preset(preset["id"]) is True
    assert experiment_store.list_presets() == []


def test_json_payload_rejects_non_finite_values(monkeypatch, tmp_path):
    _isolated_store(monkeypatch, tmp_path)
    with pytest.raises(ValueError, match="finite JSON"):
        experiment_store.create_experiment({
            "name": "bad", "kind": "bad", "configuration": {"value": float("nan")},
        })


def test_running_experiments_are_recovered_after_backend_restart(monkeypatch, tmp_path):
    _isolated_store(monkeypatch, tmp_path)
    created = experiment_store.create_experiment({
        "name": "Interrupted run", "kind": "measurement_raytrace", "status": "running",
        "configuration": {"seed": 7}, "results": {"jobId": "mrt_test"},
    })
    experiment_store.init_experiment_store()  # simulate a new backend process opening the DB
    recovered = experiment_store.list_experiments()[0]
    assert recovered["id"] == created["id"]
    assert recovered["status"] == "error"
    assert "Backend restarted" in recovered["error"]


def test_oversized_replay_does_not_drop_experiment_record(monkeypatch, tmp_path):
    _isolated_store(monkeypatch, tmp_path)
    created = experiment_store.create_experiment({
        "name": "Large scene solve", "kind": "link_solve", "status": "done",
        "configuration": {"freqGhz": 3.5}, "results": {"pathCount": 2},
        "replay": {"endpoint": "/api/solve", "body": {"buildings": "x" * (experiment_store.MAX_JSON_BYTES + 100)}},
    })
    assert created["replay"] is None
    assert "replayUnavailableReason" in created["results"]
    assert created["results"]["pathCount"] == 2


def _synthetic_radio_map_rows(count: int) -> list[dict]:
    # Same field set as RadioMapCell; synthetic values only.
    return [{
        "x": float(i), "y": float(-i), "z": 1.5, "powerDbm": -90.123456789 - i * 1e-4,
        "isLos": None, "sinr": 12.3456789, "servingTx": i % 8, "bestSinrTx": i % 8, "bestSinrDb": 10.987654321,
        "bestPathGainTx": i % 8, "pathGainDb": -120.123456789, "effectivePathLossDb": 120.123456789,
        "competingSectorCount": 7, "interferencePowerDbm": -95.123456789, "sirDb": 5.123456789,
        "inrDb": 4.123456789, "dominanceMarginDb": 3.123456789, "topInterfererTx": (i + 1) % 8,
        "topInterfererPowerDbm": -97.123456789, "topInterferenceSharePercent": 45.123456789, "metricValue": -90.1234,
    } for i in range(count)]


def test_oversized_radio_map_rows_are_trimmed_not_rejected(monkeypatch, tmp_path):
    # Regression: a 20k-cell radio-map summary (~11 MB) used to raise and the
    # whole experiment record was lost (HTTP 400, nothing in Experiments).
    _isolated_store(monkeypatch, tmp_path)
    rows = _synthetic_radio_map_rows(20_000)
    created = experiment_store.create_experiment({
        "name": "City radio map", "kind": "radio_map", "status": "done",
        "configuration": {"gridSize": 50}, "parameters": {"transmitterCount": 8},
        "results": {"mapId": "map-1", "cellCount": 42_000, "cells": rows, "stats": {"meanVal": -90.0}},
        "replay": {"endpoint": "/api/radiomap", "body": {"buildings": ["x" * 1024] * 9000}},
    })
    results = created["results"]
    assert results["mapId"] == "map-1"
    assert results["stats"] == {"meanVal": -90.0}
    trimmed = results["storageTrimmed"]["cells"]
    assert trimmed["original"] == 20_000
    assert 0 < trimmed["stored"] < 20_000
    assert len(results["cells"]) == trimmed["stored"]
    assert results["cells"][0] == rows[0]                      # leading prefix kept verbatim
    assert results["cells"][-1] == rows[trimmed["stored"] - 1]
    assert "replayUnavailableReason" in results
    assert experiment_store.list_experiments()[0]["id"] == created["id"]


def test_small_results_are_stored_unchanged(monkeypatch, tmp_path):
    _isolated_store(monkeypatch, tmp_path)
    rows = _synthetic_radio_map_rows(100)
    created = experiment_store.create_experiment({
        "name": "Small map", "kind": "radio_map", "results": {"cells": rows},
    })
    assert created["results"]["cells"] == rows
    assert "storageTrimmed" not in created["results"]


def test_update_with_oversized_results_and_replay_keeps_the_run(monkeypatch, tmp_path):
    _isolated_store(monkeypatch, tmp_path)
    created = experiment_store.create_experiment({"name": "Map", "kind": "radio_map", "status": "running"})
    updated = experiment_store.update_experiment(created["id"], {
        "status": "done",
        "results": {"cells": _synthetic_radio_map_rows(20_000)},
        "replay": {"body": {"buildings": ["x" * 1024] * 9000}},
    })
    assert updated is not None and updated["status"] == "done"
    assert updated["results"]["storageTrimmed"]["cells"]["original"] == 20_000
    assert "replayUnavailableReason" in updated["results"]


def test_non_finite_results_are_still_rejected(monkeypatch, tmp_path):
    _isolated_store(monkeypatch, tmp_path)
    with pytest.raises(ValueError):
        experiment_store.create_experiment({"name": "Bad", "kind": "x", "results": {"value": float("nan")}})


# ── Source revision recorded with every run ─────────────────────────────────

def _set_revision(monkeypatch, commit, dirty="0"):
    from backend import source_revision
    monkeypatch.setenv("SIONNA_RT_STUDIO_GIT_COMMIT", commit)
    monkeypatch.setenv("SIONNA_RT_STUDIO_GIT_DIRTY", dirty)
    monkeypatch.setenv("SIONNA_RT_STUDIO_GIT_DESCRIBE", "v1.1.0-test")
    source_revision.current_source_revision.cache_clear()


def test_run_records_source_revision_at_creation(monkeypatch, tmp_path):
    _isolated_store(monkeypatch, tmp_path)
    _set_revision(monkeypatch, "a" * 40, dirty="1")
    created = experiment_store.create_experiment({"name": "Run", "kind": "link_solve"})
    assert created["sourceRevision"]["commit"] == "a" * 40
    assert created["sourceRevision"]["dirty"] is True
    assert created["sourceRevision"]["describe"] == "v1.1.0-test"
    assert created["sourceRevision"]["source"] == "launcher environment"

    # A later code version does not rewrite an existing run's revision.
    _set_revision(monkeypatch, "b" * 40)
    assert experiment_store.list_experiments()[0]["sourceRevision"]["commit"] == "a" * 40


def test_provenance_reports_run_revision_separately_from_export_revision(monkeypatch, tmp_path):
    from backend.research_extensions import provenance_experiment

    _isolated_store(monkeypatch, tmp_path)
    _set_revision(monkeypatch, "a" * 40)
    run = experiment_store.create_experiment({"name": "Run", "kind": "radio_map"})
    _set_revision(monkeypatch, "b" * 40)
    env = provenance_experiment(run)["environment"]
    assert env["sourceRevision"]["commit"] == "a" * 40
    assert env["exportSourceRevision"]["commit"] == "b" * 40
    assert env["sourceRevisionRecordedAtRun"] is True


def test_legacy_database_is_migrated_and_old_runs_have_unknown_revision(monkeypatch, tmp_path):
    import sqlite3

    monkeypatch.setenv("SIONNA_RT_STUDIO_DATA_DIR", str(tmp_path))
    legacy = sqlite3.connect(tmp_path / "experiments.sqlite3")
    legacy.execute(
        "CREATE TABLE experiment_runs (id TEXT PRIMARY KEY, name TEXT NOT NULL, kind TEXT NOT NULL, "
        "status TEXT NOT NULL, started_at_utc TEXT NOT NULL, completed_at_utc TEXT, duration_ms REAL, "
        "configuration_fingerprint TEXT NOT NULL, configuration_json TEXT NOT NULL, seed INTEGER, "
        "parameters_json TEXT NOT NULL, results_json TEXT NOT NULL, error TEXT, replay_json TEXT, "
        "created_at_utc TEXT NOT NULL)"
    )
    legacy.execute(
        "INSERT INTO experiment_runs VALUES ('old','Old run','link_solve','done','2026-11-01T00:00:00Z',"
        "NULL,NULL,'f','{}',NULL,'{}','{}',NULL,NULL,'2026-11-01T00:00:00Z')"
    )
    legacy.commit()
    legacy.close()

    experiment_store.init_experiment_store()
    runs = experiment_store.list_experiments()
    assert runs[0]["id"] == "old"
    assert runs[0]["sourceRevision"] is None
    _set_revision(monkeypatch, "c" * 40)
    assert experiment_store.create_experiment({"name": "New", "kind": "x"})["sourceRevision"]["commit"] == "c" * 40


def test_unknown_revision_is_none_not_guessed(monkeypatch):
    from backend import source_revision

    monkeypatch.delenv("SIONNA_RT_STUDIO_GIT_COMMIT", raising=False)
    monkeypatch.delenv("GIT_COMMIT", raising=False)
    monkeypatch.setattr(source_revision, "_git", lambda *args: None)
    source_revision.current_source_revision.cache_clear()
    assert source_revision.current_source_revision() is None
    source_revision.current_source_revision.cache_clear()
