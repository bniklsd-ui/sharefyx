#!/usr/bin/env python3
"""Phase 11, Schritt B1.0 — Korpus, Zellen und Gegenlaeufe der **Writer-Probe** (eine Quelle).

Plan: `docs/concepts/phase11_editor_plan.md` §4 (P11-7 bis P11-22), §2.2; Schritt `B1.0` in
`docs/concepts/phase11_editor_plan_block1.md`. Dieses Modul hat **keine Seiteneffekte beim Import**;
die Probe (`p11_writer_probe.py`) und der Waechter (`tests/test_p11_probe.py`) lesen beide hier.

**Form wie `p105_ed41_spec.py`:** `ZELLEN` (Name -> `basis`, `ab`, `grund`, plus `geschaerft_in` und
`abnahme`), `GEGENLAEUFE`, `STAND`, `BELEG_JE_STAND`. Der Korpus liegt als `.txt` in `fixtures_p11/`
(byte-genau, SHA-256 in `MANIFEST.json`; `.txt`, weil `doc_health` jede `.md` als Dokument behandelt).
Die Korpora des Editor-Plans (`fixtures_ed41/`, hier nur `27_gross`) werden **nur lesend** ueber
`p105_ed41_spec.fixtures_von_platte()` gesaet, nie veraendert.

**Basislinie.** `basis` ist der erwartete Stand **heute** (`main`, v4.0.2): True = gruen, False = rot.
Eine Zelle, deren Messung davon abweicht, ist ein **Befund**: die Probe nennt sie im Beleg unter
`abweichungen`; nichts wird wegdefiniert. `geschaerft_in` nennt den Schritt, der die Zelle gruen
macht **und** ihre Messung ggf. nachschaerft (Zellen mit `vorhandensein=True` pruefen heute nur, dass die
Funktion **da ist**: gleiche Bedienung, der erwartete Effekt in knapper Form).

Aufruf (nur nach gewollter Korpus-Aenderung): `.venv/bin/python phase11_editor/probes/p11_writer_spec.py`
"""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

HIER = Path(__file__).resolve().parent
FIXTURE_DIR = HIER / "fixtures_p11"
MANIFEST = FIXTURE_DIR / "MANIFEST.json"
ED41_DIR = HIER.parents[1] / "phase10_5_finishing" / "probes"

NEUE_FIXTURES: dict[str, str] = {}

# Die Korpus-Luecke aus dem Closeout (Vormerkung 12): eine Tabelle **direkt** unter einer Textzeile.
NEUE_FIXTURES["01_tabelle_unter_text"] = (
    "Diese Zeile steht direkt ueber der Tabelle:\n"
    "| Name | Wert |\n"
    "|---|---|\n"
    "| alpha | 1 |\n"
    "| beta | 2 |\n"
    "\n"
    "Text nach der Tabelle.\n"
)

# Eine KI-typische Notiz: h1-h3, Absatz mit fett/kursiv/Code/Link/URL, Liste in drei Ebenen, nummerierte
# Liste, drei Aufgaben (eine erledigt), Zitat, breite Tabelle mit sieben Spalten, Zaun, durchgestrichen,
# Trennlinie. Die Zeilen sind so gebaut, dass `klick30` >= 30 Ziele findet (zweites Wort mit >= 4 Buchstaben).
NEUE_FIXTURES["02_notiz"] = (
    "# Projektnotiz Wochenplanung\n"
    "\n"
    "Diese Notiz fasst den aktuellen Stand der Wochenplanung zusammen.\n"
    "Sie enthaelt **wichtige Entscheidungen**, *offene Fragen* und `kleine Befehle` im Text.\n"
    "\n"
    "## Ziele der Woche\n"
    "\n"
    "Das Team moechte drei konkrete Ergebnisse liefern und dabei den Aufwand klein halten.\n"
    "Weitere Details stehen in der [Projektnotiz Archiv](#item/itm_0123abcd) oder unter https://example.org/pfad nach.\n"
    "Jede Aufgabe bekommt einen klaren Besitzer sowie einen festen Termin.\n"
    "\n"
    "### Teilaufgaben im Ueberblick\n"
    "\n"
    "- Erster Punkt dieser Liste mit einigen Worten\n"
    "- Zweiter Punkt mit weiterem Text dahinter\n"
    "  - Untergeordneter Punkt auf Ebene zwei\n"
    "  - Noch ein untergeordneter Punkt hier\n"
    "    - Tiefster Punkt auf Ebene drei\n"
    "- Dritter Punkt zum Abschluss dieser Liste\n"
    "\n"
    "1. Erster Schritt der Reihenfolge\n"
    "2. Zweiter Schritt der Reihenfolge\n"
    "3. Dritter Schritt der Reihenfolge\n"
    "\n"
    "### Aufgaben\n"
    "\n"
    "- [ ] Angebot pruefen und freigeben lassen\n"
    "- [x] Termin mit dem Kunden abstimmen\n"
    "- [ ] Protokoll der letzten Sitzung versenden\n"
    "\n"
    "> Zitat: Gute Planung spart spaeter viel Zeit.\n"
    "> Eine zweite Zeile desselben Zitats folgt hier.\n"
    "\n"
    "## Kennzahlen\n"
    "\n"
    "| Verantwortlichkeitsbereich | Kundenzufriedenheitsbewertung | Zielvorgabe | Istwert | Zustaendigkeitsgruppe | Terminplanungsfenster | Abweichungsbegruendung |\n"
    "|---|---|---:|---:|---|---|---|\n"
    "| Vertriebsorganisation | Anfragenhaeufigkeitsentwicklung im Durchschnitt | 25 | 18 | Arbeitsgruppe Nord | Wochenendabschlusstermin | Deutlich unter dem Ziel geblieben |\n"
    "| Entwicklungsabteilung | Aufgabenabschlussgeschwindigkeit pro Sprint | 40 | 43 | Arbeitsgruppe Sued | Montagsbesprechungstermin | Ziel knapp uebertroffen |\n"
    "| Betriebsueberwachung | Dienstverfuegbarkeitsdurchschnittswert | 99 | 98 | Arbeitsgruppe Mitte | Monatsanfangsabrechnung | Zwei kurze Stoerungen im Zeitraum |\n"
    "\n"
    "Ein Beispiel fuer Code in einem Zaun steht direkt darunter:\n"
    "\n"
    "```python\n"
    "def berechne_summe(werte):\n"
    "    return sum(werte)\n"
    "```\n"
    "\n"
    "Das Wort ~~veraltet~~ wurde gestrichen und durch neuen Text ersetzt.\n"
    "\n"
    "---\n"
    "\n"
    "Zum Schluss folgt ein Absatz mit normalem Fliesstext ohne jede Auszeichnung.\n"
    "Danach endet die Notiz mit einem letzten kurzen Satz.\n"
    "Eine weitere Zeile sorgt dafuer, dass genug Ziele vorhanden sind.\n"
    "Noch eine Zeile mit gewoehnlichen Worten steht am Ende.\n"
    "Weitere Hinweise folgen in den naechsten Besprechungen des Teams.\n"
    "Offene Punkte werden gesammelt und anschliessend gemeinsam abgearbeitet.\n"
    "Jeder Beitrag zaehlt, deshalb bitte alle Ergebnisse sorgfaeltig festhalten.\n"
    "Die naechste Aktualisierung erscheint rechtzeitig vor dem Wochenende.\n"
    "Fragen koennen jederzeit direkt im Team gestellt werden.\n"
    "Ein letzter Absatz beendet diese Notiz endgueltig und sauber.\n"
)

# Das Raster: Tabelle 1 (regulaer, alle Randfaelle in den Zellen), Tabelle 2 (ohne Aussen-Pipes, ungleich lang).
NEUE_FIXTURES["03_raster"] = (
    "Eine Tabelle mit allen Randfaellen in den Zellen:\n"
    "\n"
    "| Name | Notiz | Verweis |\n"
    "|---|---|---|\n"
    "| alpha | beta | gamma |\n"
    "| delta | **fett** und `code` | [Notiz](#item/itm_0123abcd) |\n"
    "| eins | a \\| b | https://example.org |\n"
    "| zwei | Zeile<br>Umbruch | `a \\| b` |\n"
    "|  | leere Zelle | ende |\n"
    "\n"
    "Danach eine Tabelle ohne Aussen-Pipes und mit ungleich langen Zeilen:\n"
    "\n"
    "Spalte A | Spalte B\n"
    "--- | ---\n"
    "eins | zwei\n"
    "nur eine\n"
    "drei | vier | fuenf zu viel\n"
    "\n"
    "Schluss.\n"
)

# Elementgrenzen (B1.6): einzelnes `*`, `_` im Wort, unpaariger Backtick, Format-Formen, angrenzende Bereiche.
NEUE_FIXTURES["04_grenzen"] = (
    "a **b** c\n"
    "einzelnes * Sternchen bleibt\n"
    "wort_mit_unterstrich bleibt ganz\n"
    "unpaariger ` Backtick hier\n"
    "[x]{.rot} und [Text]{.blau} Format\n"
    "::: {.zentriert}\n"
    "Zentrierter Text im Block\n"
    ":::\n"
    "***fett und kursiv*** daneben\n"
    "**[Link](https://example.org)** fett verlinkt\n"
    "Normaler Text mit **fettem Wort** mittendrin und *kursivem Wort* ebenfalls\n"
)

# ------------------------------------------------------------------------------------------------
# Das Soll der Zellen, die eine Zahl vergleichen. Die Probe liest es von hier (nie aus dem Korpus):
# der Gegenlauf `soll_falsch` aendert eine **Kopie** dieser Zahlen.
# ------------------------------------------------------------------------------------------------

SOLL: dict[str, dict] = {
    "kaestchen": {"aufgaben": 3, "erledigt": 1},
    "klick30": {"min_ziele": 30},
    "tastenkosten": {"median_ms": 8.0, "hart_ms": 16.0},
    "ebenen": {"px_je_ebene": 16},
    "kante": {"toleranz_px": 1},
    "ladeansicht": {"flackerfrei_ms": 100, "leer_ms": 450, "verzoegerung_ms": 900},
    "flaechen": {"toene": 2},
    "schrift": {"text_px": 16, "code_px": 13, "h1_px": 22, "h2_px": 18, "h3_px": 16},
}

# ------------------------------------------------------------------------------------------------
# Zellen. `basis` heute; `ab` = Stand, ab dem die Zelle gemessen wird; `geschaerft_in` = Schritt, der sie
# gruen macht und die Messung ggf. nachschaerft; `abnahme` = Abnahmezeile des Rahmens §4.
# ------------------------------------------------------------------------------------------------

ZELLEN: dict[str, dict] = {}


def _z(name, basis, geschaerft_in, abnahme, grund, vorhandensein=False, ab="B1.0"):
    ZELLEN[name] = {"basis": basis, "ab": ab, "geschaerft_in": geschaerft_in, "abnahme": abnahme,
                    "grund": grund, "vorhandensein": vorhandensein}


# P11-7
_z("schrift", False, "B1.2", "P11-7", "Editor Plex Mono 13 px, Ueberschriften 1,3/1,18/1,08 em: nicht die Lesesicht")
# P11-8, P11-9
_z("marker_eingeklappt", False, "B1.6", "P11-8", "visibility:hidden behaelt die Zeichen im DOM (P11-C)")
_z("kante", False, "B1.7", "P11-8", "versteckte `# ` schieben die Ueberschrift nach rechts")
_z("gleichtext", False, "B1.7", "P11-9", "die versteckten Zeichen stehen im Editor-Text, nicht in der Lesesicht")
# P11-10, P11-11, P11-12
_z("klick30", True, "B1.6", "P11-10", "heute 100 % (Rahmen §8: 18/18), mit Plex Sans bleibt es dabei")
_z("doppelklick", True, "B1.6", "P11-10", "heute gruen (visibility haelt den Platz)")
_z("dreifachklick", True, "B1.6", "P11-10", "heute gruen")
_z("ziehen", True, "B1.6", "P11-10", "heute gruen")
_z("grenzen", True, "B1.6", "P11-11", "heute gruen: jede Pfeiltaste bewegt um ein Zeichen")
_z("undo20", True, "B1.6", "P11-11", "heute gruen: keine eigenen Marken ausser Tabelle und Kaestchen")
_z("tastenkosten", True, "B1.6", "P11-12", "heute 2,8-3,2 ms (Rahmen §8), Grenze P11-U 8 ms")
# P11-13
_z("kaestchen", True, "B1.7", "P11-13", "Aufgabe = input.sfx-todo heute vorhanden")
_z("listenpunkt", False, "B1.7", "P11-13", "`- ` ist heute nur unsichtbar (kein Punkt)")
_z("ebenen", False, "B1.7", "P11-13", "zwei Leerzeichen = 15,6 px in Mono 13 px, unter den geforderten 16 px")
# P11-14
_z("liste_enter", False, "B1.8", "P11-14", "Enter setzt die Liste heute nicht fort")
_z("liste_leer_beendet", False, "B1.8", "P11-14", "leerer Punkt beendet heute nichts")
_z("liste_tab", False, "B1.8", "P11-14", "Tab stuft heute nicht um eine Ebene")
_z("taste_rueck_marker", False, "B1.8", "P11-14", "Ruecktaste am Inhaltsanfang loescht nur ein Zeichen")
_z("taste_tab_leerzeichen", False, "B1.8", "P11-14", "Tab ausserhalb von Listen: heute kein Einzug aus zwei Leerzeichen")
_z("taste_strg_b", False, "B1.8", "P11-14", "Strg+B ist heute nicht belegt")
# P11-15 (Raster I); `vorhandensein`: heute nur Wahl und Wirkung in knapper Form, gleiche Bedienung
for _n, _g in (("raster_waehlen", "Klick wahlt eine Zelle (Klasse sfx-zelle-aktiv); heute oeffnet der Klick den Quelltext"),
               ("raster_pfeile", "Pfeile bewegen den Zellcursor"),
               ("raster_tippen_ersetzt", "Tippen ersetzt den Zellinhalt"),
               ("raster_f2_quelltext", "F2 oeffnet den Quelltext der Zelle in input.sfx-zelle-eingabe"),
               ("raster_enter_tab", "Enter und Tab schreiben und springen"),
               ("raster_esc", "Esc verwirft; die Notiz bleibt offen"),
               ("raster_entf", "Entf leert die Zelle"),
               ("raster_undo", "ein Strg+Z macht nur die letzte Zelle rueckgaengig"),
               ("raster_pipe", "ein getipptes | wird \\|"),
               ("raster_rueckfall", "abweichende Zellzahl = Rohtext; Raster auf der regulaeren Tabelle"),
               ("raster_raus_rein", "Pfeil aus der letzten Zeile gibt CodeMirror den Fokus zurueck"),
               ("raster_link_klick", "Klick auf einen Link in einer Zelle waehlt nur die Zelle"),
               ("bytes_zelle", "V8: der Body-Diff ist genau die eine Zelle (gleicher Name wie in der Darstellungs-Probe)")):
    _z(_n, False, "B1.9", "P11-15", _g, vorhandensein=True)
# P11-16 (Raster II)
for _n, _g in (("raster_op_zeile_ein", "Zeile einfuegen"), ("raster_op_zeile_weg", "Zeile loeschen"),
               ("raster_op_spalte_ein", "Spalte einfuegen"), ("raster_op_spalte_weg", "Spalte loeschen"),
               ("raster_op_ausrichtung", "Ausrichtung setzen"), ("raster_op_tabelle_einfuegen", "Tabelle einfuegen"),
               ("raster_op_schutz", "Kopfzeile und letzte Spalte sind nicht loeschbar"),
               ("raster_op_ein_undo", "ein Befehl = ein Strg+Z")):
    _z(_n, False, "B1.10", "P11-16", _g + ": Leiste div.sfx-raster-leiste mit beschrifteten Knoepfen", vorhandensein=True)
# P11-17 (Raster III)
for _n, _g in (("raster_ablage_kopie", "Kopieren legt den Quelltext der Zelle als TSV ab"),
               ("raster_ablage_tsv", "Einfuegen von TSV"),
               ("raster_ablage_html_nur_text", "Einfuegen einer HTML-Tabelle uebernimmt nur Text"),
               ("raster_ablage_zu_breit", "zu viele Spalten: 0 Bytes Aenderung")):
    _z(_n, False, "B1.11", "P11-17", _g, vorhandensein=True)
# P11-18
_z("tabelle_breite", True, "B1.2", "P11-18", "das Widget scrollt heute (Editor 4.1 S2, `overflow-x: auto`)")
# P11-19 (Suche)
for _n, _g in (("suche_findet_1500", "Suchfeld findet Zeile 1500 von 2000"),
               ("suche_alle_ein_undo", "Alle ersetzen ist ein Undo-Schritt"),
               ("suche_esc_laesst_editor_offen", "Esc schliesst zuerst das Feld"),
               ("suche_treffer_aufgedeckt", "der gewaehlte Treffer deckt seine Markdown-Zeichen auf")):
    _z(_n, False, "B1.12", "P11-19", _g + " (Selektoren: SUCHE_VORGABE der Probe, B1.12 zieht sie nach)", vorhandensein=True)
# P11-20, P11-21, P11-22
_z("ladeansicht", False, "B1.1", "P11-20", "F1: der alte Inhalt bleibt unter dem Geruest sichtbar")
_z("rail_fest", False, "B1.1", "P11-21", "F3: die Rail scrollt als Ganzes, Einstellungen/Abmelden wandern aus dem Bild")
_z("flaechen", False, "B1.2", "P11-22", "F2: vier Flaechentoene im Editor")
_z("listenkopf", False, "B1.1", "P11-22", "F5/P11-V: der Listenkopf traegt Glas statt des Tons seiner Flaeche")

#: Zellen, die ein Schritt gruen gemacht hat: Zelle -> Schritt. `basis` bleibt die Basislinie von B1.0 (Plan B1.0
#: Nr. 4); erwartet **heute** (`ERWARTET_BASIS`) ist sie gruen, sobald ihr Schritt in `STAENDE` steht.
GRUEN_SEIT = {"ladeansicht": "B1.1", "rail_fest": "B1.1", "listenkopf": "B1.1",
              "schrift": "B1.2", "flaechen": "B1.2"}

STAENDE = ["B1.0", "B1.1", "B1.2"]
STAND = "B1.2"
BELEG_JE_STAND = {"B1.2": "p11_writer_probe.json"}

ERWARTET_BASIS = {n: z["basis"] or GRUEN_SEIT.get(n) in STAENDE for n, z in ZELLEN.items()}

#: Selektoren, die die Probe fuer Funktionen verlangt, die erst spaetere Schritte bauen. Vorgaben **der
#: Probe**, abgeleitet aus dem Plan; ein Schritt darf sie aendern, muss dann diese Tabelle nachziehen.
RASTER_VORGABE = {"aktiv": ".sfx-zelle-aktiv", "eingabe": "input.sfx-zelle-eingabe", "leiste": ".sfx-raster-leiste",
                  "huelle": ".sfx-tabelle"}
SUCHE_VORGABE = {"feld": ".sfx-suche input[type=search]", "ersetzen": ".sfx-suche input[data-sfx=ersetzen]",
                 "alle": ".sfx-suche button[data-sfx=alle]", "feldkopf": ".sfx-suche"}

# ------------------------------------------------------------------------------------------------
# Selbsttest. Jeder Gegenlauf aendert **eine Kopie**: der Fixture-Bytes (`fixture`), der statischen Dateien
# (`static`, ueber die Weiche `ED41_STATIC_DIR`) oder des Solls (`soll`). Arbeitsbaum und Korpus bleiben
# unberuehrt. `kippt` = die Zellen, die sich gegenueber der Basislinie umdrehen muessen (und nur die).
# ------------------------------------------------------------------------------------------------

GEGENLAEUFE: dict[str, dict] = {
    # B1.0 Rot-Probe: ein falsches Soll fuer `kaestchen` (vier Aufgaben erwartet, `02_notiz` hat drei).
    "soll_falsch": {"soll": {"kaestchen": {"aufgaben": 4}}, "kippt": ["kaestchen"]},
    # B1.1 Rot-Proben: je ein Patch an einer **Kopie** der statischen Dateien (jeder Anker genau einmal).
    "ohne_wechsel": {"static": {"js/editor.js": [("{ wechselKlasse: wechsel }", "{}")]}, "kippt": ["ladeansicht"]},
    "rail_scrollt": {"static": {"app.css": [
        (".rail__tree { padding: 0 var(--space); flex: 1 1 auto; min-height: 0; overflow-y: auto; }",
         ".rail__tree { padding: 0 var(--space); }")]}, "kippt": ["rail_fest"]},
    "kopf_glas": {"static": {"app.css": [
        ("\n.overlay__panel,\n.update-banner,\n.toast {\n  background: var(--surface-raised);",
         "\n.list__head,\n.overlay__panel,\n.update-banner,\n.toast {\n  background: var(--surface-raised);"),
        ("  .overlay__panel,\n  .update-banner,\n  .toast {\n    background: var(--glass-bg);",
         "  .list__head,\n  .overlay__panel,\n  .update-banner,\n  .toast {\n    background: var(--glass-bg);")]},
        "kippt": ["listenkopf"]},
    # B1.2 Rot-Proben (Plan B1.2): je ein Patch an einer **Kopie** der statischen Dateien (jeder Anker genau einmal).
    #: Schrift zurueck auf Plex Mono: Absatz im Editor ist wieder Mono, die Lesesicht bleibt Sans.
    "mono_zurueck": {"static": {"app.css": [
        ("  font-family: var(--font-ui);\n  font-size: var(--fs-body);\n  /* **Feste Zeilenhoehe in px**",
         "  font-family: var(--font-mono);\n  font-size: var(--fs-body);\n  /* **Feste Zeilenhoehe in px**")]},
        "kippt": ["schrift"]},
    #: Die Schreibflaeche wieder in einem eigenen Ton (#10151B): drei statt zwei Flaechentoene.
    "vier_toene": {"static": {"app.css": [
        ("  --panel-body:    var(--editor-bg);", "  --panel-body:    #10151B;")]},
        "kippt": ["flaechen"]},
    #: Das Widget ohne Begrenzung und ohne Scrollen: es waechst auf die Breite seiner Tabelle, ueber den Container hinaus.
    "tabelle_ohne_scroll": {"static": {"app.css": [
        ("  max-width: 100%;   /* nie breiter als die Textspalte (P11-18) */\n  overflow-x: auto;  /* breite Tabellen scrollen hier, nicht die Seite */\n",
         "  width: max-content;\n")]},
        "kippt": ["tabelle_breite"]},
}


def soll_fuer_lauf(gegenlauf: str | None) -> dict:
    """Eine **Kopie** des Solls, mit den Werten des Gegenlaufs ueberschrieben."""
    s = copy.deepcopy(SOLL)
    for zelle, werte in GEGENLAEUFE.get(gegenlauf or "", {}).get("soll", {}).items():
        s[zelle].update(werte)
    return s


# ------------------------------------------------------------------------------------------------
# Korpus von der Platte (fail-closed gegen das Manifest)
# ------------------------------------------------------------------------------------------------

def fixture_datei(name: str) -> Path:
    return FIXTURE_DIR / (name + ".txt")


def fixtures_von_platte() -> dict[str, bytes]:
    """Name -> Bytes **von der Platte**, jede Datei gegen `MANIFEST.json` geprueft."""
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))["dateien"]
    out: dict[str, bytes] = {}
    for rel, soll in manifest.items():
        b = (FIXTURE_DIR / rel).read_bytes()
        if hashlib.sha256(b).hexdigest() != soll["sha256"] or len(b) != soll["bytes"]:
            raise SystemExit("Fixture weicht vom Manifest ab: %s" % rel)
        out[soll["name"]] = b
    return out


def manifest_soll() -> dict:
    eintraege = {}
    for name, text in NEUE_FIXTURES.items():
        b = text.encode("utf-8")
        eintraege[name + ".txt"] = {"name": name, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
    return {"hinweis": "SHA-256 je Fixture-Datei; Quelle der Wahrheit: p11_writer_spec.py :: NEUE_FIXTURES. "
                       "Neu erzeugen nur nach gewollter Aenderung.", "dateien": eintraege}


def main() -> int:
    FIXTURE_DIR.mkdir(exist_ok=True)
    for name, text in NEUE_FIXTURES.items():
        fixture_datei(name).write_bytes(text.encode("utf-8"))
    MANIFEST.write_text(json.dumps(manifest_soll(), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"fixtures": len(NEUE_FIXTURES), "zellen": len(ZELLEN)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
