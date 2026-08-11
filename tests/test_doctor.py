import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def _reload_doctor(tmp_path, monkeypatch):
    monkeypatch.setenv("DAYLOG_HOME", str(tmp_path))
    import importlib

    import daylog.config as config_module
    import daylog.doctor as doctor_module

    importlib.reload(config_module)
    importlib.reload(doctor_module)
    return doctor_module


def test_store_check_reports_missing_home(tmp_path, monkeypatch):
    doctor = _reload_doctor(tmp_path / "nope", monkeypatch)

    c = doctor.check_store()

    assert c.status == doctor.FAIL
    assert c.fix


def test_store_check_counts_day_files(tmp_path, monkeypatch):
    doctor = _reload_doctor(tmp_path, monkeypatch)
    (tmp_path / "data").mkdir(parents=True)
    (tmp_path / "data" / "2026-08-10.jsonl").write_text("")
    (tmp_path / "data" / "2026-08-11.jsonl").write_text("")

    c = doctor.check_store()

    assert c.status == doctor.OK
    assert "2 day file(s)" in c.detail


def test_github_check_fails_when_gh_missing(tmp_path, monkeypatch):
    doctor = _reload_doctor(tmp_path, monkeypatch)
    monkeypatch.setattr(doctor.shutil, "which", lambda name: None)

    c = doctor.check_github()

    assert c.status == doctor.FAIL
    assert "gh auth login" in (c.fix or "")


def test_github_check_fails_when_unauthenticated(tmp_path, monkeypatch):
    """The silent gap this whole command exists for: gh present but logged
    out means sync returns [] forever without ever erroring."""
    doctor = _reload_doctor(tmp_path, monkeypatch)
    monkeypatch.setattr(doctor.shutil, "which", lambda name: "/usr/bin/gh")
    monkeypatch.setattr(doctor, "_run", lambda *a, **k: (1, "not logged in"))

    c = doctor.check_github()

    assert c.status == doctor.FAIL
    assert "not authenticated" in c.detail


def test_github_check_warns_on_missing_scope(tmp_path, monkeypatch):
    doctor = _reload_doctor(tmp_path, monkeypatch)
    monkeypatch.setattr(doctor.shutil, "which", lambda name: "/usr/bin/gh")
    monkeypatch.setattr(
        doctor, "_run",
        lambda *a, **k: (0, "github.com\n  ✓ Logged in\n  - Token scopes: 'gist', 'repo'"),
    )

    c = doctor.check_github()

    assert c.status == doctor.WARN
    assert "read:org" in c.detail


def test_jira_script_check_skips_when_unconfigured(tmp_path, monkeypatch):
    doctor = _reload_doctor(tmp_path, monkeypatch)

    c = doctor.check_jira_script()

    assert c.status == doctor.SKIP
    assert "jira-sync.sh setup" in (c.fix or "")


def test_jira_script_check_lists_all_configured_sites(tmp_path, monkeypatch):
    doctor = _reload_doctor(tmp_path, monkeypatch)
    tmp_path.mkdir(parents=True, exist_ok=True)
    (tmp_path / "jira.conf").write_text(
        'JIRA_SITES="https://a.atlassian.net https://b.atlassian.net"\n'
        "JIRA_EMAIL=me@example.com\n"
    )
    monkeypatch.setattr(doctor.shutil, "which", lambda name: None)  # no Keychain

    c = doctor.check_jira_script()

    assert c.status == doctor.OK
    assert "2 site(s)" in c.detail
    assert "b.atlassian.net" in c.detail


def test_jira_script_check_accepts_legacy_single_site_key(tmp_path, monkeypatch):
    doctor = _reload_doctor(tmp_path, monkeypatch)
    tmp_path.mkdir(parents=True, exist_ok=True)
    (tmp_path / "jira.conf").write_text(
        "JIRA_SITE=https://only.atlassian.net\nJIRA_EMAIL=me@example.com\n"
    )
    monkeypatch.setattr(doctor.shutil, "which", lambda name: None)

    c = doctor.check_jira_script()

    assert c.status == doctor.OK
    assert "1 site(s)" in c.detail


def test_run_checks_returns_a_check_per_integration(tmp_path, monkeypatch):
    doctor = _reload_doctor(tmp_path, monkeypatch)

    checks = doctor.run_checks({})

    names = {c.name for c in checks}
    assert {"store", "github", "claude", "claude-code hook", "jira (script)"} <= names
    assert all(c.status in (doctor.OK, doctor.WARN, doctor.FAIL, doctor.SKIP) for c in checks)
