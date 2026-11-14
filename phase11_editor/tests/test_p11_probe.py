"""Phase 11, B1.0: der **Beleg** der Writer-Probe (`phase11_editor/probes/p11_writer_probe.py`).

Die Probe startet eine Wegwerf-Instanz und zwei Browser (rund zwei Minuten je Lauf) und laeuft deshalb nicht
in der Suite. Dieser Waechter prueft die Belegdateien und den Korpus im Repo, ohne Browser (Muster
`phase10_5_finishing/tests/test_ed41_probe.py`):

- die Basislinie ist in **beiden** Browsern genau so rot/gruen, wie `p11_writer_spec.ZELLEN` es erwartet,
  mit 0 Abweichungen und ohne Seitenfehler;
- jeder Gegenlauf dreht gegenueber der Basislinie **genau** seine Zellen um (`kippt_genau`);
- jeder Gegenlauf-Anker steht genau einmal (Soll-Schluessel in `SOLL`, Static-Anker in den heutigen Dateien);
- Korpus auf der Platte = Woerterbuch = Manifest; die Notiz traegt die Konstrukte, die der Plan verlangt;
- kein Geheimnis im Beleg.

Laeuft die Probe nach einem spaeteren Schritt neu, drehen sich Zellen absichtlich um: dann wird `STAND`/
`BELEG_JE_STAND` in der Spec **bewusst** erweitert, nie dieser Waechter gelockert.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
PROBES = REPO_ROOT / "phase11_editor" / "probes"
STATIC = REPO_ROOT / "phase5_ui" / "webui" / "static"
sys.path.insert(0, str(PROBES))
import p11_writer_spec as spec  # noqa: E402

BROWSER = ("chromium", "firefox")
BELEG = PROBES / spec.BELEG_JE_STAND[spec.STAND]

#: Zellen, die der Plan beim Namen nennt (Block 1, B1.1-B1.12): sie muessen in der Spec stehen.
PLAN_ZELLEN = [
    "schrift", "marker_eingeklappt", "kante", "gleichtext", "klick30", "doppelklick", "dreifachklick", "ziehen",
    "grenzen", "undo20", "tastenkosten", "kaestchen", "listenpunkt", "ebenen", "tabelle_breite", "ladeansicht",
    "rail_fest", "flaechen", "listenkopf", "liste_enter", "liste_leer_beendet", "liste_tab", "taste_rueck_marker",
    "taste_tab_leerzeichen", "taste_strg_b", "raster_waehlen", "raster_pfeile", "raster_tippen_ersetzt",
    "raster_f2_quelltext", "raster_enter_tab", "raster_esc", "raster_entf", "raster_undo", "raster_pipe",
    "raster_rueckfall", "raster_raus_rein", "raster_link_klick", "bytes_zelle", "raster_op_ein_undo",
    "raster_ablage_kopie", "raster_ablage_tsv", "raster_ablage_html_nur_text", "raster_ablage_zu_breit",
    "suche_findet_1500", "suche_alle_ein_undo", "suche_esc_laesst_editor_offen", "suche_treffer_aufgedeckt",
]
#: Basislinie laut Plan B1.0 Nr. 4 (gruen erwartet); alles andere ist rot erwartet.
PLAN_GRUEN = {"klick30", "doppelklick", "dreifachklick", "ziehen", "grenzen", "undo20", "tastenkosten", "kaestchen",
              "tabelle_breite"}


def _laden(pfad: Path) -> dict:
    assert pfad.exists(), "Beleg fehlt: %s" % pfad.name
    return json.loads(pfad.read_text(encoding="utf-8"))


def _gegenlauf(name: str) -> Path:
    return PROBES / ("p11_writer_probe_gegenlauf_%s.json" % name)


# -- Spec ------------------------------------------------------------------------------------------------

def test_the_spec_names_every_cell_the_plan_names():
    fehlt = [n for n in PLAN_ZELLEN if n not in spec.ZELLEN]
    assert not fehlt, fehlt


def test_the_spec_baseline_is_the_plans_baseline():
    gruen = {n for n, z in spec.ZELLEN.items() if z["basis"]}
    assert gruen == PLAN_GRUEN


def test_every_cell_carries_its_sharpening_step_and_acceptance_row():
    for n, z in spec.ZELLEN.items():
        assert re.fullmatch(r"B1\.\d+", z["geschaerft_in"]), n
        assert re.fullmatch(r"P11-\d+", z["abnahme"]), n
        assert z["grund"], n
    for n in ("raster_waehlen", "raster_op_zeile_ein", "raster_ablage_tsv", "suche_findet_1500"):
        assert spec.ZELLEN[n]["vorhandensein"], n


# -- Basislinie ------------------------------------------------------------------------------------------

def test_the_baseline_was_measured_in_both_browsers_without_a_counter_run():
    beleg = _laden(BELEG)
    assert beleg["gegenlauf"] is None
    assert set(beleg["browser"]) == set(BROWSER)
    assert beleg["fixtures"] == len(spec.NEUE_FIXTURES) >= 4


@pytest.mark.parametrize("browser", BROWSER)
def test_the_baseline_is_red_exactly_where_the_spec_expects_it(browser):
    roh = _laden(BELEG)["browser"][browser]
    assert list(roh["zellen"]) == list(spec.ZELLEN), "Zellnamen weichen von der Spec ab"
    abweichend = {n: v for n, v in roh["zellen"].items() if v != spec.ERWARTET_BASIS[n]}
    assert not abweichend, "Zellen weichen von der Basislinie ab: %s" % abweichend
    assert roh["abweichungen"] == []
    assert not roh["seitenfehler"], roh["seitenfehler"]
    assert not roh["dialoge_nativ"], roh["dialoge_nativ"]
    assert roh["rot"] == [n for n in spec.ZELLEN if not spec.ERWARTET_BASIS[n]]


@pytest.mark.parametrize("browser", BROWSER)
def test_the_click_measurement_is_the_two_condition_one(browser):
    roh = _laden(BELEG)["browser"][browser]["roh"]["klick30"]
    assert roh["ziele"] >= spec.SOLL["klick30"]["min_ziele"]
    # beide Bedingungen: Hit-Test des Browsers UND getipptes Zeichen
    assert roh["treffer_hit"] == roh["treffer_getippt"] == roh["treffer_beide"] == roh["ziele"]
    assert roh["methode"] in ("caretRangeFromPoint", "caretPositionFromPoint")
    assert roh["seite_gescrollt"] is False


@pytest.mark.parametrize("browser", BROWSER)
def test_the_key_cost_was_measured_on_the_big_note(browser):
    t = _laden(BELEG)["browser"][browser]["roh"]["tastenkosten"]
    assert t["n"] == 60 and t["text_wie_vorher"] is True
    assert 0 < t["median"] <= spec.SOLL["tastenkosten"]["median_ms"]


@pytest.mark.parametrize("browser", BROWSER)
def test_the_traps_of_the_cells_are_checked_by_the_probe(browser):
    """Die Zellen `rail_fest` und `tabelle_breite` sind zahnlos, wenn nichts ueberlaeuft (Plan B1.1/B1.2)."""
    roh = _laden(BELEG)["browser"][browser]["roh"]
    assert max(roh["rail"]["ueberlauf"].values()) > 0 and roh["rail"]["hoehe"] == 620
    assert any(h["scroll"] > h["client"] for h in roh["tabelle_breite"]["huellen"])
    assert roh["ladeansicht"]["bei100"]["alter_text"] and not roh["ladeansicht"]["bei100"]["laedt"]


# -- Gegenlaeufe -----------------------------------------------------------------------------------------

@pytest.mark.parametrize("name", sorted(spec.GEGENLAEUFE))
def test_every_counter_run_flips_exactly_its_cells_in_both_browsers(name):
    beleg = _laden(_gegenlauf(name))
    assert beleg["gegenlauf"] == name and beleg["referenz"] == BELEG.name
    assert beleg["kippt_soll"] == sorted(spec.GEGENLAEUFE[name]["kippt"])
    assert beleg["kippt_genau"] is True
    for browser in BROWSER:
        assert beleg["browser"][browser]["gekippt"] == beleg["kippt_soll"], browser
        assert not beleg["browser"][browser]["seitenfehler"]


#: [2026-11-14, Orchestrierung nach B1.1] Ein Gegenlauf-Beleg trägt nur den Beweis (`zellen`, `gekippt`,
#: `kippt_genau`), keine Rohdaten: B1.14 verlangt einen Gegenlauf je Zelle — mit `roh` (≈ 19 KB je Browser)
#: wären das ≈ 3 MB JSON im Repo. Die Rohdaten schreibt die Probe nach /tmp.
GEGENLAUF_BELEG_MAX = 16 * 1024


@pytest.mark.parametrize("name", sorted(spec.GEGENLAEUFE))
def test_counter_run_evidence_carries_no_raw_data(name):
    pfad = _gegenlauf(name)
    beleg = _laden(pfad)
    for browser, eintrag in beleg["browser"].items():
        assert "roh" not in eintrag, "%s: %s trägt Rohdaten" % (pfad.name, browser)
    assert pfad.stat().st_size <= GEGENLAUF_BELEG_MAX, "%s: %d B" % (pfad.name, pfad.stat().st_size)


@pytest.mark.parametrize("name", sorted(spec.GEGENLAEUFE))
def test_every_counter_run_anchor_exists_exactly_once_today(name):
    gl = spec.GEGENLAEUFE[name]
    for zelle, werte in gl.get("soll", {}).items():
        assert zelle in spec.SOLL, zelle
        for schluessel, wert in werte.items():
            assert schluessel in spec.SOLL[zelle], schluessel
            assert wert != spec.SOLL[zelle][schluessel], "ein Gegenlauf mit unveraendertem Soll beisst nicht"
    for rel, patches in gl.get("static", {}).items():
        text = (STATIC / rel).read_text(encoding="utf-8")
        for alt, _neu in patches:
            assert text.count(alt) == 1, "%s: %r" % (rel, alt[:60])
    for fix, patches in gl.get("fixture", {}).items():
        for alt, _neu in patches:
            assert spec.NEUE_FIXTURES[fix].count(alt) == 1, "%s: %r" % (fix, alt[:60])
    for zelle in gl["kippt"]:
        assert zelle in spec.ZELLEN


def test_the_wrong_target_is_a_copy_not_the_spec():
    kopie = spec.soll_fuer_lauf("soll_falsch")
    assert kopie["kaestchen"]["aufgaben"] == 4 and spec.SOLL["kaestchen"]["aufgaben"] == 3
    assert spec.soll_fuer_lauf(None) == spec.SOLL


def test_the_probe_reuses_the_static_switch_word_for_word():
    probe = (PROBES / "p11_writer_probe.py").read_text(encoding="utf-8")
    alt = (REPO_ROOT / "phase10_5_finishing" / "probes" / "p105_ed41_darstellung_probe.py").read_text(encoding="utf-8")
    weiche = re.search(r"^WEICHE = '''.*?^'''", alt, re.S | re.M).group(0)
    assert weiche in probe


# -- Korpus ----------------------------------------------------------------------------------------------

def test_the_corpus_on_disk_equals_the_dictionary_and_the_manifest():
    manifest = json.loads(spec.MANIFEST.read_text(encoding="utf-8"))["dateien"]
    assert set(manifest) == {n + ".txt" for n in spec.NEUE_FIXTURES}
    for name, text in spec.NEUE_FIXTURES.items():
        roh = spec.fixture_datei(name).read_bytes()
        assert roh == text.encode("utf-8"), name
        assert hashlib.sha256(roh).hexdigest() == manifest[name + ".txt"]["sha256"]
    assert spec.manifest_soll()["dateien"] == manifest
    assert len(spec.fixtures_von_platte()) == len(spec.NEUE_FIXTURES)
    assert not list(spec.FIXTURE_DIR.glob("*.md")), "keine .md in fixtures_p11/ (doc_health)"


def test_the_corpus_carries_the_constructs_of_the_plan():
    f = spec.NEUE_FIXTURES
    # die Korpus-Luecke: eine Tabelle direkt unter einer Textzeile (keine Leerzeile dazwischen)
    z = f["01_tabelle_unter_text"].split("\n")
    assert z[0].endswith(":") and z[1].startswith("| ") and z[2].startswith("|---")
    n = f["02_notiz"]
    zeilen = [t for t in n.split("\n") if t.strip()]
    assert sum(1 for t in zeilen if len(t.split()) >= 2) >= 40
    for teil in ("# ", "\n## ", "\n### ", "**", "*offene", "`kleine", "(#item/itm_", "https://", "- Erster", "  - Unter",
                 "    - Tiefster", "1. ", "~~veraltet~~", "```", "\n---\n", "> "):
        assert teil in n, teil
    assert len(re.findall(r"^- \[[ x]\] ", n, re.M)) == spec.SOLL["kaestchen"]["aufgaben"]
    assert len(re.findall(r"^- \[x\] ", n, re.M)) == spec.SOLL["kaestchen"]["erledigt"]
    kopf = next(t for t in n.split("\n") if t.startswith("| Verantwortlichkeitsbereich"))
    assert kopf.count("|") == 8, "sieben Spalten"
    r = f["03_raster"]
    for teil in ("| a \\| b |", "`a \\| b`", "<br>", "|  | leere", "[Notiz](#item/itm_", "https://example.org",
                 "Spalte A | Spalte B\n", "nur eine\n"):
        assert teil in r, teil
    g = f["04_grenzen"]
    for teil in ("a **b** c", " * ", "wort_mit_unterstrich", " ` ", "[x]{.rot}", "::: {.zentriert}", "***fett und kursiv***",
                 "**[Link](https://example.org)**"):
        assert teil in g, teil


def test_every_unique_anchor_line_of_the_probe_occurs_once_in_the_note():
    """Die Probe sucht Zeilen ueber Ankertexte (erste Zeile mit dem Anker): eindeutig nur, wenn es genau eine gibt."""
    probe = (PROBES / "p11_writer_probe.py").read_text(encoding="utf-8")
    zeilen = spec.NEUE_FIXTURES["02_notiz"].split("\n")
    for anker in ("# Projektnotiz", "## Ziele", "### Teilaufgaben", "Diese Notiz fasst", "def berechne_summe",
                  "- Erster Punkt dieser", "  - Untergeordneter Punkt", "    - Tiefster Punkt", "- Dritter Punkt zum",
                  "Sie enthaelt", "Weitere Details"):
        assert anker in probe, anker
        assert sum(1 for t in zeilen if anker in t) == 1, anker


# -- Geheimnisse -----------------------------------------------------------------------------------------

@pytest.mark.parametrize("datei", sorted(spec.BELEG_JE_STAND.values())
                         + ["p11_writer_probe_gegenlauf_%s.json" % n for n in sorted(spec.GEGENLAEUFE)])
def test_no_secret_in_the_evidence(datei):
    text = (PROBES / datei).read_text(encoding="utf-8")
    for muster in (r"wegwerf-b14-", r'"password"', r'"secret"', r"sfx_session", r"csrf", r"\b[A-Z2-7]{32}\b"):
        assert not re.search(muster, text, re.I if muster == r"csrf" else 0), "%s: %s" % (datei, muster)
