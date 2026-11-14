"""Tests für die systemd-Units und `install_units.sh` (Plan §4 Step 4). Reines Textparsen für
die Unit-Datei — kein systemd nötig. `install_units.sh` läuft nur in seinem Abbruchpfad (fehlende
`local.env`), nie bis zu `systemctl`/`/etc` — die echte Installation ist Step 7, Sache des
Nikingers.

**[2026-07-29 Korrektur, P4 Step 7]:** `sharefyx-mcp.service` zog nach `phase4_auth/systemd/`
um (Plan §5 Step 7: „ERSETZT die P3-Fassung" — inhaltlich jetzt eine P4-Unit, StateDirectory +
zweites Credential). `install_units.sh` bleibt P3-Eigentum, liest aber jetzt aus zwei
Verzeichnissen; `UNIT_PATH`/`ALL_UNIT_PATHS` unten folgen dem, kein Test-Verhalten geändert,
nur der Quellpfad.

**[2026-11-14, P11 B0.3]:** die letzten Tests der Datei (`_hermetisch_installieren` und die Tests
darunter) lassen `install_units.sh` hermetisch bis zum Ende laufen — Kopie von `scripts/` und aller
drei `systemd/`-Ordner nach `tmp_path`, eigenes `local.env`, `SHAREFYX_SYSTEMD_DEST` = tmp und
`SHAREFYX_SYSTEMCTL` = Stub, der seine Argumente protokolliert. Nie `/etc`, nie echtes `systemctl`.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
UNIT_PATH = REPO_ROOT / "phase4_auth" / "systemd" / "sharefyx-mcp.service"
INSTALL_SCRIPT = REPO_ROOT / "phase3_edge" / "scripts" / "install_units.sh"
SYSTEMD_DIRS = (
    REPO_ROOT / "phase3_edge" / "systemd",
    REPO_ROOT / "phase4_auth" / "systemd",
    REPO_ROOT / "phase5_ui" / "systemd",  # P5 Step 1 (S7): sharefyx-purge.{service,timer}
)
ALL_UNIT_PATHS = sorted(
    path for d in SYSTEMD_DIRS for path in (*d.glob("*.service"), *d.glob("*.timer"))
)


def _unit_text() -> str:
    return UNIT_PATH.read_text(encoding="utf-8")


def _environment_values(text: str) -> list[str]:
    return [line.split("=", 1)[1] for line in text.splitlines() if line.startswith("Environment=")]


def test_unit_restarts_on_failure():
    text = _unit_text()
    assert "Restart=on-failure" in text
    assert "RestartSec=" in text


def test_unit_loads_credential_encrypted():
    """**[2026-08-02 Korrektur, P5 Step 0 A]:** die zweite `LoadCredentialEncrypted`-Zeile
    (`spaces:/etc/sharefyx/spaces.cred`, reine Token-Hashes aus P2/P3) ist mit dem P5-Rückbau
    entfernt (`docs/concepts/PHASE4_CLOSEOUT_HANDOVER.md` §4.5).

    **[2026-08-02 Korrektur, P5 Step 2]:** `auth-users:/etc/sharefyx/auth-users.cred` ist jetzt
    ebenfalls entfernt, nicht mehr nur `spaces:` — `serve.py` liest Nutzerakten seit dem Umstieg
    auf `UserDirectory` live aus `auth.sqlite3` (Schema 2), nicht mehr aus dem
    Credential-JSON/Keyring. Stattdessen `auth-dek:/etc/sharefyx/auth-dek.cred` — der
    AES-256-GCM-Schlüssel für die verschlüsselten TOTP-Seeds in der Datenbank (P5-J). **Achtung
    beim nächsten Live-Rollout:** dieses Credential MUSS existieren, bevor die Unit mit dieser
    Zeile neu installiert/gestartet wird — `LoadCredentialEncrypted` lässt den Dienst sonst gar
    nicht erst starten (dieselbe Falle wie `spaces.cred` in P4), siehe Runbook-Reihenfolge in
    `phase5_ui/CLAUDE.md`."""
    text = _unit_text()
    assert "LoadCredentialEncrypted=auth-dek:/etc/sharefyx/auth-dek.cred" in text
    assert "auth-users:/etc/sharefyx/auth-users.cred" not in text
    assert "spaces:/etc/sharefyx/spaces.cred" not in text


def test_unit_declares_state_directory():
    """P4 Step 7: `StateDirectory=sharefyx` liefert `$STATE_DIRECTORY` (`/var/lib/sharefyx`),
    genau das, was `authserver/config.py :: load_auth_settings()` für die Auth-SQLite liest —
    kein zusätzliches `Environment=SPACE_AUTH_DB=` nötig, systemd exportiert die Variable
    selbst."""
    text = _unit_text()
    assert "StateDirectory=sharefyx" in text
    assert "StateDirectoryMode=0700" in text


def test_unit_binds_loopback_only():
    text = _unit_text()
    assert "Environment=SPACE_HOST=127.0.0.1" in text
    assert "0.0.0.0" not in text


def test_unit_has_no_secret_shaped_value():
    """Regex-Versicherung gegen den Token-Klartext-Vorfall aus P2 (zweimal passiert): kein
    `Environment=`-Wert sieht wie ein Token/Secret aus. Platzhalter (`__REPO_ROOT__`, 13 Zeichen)
    und Pfade fallen nicht darunter, ein versehentlich eingetragenes 256-Bit-Token schon."""
    secret_shaped = re.compile(r"[A-Za-z0-9_-]{32,}")
    for value in _environment_values(_unit_text()):
        assert not secret_shaped.search(value), f"sieht wie ein Secret aus: {value!r}"


def test_unit_placeholders_are_unresolved_in_repo():
    text = _unit_text()
    for placeholder in (
        "__REPO_ROOT__", "__DATA_ROOT__", "__VENV__", "__ALLOWED_HOSTS__",
        "__AUTH_MODE__", "__PUBLIC_BASE_URL__",  # P4 Step 7
    ):
        assert placeholder in text


def test_all_units_have_no_secret_shaped_value():
    """Wie `test_unit_has_no_secret_shaped_value`, aber über **alle** Unit-Dateien in
    `phase3_edge/systemd/`, `phase4_auth/systemd/` (P4 Step 7) **und** `phase5_ui/systemd/`
    (P5 Step 1, S7-Purge-Timer) — jede neue Unit fügt sich automatisch hinzu, ohne dass diese
    Versicherung stillschweigend nur für die MCP-Unit gilt."""
    secret_shaped = re.compile(r"[A-Za-z0-9_-]{32,}")
    assert len(ALL_UNIT_PATHS) >= 5, "erwartet sharefyx-mcp + backup(.timer) + purge(.timer)"
    for path in ALL_UNIT_PATHS:
        for value in _environment_values(path.read_text(encoding="utf-8")):
            assert not secret_shaped.search(value), f"{path.name}: sieht wie ein Secret aus: {value!r}"


def test_all_units_have_no_hardcoded_machine_paths():
    """Kein `/home/savefyx`/`/home/<user>`-Pfad in einer committeten Unit — Maschinenzustand
    gehört über `local.env` eingesetzt, nicht ins Repo (Plan §5 Akzeptanzkriterium 8)."""
    for path in ALL_UNIT_PATHS:
        assert "/home/savefyx" not in path.read_text(encoding="utf-8"), path.name


def test_purge_service_is_oneshot_calling_authctl():
    """S7 (Sicherheits-Review 2026-07-29): `purge_expired()` lief bisher nur manuell über
    `authctl.py` — kein Timer, abgelaufene Zeilen verschwanden nie von selbst."""
    text = (REPO_ROOT / "phase5_ui" / "systemd" / "sharefyx-purge.service").read_text(encoding="utf-8")
    assert "Type=oneshot" in text
    assert "authctl.py purge-expired" in text
    assert "StateDirectory=sharefyx" in text
    assert "User=savefyx" in text


def test_purge_timer_runs_daily_and_persistent():
    text = (REPO_ROOT / "phase5_ui" / "systemd" / "sharefyx-purge.timer").read_text(encoding="utf-8")
    assert "OnCalendar=daily" in text
    assert "Persistent=true" in text


def test_authbackup_service_runs_as_root_and_verifies(_=None):
    """P5-R, Step 8. `User=` fehlt hier ABSICHTLICH (= root): die `auth.sqlite3` liegt im
    StateDirectory des MCP-Dienstes (0700), und `systemd-creds encrypt --with-key=host` liest
    `/var/lib/systemd/credential.secret` (0600, root). Ein `User=savefyx` würde die Unit
    still unbrauchbar machen — sie liefe, könnte aber nichts sichern."""
    text = (REPO_ROOT / "phase5_ui" / "systemd" / "sharefyx-authbackup.service").read_text(
        encoding="utf-8"
    )
    assert "Type=oneshot" in text
    assert "authbackup.sh" in text
    assert not re.search(r"^User=", text, re.MULTILINE), "läuft nicht mehr als root"
    # Der Klartext-Zwischenstand entsteht in /tmp — ohne PrivateTmp sähe ihn jeder andere Dienst.
    assert "PrivateTmp=true" in text


def test_authbackup_timer_runs_daily_and_persistent():
    text = (REPO_ROOT / "phase5_ui" / "systemd" / "sharefyx-authbackup.timer").read_text(
        encoding="utf-8"
    )
    assert "OnCalendar=daily" in text
    assert "Persistent=true" in text


def test_staging_unit_uses_separate_state_directory():
    """Eine Staging-Instanz, die sich `StateDirectory`, Port oder `DATA_ROOT` mit der
    Produktivinstanz teilt, ist keine getrennte Instanz — sie ist ein zweiter Schreiber auf
    denselben Daten."""
    text = (REPO_ROOT / "phase5_ui" / "systemd" / "sharefyx-staging.service").read_text(
        encoding="utf-8"
    )
    prod = (REPO_ROOT / "phase4_auth" / "systemd" / "sharefyx-mcp.service").read_text(
        encoding="utf-8"
    )
    assert "StateDirectory=sharefyx-staging" in text
    assert "StateDirectory=sharefyx\n" in prod and "StateDirectory=sharefyx\n" not in text
    assert "Environment=SPACE_PORT=__STAGING_PORT__" in text
    assert "Environment=SPACE_DATA_ROOT=__STAGING_DATA_ROOT__" in text
    # Produktiv-Platzhalter dürfen in dieser Unit nirgends auftauchen, sonst zeigt Staging beim
    # Einsetzen doch wieder auf die echten Daten.
    assert "__DATA_ROOT__" not in text
    assert "__PUBLIC_BASE_URL__" not in text


def test_staging_unit_is_not_funnel_exposed():
    """P5-AB: Staging ist tailnet-intern (`tailscale serve`), NIEMALS öffentlich (`funnel`).
    Zwei prüfbare Zusicherungen: die Unit ruft an keiner Stelle `tailscale funnel` auf, und sie
    bindet — wie die Produktivinstanz — nur auf die Loopback-Adresse. Die Freigabe bleibt damit
    ein bewusster, separater Handgriff und kann nicht versehentlich aus der Unit fallen."""
    text = (REPO_ROOT / "phase5_ui" / "systemd" / "sharefyx-staging.service").read_text(
        encoding="utf-8"
    )
    assert "Environment=SPACE_HOST=127.0.0.1" in text
    executable_lines = [
        line for line in text.splitlines()
        if line.startswith(("ExecStart", "ExecStartPre", "ExecStartPost", "ExecStop"))
    ]
    for line in executable_lines:
        assert "funnel" not in line, f"Staging-Unit ruft funnel auf: {line}"


def test_install_script_substitutes_the_staging_placeholders():
    """Ein Platzhalter, den `install_units.sh` nicht kennt, lässt das Skript beim nächsten Lauf
    mit „unaufgelöster Platzhalter" abbrechen — und zwar für ALLE Units, nicht nur die neue."""
    text = INSTALL_SCRIPT.read_text(encoding="utf-8")
    for placeholder in (
        "__STAGING_PORT__", "__STAGING_DATA_ROOT__", "__STAGING_BASE_URL__",
        "__STAGING_REPO_ROOT__", "__STAGING_VENV__",  # P11 B0.3
    ):
        assert placeholder in text, placeholder


def test_every_placeholder_in_every_unit_is_known_to_the_install_script():
    """Die allgemeine Fassung des Tests darüber: kein Platzhalter in irgendeiner Unit darf dem
    Installationsskript unbekannt sein. Das fängt den Fall ab, dass jemand später eine Unit mit
    einem neuen `__FOO__` hinzufügt und die `sed`-Kette dabei vergisst — der Abbruch käme sonst
    erst beim `sudo install_units.sh` auf der echten Maschine."""
    install_text = INSTALL_SCRIPT.read_text(encoding="utf-8")
    for path in ALL_UNIT_PATHS:
        for placeholder in set(re.findall(r"__[A-Z_]+__", path.read_text(encoding="utf-8"))):
            assert f"s#{placeholder}#" in install_text, f"{path.name}: {placeholder} unbekannt"


def test_install_script_reads_phase5_ui_systemd_dir():
    """Ein Timer, den `install_units.sh` nie installiert, ist totes Gewicht — die
    `SYSTEMD_SRCS`-Liste muss `phase5_ui/systemd` tatsächlich enthalten, nicht nur die Unit
    muss existieren."""
    text = INSTALL_SCRIPT.read_text(encoding="utf-8")
    assert "phase5_ui/systemd" in text


def test_install_script_refuses_without_local_env(tmp_path):
    """Kopiert `scripts/` + `systemd/` in ein Wegwerf-Verzeichnis OHNE `local.env` und ruft das
    Skript von dort auf — hermetisch, unabhängig davon, ob auf dieser Maschine zufällig ein
    echtes `phase3_edge/local.env` existiert. Der Abbruch passiert vor jedem `/etc`- oder
    `systemctl`-Zugriff — noch vor dem Zwei-Verzeichnis-Glob (P4 Step 7), `phase4_auth/systemd/`
    muss deshalb in dieser hermetischen Kopie nicht existieren, um diesen Pfad zu beweisen."""
    phase_copy = tmp_path / "phase3_edge"
    shutil.copytree(REPO_ROOT / "phase3_edge" / "scripts", phase_copy / "scripts")
    shutil.copytree(REPO_ROOT / "phase3_edge" / "systemd", phase_copy / "systemd")

    result = subprocess.run(
        ["bash", str(phase_copy / "scripts" / "install_units.sh")],
        capture_output=True,
        text=True,
    )

    assert result.returncode != 0
    assert "local.env" in result.stderr


def test_install_script_warns_when_allowed_hosts_lacks_loopback(tmp_path):
    """P4 Step 7 (2026-07-29): ohne `127.0.0.1` in `ALLOWED_HOSTS` antwortet der Dienst auf
    **jede** lokale Anfrage mit `400 Invalid host header` — das `TrustedHostMiddleware` der
    Wurzel-App bekommt genau diese Liste (`mcpserver/app.py :: create_app()`). Genau daran
    scheiterte Runbook-Schritt 4 (`oauth_smoke.py --base-url http://127.0.0.1:8765` → 4/4
    Prüfungen mit `status=400`) live beim Nikinger. **[2026-07-31, P4 Schnitt]:** ursprünglich
    stand hier „unter `AUTH_MODE=both|oauth`" — seit `TokenPathASGI`/`AuthModeASGI` entfernt sind
    (`phase4_auth/CLAUDE.md`), ist die Middleware unconditional aktiv, der Mode-Qualifier war nur
    noch für den Fixture-Wert unten (`AUTH_MODE=both`) relevant, den `install_units.sh` selbst
    unverändert nur als Platzhalterwert behandelt (kein Python-seitiges `_VALID_MODES`).

    Hermetisch wie der Test darüber: die `local.env` lässt `PUBLIC_BASE_URL` weg, damit das
    Skript nach der Warnung am Pflichtfeld-Check abbricht — die Warnung ist damit belegt, ohne
    dass das Skript je `/etc` oder `systemctl` erreicht.
    """
    phase_copy = tmp_path / "phase3_edge"
    shutil.copytree(REPO_ROOT / "phase3_edge" / "scripts", phase_copy / "scripts")
    shutil.copytree(REPO_ROOT / "phase3_edge" / "systemd", phase_copy / "systemd")
    (phase_copy / "local.env").write_text(
        "REPO_ROOT=/tmp/repo\nDATA_ROOT=/tmp/data\nVENV=/tmp/repo/.venv\n"
        "ALLOWED_HOSTS=node.tailnet.ts.net\nAUTH_MODE=both\n",
        encoding="utf-8",
    )

    result = subprocess.run(
        ["bash", str(phase_copy / "scripts" / "install_units.sh")],
        capture_output=True,
        text=True,
    )

    assert "WARNUNG" in result.stderr and "127.0.0.1" in result.stderr
    assert result.returncode != 0
    assert "PUBLIC_BASE_URL" in result.stderr


def test_install_script_stays_quiet_when_loopback_present(tmp_path):
    """Gegenprobe zum Test darüber: mit `127.0.0.1` in der Liste erscheint die Warnung nicht.
    Ohne diese Hälfte würde ein Skript, das *immer* warnt, den Test oben ebenfalls bestehen."""
    phase_copy = tmp_path / "phase3_edge"
    shutil.copytree(REPO_ROOT / "phase3_edge" / "scripts", phase_copy / "scripts")
    shutil.copytree(REPO_ROOT / "phase3_edge" / "systemd", phase_copy / "systemd")
    (phase_copy / "local.env").write_text(
        "REPO_ROOT=/tmp/repo\nDATA_ROOT=/tmp/data\nVENV=/tmp/repo/.venv\n"
        "ALLOWED_HOSTS=node.tailnet.ts.net,127.0.0.1\nAUTH_MODE=both\n",
        encoding="utf-8",
    )

    result = subprocess.run(
        ["bash", str(phase_copy / "scripts" / "install_units.sh")],
        capture_output=True,
        text=True,
    )

    assert "WARNUNG" not in result.stderr
    assert result.returncode != 0  # bricht weiterhin an PUBLIC_BASE_URL ab


def test_install_script_refuses_world_writable_env(tmp_path):
    """S8 (Sicherheits-Review 2026-07-29): `local.env` gehört `savefyx`, wird aber unter `sudo`
    als root gelesen. Vorher lief das über `source` — jede Zeile, die kein `KEY=VALUE` ist
    (Shell-Metazeichen, ein zweiter Befehl), wäre als root ausgeführt worden. Der neue Parser
    liest strikt `KEY=VALUE`, führt nie Code aus — belegt hier über eine Zeile, die unter dem
    alten `source`-Verhalten eine Datei angelegt hätte."""
    phase_copy = tmp_path / "phase3_edge"
    shutil.copytree(REPO_ROOT / "phase3_edge" / "scripts", phase_copy / "scripts")
    shutil.copytree(REPO_ROOT / "phase3_edge" / "systemd", phase_copy / "systemd")
    marker = tmp_path / "PWNED"
    (phase_copy / "local.env").write_text(
        "REPO_ROOT=/tmp/repo\nDATA_ROOT=/tmp/data\nVENV=/tmp/repo/.venv\n"
        "ALLOWED_HOSTS=node.tailnet.ts.net,127.0.0.1\nAUTH_MODE=oauth\n"
        "PUBLIC_BASE_URL=https://node.tailnet.ts.net\n"
        f"touch {marker}\n",
        encoding="utf-8",
    )

    result = subprocess.run(
        ["bash", str(phase_copy / "scripts" / "install_units.sh")],
        capture_output=True,
        text=True,
    )

    assert result.returncode != 0
    assert "KEY=VALUE" in result.stderr
    assert not marker.exists()


def test_install_script_ignores_comments_and_blank_lines(tmp_path):
    """Gegenprobe: ein `local.env` im echten `local.env.example`-Stil (Kommentarblöcke,
    Leerzeilen zwischen den sechs Werten) muss weiterhin klaglos geparst werden — sonst wäre der
    strikte Parser aus dem Test oben zu strikt für den realen Anwendungsfall."""
    phase_copy = tmp_path / "phase3_edge"
    shutil.copytree(REPO_ROOT / "phase3_edge" / "scripts", phase_copy / "scripts")
    shutil.copytree(REPO_ROOT / "phase3_edge" / "systemd", phase_copy / "systemd")
    (phase_copy / "local.env").write_text(
        "# Kommentar\n\nREPO_ROOT=/tmp/repo\n\n# noch ein Kommentar\nDATA_ROOT=/tmp/data\n"
        "VENV=/tmp/repo/.venv\nALLOWED_HOSTS=node.tailnet.ts.net,127.0.0.1\nAUTH_MODE=oauth\n\n",
        encoding="utf-8",
    )

    result = subprocess.run(
        ["bash", str(phase_copy / "scripts" / "install_units.sh")],
        capture_output=True,
        text=True,
    )

    # Kommt bis zum Pflichtfeld-Check für PUBLIC_BASE_URL durch (nicht schon an einer
    # Kommentar-/Leerzeile) — dieselbe Belegart wie die beiden Tests oben.
    assert "PUBLIC_BASE_URL ist in" in result.stderr
    assert "KEY=VALUE" not in result.stderr


# --- P11 B0.3: Staging-Platzhalter und Unit-Filter, hermetisch bis zum Ende -----------------------

_LOCAL_ENV_BASIS = (
    "REPO_ROOT=/opt/test/current\nDATA_ROOT=/tmp/test-daten\nVENV=/opt/test/current/.venv\n"
    "ALLOWED_HOSTS=127.0.0.1,node.example\nAUTH_MODE=oauth\nPUBLIC_BASE_URL=https://node.example\n"
)


def _hermetisch_installieren(tmp_path: Path, args: list[str], local_env_extra: str = ""):
    """Läuft `install_units.sh` in einer Kopie unter `tmp_path` bis zum Ende. Rückgabe:
    (Ergebnis, Zielordner, Stub-Protokoll als Liste von Zeilen). Die Umgebung ist bereinigt
    (`SHAREFYX_*`, `SFX_*`, `SPACE_*`), nur die zwei Nähte werden gesetzt."""
    repo = tmp_path / "repo"
    shutil.copytree(REPO_ROOT / "phase3_edge" / "scripts", repo / "phase3_edge" / "scripts")
    for d in SYSTEMD_DIRS:
        shutil.copytree(d, repo / d.relative_to(REPO_ROOT))
    (repo / "phase3_edge" / "local.env").write_text(_LOCAL_ENV_BASIS + local_env_extra, encoding="utf-8")
    dest = tmp_path / "etc-systemd"
    log = tmp_path / "systemctl.log"
    stub = tmp_path / "systemctl-stub.sh"
    stub.write_text(f'#!/usr/bin/env bash\necho "$*" >> "{log}"\n', encoding="utf-8")
    stub.chmod(0o755)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("SHAREFYX_", "SFX_", "SPACE_"))}
    env["SHAREFYX_SYSTEMD_DEST"] = str(dest)
    env["SHAREFYX_SYSTEMCTL"] = str(stub)
    result = subprocess.run(
        ["bash", str(repo / "phase3_edge" / "scripts" / "install_units.sh"), *args],
        capture_output=True, text=True, env=env,
    )
    calls = log.read_text(encoding="utf-8").splitlines() if log.exists() else []
    return result, dest, calls


def test_staging_unit_uses_the_staging_repo_and_venv_placeholders():
    text = (REPO_ROOT / "phase5_ui" / "systemd" / "sharefyx-staging.service").read_text(encoding="utf-8")
    assert "__REPO_ROOT__" not in text and "__VENV__" not in text
    assert "WorkingDirectory=__STAGING_REPO_ROOT__" in text
    assert "ExecStart=__STAGING_VENV__/bin/python __STAGING_REPO_ROOT__/phase2_mcp/scripts/serve.py" in text


def test_install_script_with_filter_installs_only_the_named_unit(tmp_path):
    result, dest, calls = _hermetisch_installieren(
        tmp_path, ["sharefyx-staging.service"],
        "STAGING_REPO_ROOT=/opt/test/staging\nSTAGING_VENV=/opt/test/staging/.venv\n",
    )
    assert result.returncode == 0, result.stderr
    assert sorted(p.name for p in dest.iterdir()) == ["sharefyx-staging.service"]
    assert calls == ["daemon-reload"]  # kein enable, kein start, nichts an sharefyx-mcp
    text = (dest / "sharefyx-staging.service").read_text(encoding="utf-8")
    assert "WorkingDirectory=/opt/test/staging\n" in text
    assert "ExecStart=/opt/test/staging/.venv/bin/python /opt/test/staging/phase2_mcp/scripts/serve.py" in text
    assert "Documentation=file:///opt/test/staging/phase5_ui/CLAUDE.md" in text
    assert "Environment=SPACE_DATA_ROOT=/tmp/test-daten-staging" in text  # Vorgabe wie bisher
    assert "__" not in "".join(l for l in text.splitlines() if "__" in l and not l.startswith("#"))


def test_install_script_staging_unit_defaults_to_repo_root_and_venv(tmp_path):
    """Ohne die zwei Zeilen in `local.env` rendert die Staging-Unit wie vor B0.3."""
    result, dest, _ = _hermetisch_installieren(tmp_path, ["sharefyx-staging.service"])
    assert result.returncode == 0, result.stderr
    text = (dest / "sharefyx-staging.service").read_text(encoding="utf-8")
    assert "WorkingDirectory=/opt/test/current\n" in text
    assert "ExecStart=/opt/test/current/.venv/bin/python /opt/test/current/phase2_mcp/scripts/serve.py" in text


def test_install_script_without_filter_installs_all_units_and_enables_mcp(tmp_path):
    result, dest, calls = _hermetisch_installieren(tmp_path, [])
    assert result.returncode == 0, result.stderr
    assert sorted(p.name for p in dest.iterdir()) == sorted({p.name for p in ALL_UNIT_PATHS})
    assert calls == ["daemon-reload", "enable --now sharefyx-mcp.service"]


def test_install_script_unknown_unit_aborts_before_writing_anything(tmp_path):
    result, dest, calls = _hermetisch_installieren(tmp_path, ["gibt-es-nicht.service"])
    assert result.returncode == 1
    assert "gibt-es-nicht.service" in result.stderr
    assert not dest.exists() and calls == []
