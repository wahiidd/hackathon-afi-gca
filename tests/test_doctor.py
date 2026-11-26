"""`cli doctor` flags a wrong folder layout, and `run-static` stops instead of loading on top of it."""
from pipelines import cli, doctor


def test_doctor_flags_missing_folders(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(doctor, "AFI_SOURCE_DIR", tmp_path / "Agentic hackathon")
    monkeypatch.setattr(doctor, "RESOURCES_DIR", tmp_path / "resources")
    errors = doctor.doctor()
    out = capsys.readouterr().out
    assert errors >= 2
    assert "AFI data folder not found" in out and "OCR cache not found" in out
    assert "fix:" in out


def test_run_static_stops_when_doctor_fails(monkeypatch):
    ran = []
    monkeypatch.setattr(doctor, "doctor", lambda: 1)
    monkeypatch.setattr(cli, "run", lambda s, *a, **k: ran.append(s) or {"status": "success"})
    assert cli.main(["run-static"]) == 1
    assert ran == []


def test_run_static_stops_at_first_failed_source(monkeypatch):
    ran = []
    monkeypatch.setattr(doctor, "doctor", lambda: 0)
    monkeypatch.setattr(cli, "run", lambda s, *a, **k: ran.append(s) or
                        {"status": "failed" if s == "zone_specs" else "success"})
    assert cli.main(["run-static"]) == 1
    assert ran[-1] == "zone_specs" and "chunks" not in ran
