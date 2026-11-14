"""Tests für `phase11_editor/scripts/probe_instanz_kopie.sh` (P11 B0.3).

Alles hermetisch in `tmp_path`; nie der echte `DATA_ROOT`. Die Umgebung wird bereinigt
(`SHAREFYX_*`, `SFX_*`, `SPACE_*`), damit ein geerbter Wert den Test nicht umlenken kann.
Drei Abbruchfälle (Rot-Probe des Plans): gleiche Pfade, Ziel ohne `-staging`, Quelle fehlt.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "phase11_editor" / "scripts" / "probe_instanz_kopie.sh"


def _env(src: Path | str, dst: Path | str) -> dict[str, str]:
    env = {
        k: v for k, v in os.environ.items()
        if not k.startswith(("SHAREFYX_", "SFX_", "SPACE_"))
    }
    env["SHAREFYX_DATA_ROOT"] = str(src)
    env["SHAREFYX_STAGING_DATA_ROOT"] = str(dst)
    return env


def _run(src, dst):
    return subprocess.run(["bash", str(SCRIPT)], capture_output=True, text=True, env=_env(src, dst))


def _snapshot(root: Path) -> dict[str, str]:
    return {
        str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(root.rglob("*")) if p.is_file()
    }


def _saat(root: Path) -> None:
    (root / "alpha").mkdir(parents=True)
    (root / "alpha" / "eins.md").write_text("---\nid: 1\n---\nEins\n", encoding="utf-8")
    (root / "alpha" / "zwei.md").write_text("Zwei\n", encoding="utf-8")
    (root / "beta").mkdir()
    (root / "beta" / "drei.md").write_text("Drei\n", encoding="utf-8")
    (root / "beta" / "bild.png").write_bytes(b"\x89PNG\x00\x01")
    (root / ".index.sqlite3").write_bytes(b"index-quelle")
    (root / ".index.sqlite3-wal").write_bytes(b"wal-quelle")


def test_kopiert_und_meldet_eine_json_zeile(tmp_path):
    src, dst = tmp_path / "daten", tmp_path / "daten-staging"
    _saat(src)
    r = _run(src, dst)
    assert r.returncode == 0, r.stderr
    zeilen = r.stdout.strip().splitlines()
    assert len(zeilen) == 1
    antwort = json.loads(zeilen[0])
    assert antwort["source_md"] == 3 and antwort["target_md"] == 3
    assert (dst / "alpha" / "eins.md").read_text(encoding="utf-8") == "---\nid: 1\n---\nEins\n"
    assert (dst / "beta" / "bild.png").read_bytes() == b"\x89PNG\x00\x01"


def test_quelle_bleibt_byte_gleich(tmp_path):
    src, dst = tmp_path / "daten", tmp_path / "daten-staging"
    _saat(src)
    vorher = _snapshot(src)
    assert _run(src, dst).returncode == 0
    assert _snapshot(src) == vorher


def test_index_wird_nie_kopiert_und_alter_index_im_ziel_ist_weg(tmp_path):
    src, dst = tmp_path / "daten", tmp_path / "daten-staging"
    _saat(src)
    dst.mkdir()
    (dst / ".index.sqlite3").write_bytes(b"alter-index-der-kopie")
    (dst / ".index.sqlite3-shm").write_bytes(b"alt")
    (dst / "verwaist.md").write_text("fehlt in der Quelle\n", encoding="utf-8")
    assert _run(src, dst).returncode == 0
    assert not list(dst.glob(".index.sqlite3*"))
    assert not (dst / "verwaist.md").exists()  # --delete: Ziel = Spiegel der Quelle


def test_abbruch_gleiche_pfade(tmp_path):
    src = tmp_path / "daten-staging"  # endet sogar auf -staging: nur die Gleichheit darf zählen
    _saat(src)
    vorher = _snapshot(src)
    r = _run(src, str(src) + "/")  # abschließender Schrägstrich ändert nichts
    assert r.returncode == 1 and "dasselbe Verzeichnis" in r.stderr
    assert _snapshot(src) == vorher


def test_abbruch_gleiche_pfade_ueber_symlink(tmp_path):
    src = tmp_path / "daten-staging"
    _saat(src)
    link = tmp_path / "link-staging"
    link.symlink_to(src)
    vorher = _snapshot(src)
    r = _run(src, link)
    assert r.returncode == 1 and "dasselbe Verzeichnis" in r.stderr
    assert _snapshot(src) == vorher


def test_abbruch_ziel_ohne_staging_suffix(tmp_path):
    src, dst = tmp_path / "daten", tmp_path / "andere-daten"
    _saat(src)
    r = _run(src, dst)
    assert r.returncode == 1 and "-staging" in r.stderr
    assert not dst.exists()


def test_abbruch_quelle_fehlt(tmp_path):
    src, dst = tmp_path / "gibt-es-nicht", tmp_path / "daten-staging"
    r = _run(src, dst)
    assert r.returncode == 1 and "fehlt" in r.stderr
    assert not dst.exists()


def test_abbruch_ohne_umgebungsvariablen(tmp_path):
    env = _env(tmp_path, tmp_path)
    del env["SHAREFYX_STAGING_DATA_ROOT"]
    r = subprocess.run(["bash", str(SCRIPT)], capture_output=True, text=True, env=env)
    assert r.returncode != 0 and "SHAREFYX_STAGING_DATA_ROOT" in r.stderr
