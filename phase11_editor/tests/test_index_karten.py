"""Wächter für die geteilte Doku-Karte (P11 B0.1, Abnahme P11-1).

**Was sich geändert hat.** `docs/INDEX.md` stand am 2026-11-14 bei 37.956 von 37.960 B: jede neue Datei
einer laufenden Phase hätte eine Kürzung verlangt. Seit B0.1 ist die Karte **dauerhaft in zwei Dateien**
geteilt — `docs/INDEX.md` (Kopf, Root & governance, laufende Phase, Referenzmaterial, Session-Log) und
`docs/INDEX_ABGESCHLOSSEN.md` (die Abschnitte der abgeschlossenen Phasen, verbatim).

**Drei Zusicherungen** (Plan B0.1 Nr. 3):

1. `docs/INDEX.md` ist höchstens **32.960 B** groß — mindestens 8.000 B Luft unter dem Softcap von 40 KiB.
2. Jede `.md` des Repos hat **genau eine** Kartenzeile — in **einer** der beiden Karten, nie in beiden,
   nie in keiner. Die Kartenzeile ist der Aufzählungspunkt, dessen **erster** Link auf die Datei zeigt.
3. `doc_health` liest beide Karten; fehlt die zweite, gilt nur die erste.

**Die Gegenproben stehen in derselben Datei** (Rot-Probe des Plans): eine Datei in beiden Karten macht die
Prüfung rot, eine Datei in keiner ebenfalls — sonst könnte die Prüfung eine falsche Zählung beweisen.
"""
from __future__ import annotations

import importlib.util
import posixpath
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
INDEX = REPO_ROOT / "docs" / "INDEX.md"
INDEX_ZWEI = REPO_ROOT / "docs" / "INDEX_ABGESCHLOSSEN.md"
SOFTCAP_BYTES = 40 * 1024
INDEX_LIMIT_BYTES = 32_960  # 8.000 B Luft unter dem Softcap (Plan B0.1 Nr. 3)

_spec = importlib.util.spec_from_file_location("doc_health", REPO_ROOT / "scripts" / "doc_health.py")
doc_health = importlib.util.module_from_spec(_spec)
sys.modules.setdefault("doc_health", doc_health)
_spec.loader.exec_module(doc_health)

_ERSTER_LINK_RE = re.compile(r"\]\(([^)\s]+)\)")


def _eintragsziel(zeile: str) -> str | None:
    """Der Pfad (relativ zur Repo-Wurzel), auf den der **erste** Link einer Kartenzeile zeigt.

    Karten liegen in `docs/`, ihre Links sind relativ dazu (`./x.md`, `../x.md`, `./concepts/x.md`)."""
    if not zeile.startswith("- ["):
        return None
    treffer = _ERSTER_LINK_RE.search(zeile)
    if treffer is None:
        return None
    ziel = treffer.group(1).split("#", 1)[0]
    return posixpath.normpath(posixpath.join("docs", ziel))


def _zeilen_je_datei(*karten: str) -> dict[str, int]:
    """Wie viele Kartenzeilen (über alle übergebenen Karten) zeigen auf welche Datei."""
    zaehler: dict[str, int] = {}
    for text in karten:
        for zeile in text.splitlines():
            ziel = _eintragsziel(zeile)
            if ziel is not None:
                zaehler[ziel] = zaehler.get(ziel, 0) + 1
    return zaehler


def _befunde(repo_root: Path, *karten: str) -> list[str]:
    """Jede `.md` (ohne die Ausnahmen von `doc_health`) muss **genau eine** Zeile haben."""
    zaehler = _zeilen_je_datei(*karten)
    befunde = []
    for rel, _pfad in doc_health._iter_markdown(repo_root):
        rel_str = str(rel)
        if doc_health._ist_exempt(rel_str):
            continue
        n = zaehler.get(rel_str, 0)
        if n == 0:
            befunde.append(f"{rel_str}: keine Zeile in einer der beiden Karten")
        elif n > 1:
            befunde.append(f"{rel_str}: {n} Zeilen in den Karten (genau eine verlangt)")
    return befunde


def _mini_repo(tmp_path: Path, karte1: str, karte2: str | None, dateien=("a.md", "b.md")) -> Path:
    card = "---\nstatus: live\npurpose: x\nread-when: x\ndetail: L2\n---\n"
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "INDEX.md").write_text(card + karte1, encoding="utf-8")
    if karte2 is not None:
        (tmp_path / "docs" / "INDEX_ABGESCHLOSSEN.md").write_text(card + karte2, encoding="utf-8")
    for name in dateien:
        (tmp_path / name).write_text(card + "x\n", encoding="utf-8")
    return tmp_path


# ---------------------------------------------------------------- der echte Stand

def test_index_has_its_reserve():
    """P11-1: `docs/INDEX.md` ≤ 32.960 B — mindestens 8.000 B Luft unter dem Softcap."""
    size = INDEX.stat().st_size
    assert size <= INDEX_LIMIT_BYTES, (
        f"docs/INDEX.md ist {size} B (Grenze {INDEX_LIMIT_BYTES} B, Luft {SOFTCAP_BYTES - size} B) — "
        "eine abgeschlossene Phase gehört nach docs/INDEX_ABGESCHLOSSEN.md "
        "(`scripts/move_sections.py docs/INDEX.md docs/INDEX_ABGESCHLOSSEN.md \"<Überschrift>\"`)"
    )
    assert INDEX_ZWEI.stat().st_size <= SOFTCAP_BYTES, "die zweite Karte hat den Softcap von 40 KiB gerissen"


def test_every_markdown_file_has_exactly_one_line_in_one_card():
    karten = (INDEX.read_text(encoding="utf-8"), INDEX_ZWEI.read_text(encoding="utf-8"))
    assert _befunde(REPO_ROOT, *karten) == []


def test_doc_health_reads_both_cards():
    """`_read_index_lines` liefert den Text **beider** Karten — und `check_index_lines` findet damit jede Zeile."""
    text = doc_health._read_index_lines(INDEX)
    assert "## Phase 11" in text, "die erste Karte fehlt im gelesenen Text"
    assert "## Phase 10 —" in text and "abgeschlossen 2026-10-20" in text
    assert doc_health.check_index_lines(REPO_ROOT, text) == []


# ---------------------------------------------------------------- Gegenproben

def test_counter_a_file_in_both_cards_is_red(tmp_path):
    zeile_a = "- [a.md](../a.md) — 📗 x\n"
    zeile_b = "- [b.md](../b.md) — 📗 x\n"
    repo = _mini_repo(tmp_path, zeile_a + zeile_b, zeile_a)  # a.md steht in beiden
    karten = (repo / "docs" / "INDEX.md").read_text(encoding="utf-8"), \
        (repo / "docs" / "INDEX_ABGESCHLOSSEN.md").read_text(encoding="utf-8")
    befunde = [b for b in _befunde(repo, *karten) if not b.startswith("docs/")]
    assert befunde == ["a.md: 2 Zeilen in den Karten (genau eine verlangt)"]


def test_counter_a_file_in_no_card_is_red(tmp_path):
    repo = _mini_repo(tmp_path, "- [a.md](../a.md) — 📗 x\n", "")  # b.md steht in keiner
    karten = (repo / "docs" / "INDEX.md").read_text(encoding="utf-8"), \
        (repo / "docs" / "INDEX_ABGESCHLOSSEN.md").read_text(encoding="utf-8")
    befunde = [b for b in _befunde(repo, *karten) if not b.startswith("docs/")]
    assert befunde == ["b.md: keine Zeile in einer der beiden Karten"]


def test_counter_each_file_in_one_card_is_green(tmp_path):
    """Die Gegenprobe der Gegenproben: die Aufteilung a → Karte 1, b → Karte 2 meldet nichts."""
    repo = _mini_repo(tmp_path, "- [a.md](../a.md) — 📗 x\n", "- [b.md](../b.md) — 📦 x\n")
    karten = (repo / "docs" / "INDEX.md").read_text(encoding="utf-8"), \
        (repo / "docs" / "INDEX_ABGESCHLOSSEN.md").read_text(encoding="utf-8")
    assert [b for b in _befunde(repo, *karten) if not b.startswith("docs/")] == []


def test_doc_health_second_card_is_optional(tmp_path):
    """Fehlt `docs/INDEX_ABGESCHLOSSEN.md`, gilt nur die erste Karte (Wegwerf-Repos der älteren Tests)."""
    repo = _mini_repo(tmp_path, "- [a.md](../a.md) — 📗 x\n- [b.md](../b.md) — 📗 x\n", None)
    text = doc_health._read_index_lines(repo / "docs" / "INDEX.md")
    assert "a.md" in text and "INDEX_ABGESCHLOSSEN" not in text
    assert [f for f in doc_health.check_index_lines(repo, text)] == []


def test_doc_health_names_both_files_when_a_line_is_missing(tmp_path):
    """Eine Datei ohne Zeile in einer der Karten: `doc_health` meldet sie und nennt beide Karten."""
    repo = _mini_repo(tmp_path, "- [a.md](../a.md) — 📗 x\n", "")  # b.md fehlt
    text = doc_health._read_index_lines(repo / "docs" / "INDEX.md")
    findings = doc_health.check_index_lines(repo, text)
    assert any(f.startswith("b.md: keine Zeile in docs/INDEX.md") and "docs/INDEX_ABGESCHLOSSEN.md" in f
               for f in findings), findings
