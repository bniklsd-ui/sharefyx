---
status: archive
purpose: L3-Archiv der älteren Session-Blöcke des Phase-11-Heads — verbatim, newest-first
read-when: beim Audit, wenn der Stand eines früheren Blocks dieser Phase gebraucht wird
detail: L3
up: ./CLAUDE.md
down:
updated: 2026-11-15 (Orchestrierung beendet: Session-Block B1.2b rotiert) | 2026-11-15 (P11 B1.2b: Größenangaben Head und Session-Archiv nachgezogen) | 2026-11-14 (B1.2: Session-Block B1.1 rotiert) | 2026-11-14 (B1.1: Session-Block B1.0 rotiert) | 2026-11-14 (B0.3: Session-Block B0.2 rotiert) | 2026-11-14 (B0.2: Session-Block B0.1 rotiert)
---
# Phase 11 — Session-Archiv

Hier stehen die älteren `## Session stopped`-Blöcke des Phase-11-Heads, **verbatim** und
newest-first — der neueste Block steht im Head (`./CLAUDE.md`), dieser Abschnitt trägt die Chronik.

**Warum es ein Archiv gibt:** die Doc-Layers-Konvention verlangt genau **einen** Session-Block pro
Phase-Head (Rotationsregel ab Tag 1, `scripts/rotate_session_block.sh`). Wer einen älteren Block
sucht, findet ihn hier — nicht im Head.

**Größe:** jeder Block ist auf **4 KiB** begrenzt (Lock P11-T, wie P10.5-T), der Head auf 40.960 B.

## Session stopped — 2026-11-15 (B1.2b Seitenränder: Spalte füllt die Fläche bis auf 48–128 px Rand)

**Ergebnis.** Auf Nikingers Rückmeldung („Ränder ziemlich groß") ist `--lesebreite` nur noch die **Obergrenze 90rem** (vorher feste 46rem); neu `--seitenrand: clamp(3rem, 7vw, 8rem)`. Regel: Rand je Seite = `max(--seitenrand, (Breite − Lesebreite) / 2)`; die Spalte füllt die Fläche und wird erst ab 90rem mittig begrenzt. Umgesetzt in `app.css` für `.CodeMirror-lines` und `.editor__textarea` (Padding `--seitenrand`, `max-width` + `margin: 0 auto`) und `.preview` (`max(var(--seitenrand), …)`). Zusätzlich `.editor__body { padding-left: 0 }`: die 12 px davor machten die linke Editorkante 12 px weiter als die der Lesesicht (> ±8). Wächter `test_editor_und_lesesicht_teilen_die_lesebreite` auf 90rem und `--seitenrand` umgestellt (mit 46rem rot).
**Messung** (Wegwerf-Instanz, `02_notiz`, Abstand Detail-Kante → Text links / Text → Fensterrand rechts; Chromium 151 und Firefox 153 identisch):

| Fenster | Editor L/R | Lesesicht L/R | Spalte |
|---|---|---|---|
| 1440 × 900 | 101 / 101 | 101 / 101 | 998 |
| 1600 × 900 | 112 / 112 | 112 / 112 | 1136 |
| 1920 × 1080 | 128 / 128 | 128 / 128 | 1424 |
| 2560 × 1440 | 440 / 440 | 440 / 440 | 1440 (= 90rem) |

Vorher (Chromium): Spalte 736 px, Abstände 238/226 bis 798/786. Linke Textkante Editor = Lesesicht (0 px Abweichung).
**Writer-Probe** beide Browser: 40 rot von 54, 0 Abweichungen; `klick30` 36/36, `schrift`, `flaechen`, `tabelle_breite`, `tastenkosten` grün, `kante` wie zuvor (rot, B1.5). `tabelle_breite` hat Zähne: Widget 1136 px, Inhalt 1407 (Chromium) / 1359 (Firefox), Seite nicht breiter. Gegenlauf `tabelle_ohne_scroll` kippt genau `tabelle_breite` (beide Browser). Beleg `p11_writer_probe.json` mit neuen x-Werten nachgezogen. Darstellungs-Probe: 26 rot, 0 Abweichungen (Beleg nur Zeitwerte, zurückgesetzt).
**Bilder** (`docs/screenshots/p11_b1_2b_*`, 2x Chromium, jedes gelesen): `editor1440_vorher`: schmale Spalte mit breiten dunklen Flächen links und rechts · `_nachher`: Text beginnt ca. 100 px vom Rand der Fläche, Zeilen länger · `editor1920_vorher`/`_nachher`: Spalte 736 → 1424 px, die breite Tabelle steht jetzt vollständig im Bild · `lese1920_vorher`/`_nachher`: Lesesicht gleiche linke Kante wie der Editor, Tabelle ohne Scrollen.
**Messung Suite.** `pytest` 2037 grün, 7:20 (nach der letzten Änderung) · `doc_health`, `ui_budget`, `plan_anker.py` grün.
**P11-33.** Sonnet 5.5, medium, Wanduhr 09:15–09:45 (2026-11-15), Eingriffe 0.
**Nächster Schritt.** B1.3 (Renderer-Fassade und Sicherheit, Ausführer), unverändert.

## Session stopped — 2026-11-14 (B1.2 gebaut: Schrift der Lesesicht, Lesebreite 46rem, zwei Flächentöne, tote Teile weg)

**Ergebnis.** `schrift`, `flaechen`, `tabelle_breite` sind in Chromium 151 und Firefox 153 grün (Writer-Probe 40 rot von 54, 0 Abweichungen); `klick30` 36/36 in beiden, `tastenkosten` Median 1,6 ms (Firefox 2) bei p95 3 ms. Die drei Gegenläufe `mono_zurueck`, `vier_toene`, `tabelle_ohne_scroll` kippen in beiden Browsern genau ihre Zelle (Belege je ≈ 6,5 KB, ohne Rohdaten). Darstellungs-Probe 26 rot, 0 Abweichungen, Beleg zurückgesetzt (nur Zeitwerte und ein `cursor_draussen` 15→14 durch die neue Schrift). Schrittbasis `b009698`. P11-7, P11-18, P11-22 ✅.
**Gebaut.** `app.css`: `.CodeMirror` Plex Sans `--fs-body`, Zeilenhöhe **26 px** (1,6 × 16 gerundet; das feste px bleibt, sonst springen Zeilen, der Wächter `test_knopfleiste_word` verlangt px), Überschriften `--fs-page/-title/-body`, `.cm-header` und `.cm-comment` mit `line-height: 0`, Code Plex Mono 13 px · `--lesebreite: 46rem` an `.CodeMirror-lines` (content-box, mittig), `.editor__textarea` und `.preview` (Padding-Formel) · `.preview:not(.sfx-tabelle) table` scrollt in sich · `--leiste`, `--panel-body` = `--editor-bg`, Kopfdaten und Anhängen auf `--leiste` (vorher fünf Töne, jetzt zwei) · tot: `#editor-preview`, `editorPreviewEl`, `.toolbar-btn--wide`. `editor.js`: `cm.refresh()` nach `document.fonts.ready` (V225; Abweichung vom Pfad „nur tote Teile“, anders nicht machbar). Tests: `test_b1_2_typografie.py` (7); nachgezogen: `test_static_routes.py` (zwei Leisten-Wächter), Docstring in `test_knopfleiste_word.py`. Spec: `GRUEN_SEIT`, Stand B1.2, drei Gegenläufe.
**Randbefund (behoben).** Das abgeschnittene Zeichen war `.version-band__number` („v1“): `.CodeMirror` ist `position: relative` und lag über der Nummer, nur ein Strich am Rand blieb. Jetzt `z-index: 1`, `pointer-events: none`; im Bild steht „v1“ ganz. Die Nummer liegt im Rand links neben der Textspalte.
**V225.** Sprung auf Zeile 1500 in `27_gross` landet im Bild (Zeile 1485–1513 sichtbar, Cursorzeile mittig), mit `cm.scrollIntoView` und mit `scrollTo(heightAtLine)`; Klicks 36/36.
**Lesebreite 46rem** (736 px, rund 85 Zeichen): am Bild bleibt die breite Tabelle in beiden Sichten im Rahmen und scrollt, Absätze brechen ruhig um; Editor und Lesesicht haben gemessen die gleiche Spalte (736 px, Mitte um 6 px versetzt wegen des Editor-Randes). Lesesicht vorher 1312 px und Tabelle 1407 px.
**Bilder** (`docs/screenshots/p11_b1_2_*`, 2x, jedes gelesen). `02_notiz_oben_vorher`: Plex Mono 13 px über die ganze Breite, Überschriften klein, links ein heller Randstreifen · `_nachher`: Plex Sans, Textspalte mittig, Überschriften 22/18/16, eine Fläche · `02_notiz_unten_vorher`: Tabellenende, Code und Schluss in Mono, links unten ein Strich · `_nachher`: Tabelle in der Spalte abgeschnitten (scrollt), Code Mono 13 px, „v1“ unten links · `27_gross_1500_vorher`/`_nachher`: Zeile 1296 mit Cursor mittig, Mono links gegen Plex Sans mittig · `lesesicht_vorher`: Text und Tabelle über die volle Breite · `_nachher`: Spalte 736 px, Tabelle begrenzt.
**Befunde ohne Eingriff.** Listenebene 3 im Editor lila (CM-Standard `cm-keyword`, Theme in B1.5) · Lesesicht zeigt die Unterpunkte als Absatz „- Untergeordneter …“ (Vor-Escapen, B1.3) · `.cm-strong` 700 wird auf 620 der Variablenschrift begrenzt (wie die Lesesicht).
**Messung.** `pytest` 2037 grün, 6:38 (nach der letzten Änderung; der erste Volllauf hatte zwei rote alte Leisten-Wächter, nachgezogen) · `doc_health` 0 · `ui_budget` 6/6 (239,8 / 74,0 / 255,0 KB) · `plan_anker.py` Exit 0 für alle offenen Schritte, B1.2 `erledigt`.
**P11-33.** Sonnet 5.5, Effort high, Wanduhr 18:57–19:34 (2026-11-14), Eingriffe 0, kein Auslöser aus §2.3.
**Nächster Schritt.** B1.3 (Renderer-Fassade und Sicherheit, Ausführer), Startauftrag im Head.

## Session stopped — 2026-11-14 (B1.1 gebaut: Ladeansicht, feste Rail-Fußzeile, schwarzer Listenkopf)

**Ergebnis.** Die Zellen `ladeansicht`, `rail_fest`, `listenkopf` sind in Chromium 151 und Firefox 153 grün (Writer-Probe 42 rot von 54, 0 Abweichungen); jeder der drei Gegenläufe kippt in beiden Browsern genau seine Zelle. Schrittbasis `a1a6eff`. P11-20 und P11-21 ✅, P11-22 bleibt ⬜ (Flächen-Teil mit B1.2, Listenkopf ✅).
**Gebaut.** `loading.js`: Option `wechselKlasse`, gesetzt und entfernt im Zweig von `is-loading` · `editor.js` `selectItem`: `is-wechsel` nur bei `shellEl.dataset.view === "detail"` · `app.html`/`tree.js`: `#rail-scope` zwischen Baum und Konto, `renderScopeRow` schreibt dorthin · `app.css`: `.rail` `overflow: hidden`, `.rail__tree` scrollt allein, `.detail.is-wechsel`, `.list__head` mit `var(--bg-void)` und nicht mehr in den Glas-Sammelregeln (Feedback 5, P11-V). Tests: `test_b1_1_oberflaeche.py` (4); zwei alte Wächter nachgezogen (`test_static_routes.py` Listenkopf-Ton, `test_loading_state.py` Signatur). Spec: `GRUEN_SEIT`, `STAENDE`/`STAND` = B1.1, drei Gegenläufe `ohne_wechsel`, `rail_scrollt`, `kopf_glas` mit statischen Patches an einer Kopie.
**Befund (behoben).** Das erste Nachher-Bild zeigte ein stehendes „#": `.sfx-active-line .cm-formatting` setzt `visibility: visible` und überstimmte `> *`. Die Regel trägt jetzt `.detail.is-wechsel .CodeMirror span.cm-formatting`. Die Zelle `ladeansicht` misst Text und Titel, nicht dieses Zeichen; sie blieb grün (Messlücke, B1.14 kann sie schärfen).
**Bilder** (`docs/screenshots/p11_b1_1_*`, 2x, Claude Code hat jedes gelesen). `ladeansicht_vorher`: bei 450 ms steht die alte Notiz voll lesbar unter dem Streifengerüst · `_nachher`: dasselbe Gerüst auf leerem Grund, kein Text mehr · `rail_vorher`: bei 620 px Höhe läuft die Rail über, „Alle Items", Einstellungen und Abmelden sind nicht im Bild · `_nachher`: der Baum scrollt, „Alles / Alle Items", Einstellungen und Abmelden stehen fest unten · `listenkopf_vorher`: Kopf (Breadcrumb, Suche, Filter) als graublaue Glasfläche mit Rahmen über der schwarzen Liste · `_nachher`: derselbe Kopf schwarz wie Liste und Rail, nur der Trennstrich bleibt.
**Messung.** `pytest` 2015 (2 rot im ersten Lauf: Signatur-Wächter und Anker-Dopplung, beide behoben und einzeln grün; kein zweiter Volllauf) · `doc_health` 0 · `ui_budget` 6/6 (238,6 / 74,0 / 253,8 KB) · Darstellungs-Probe 26 rot, 0 Abweichungen, Beleg zurückgesetzt · `plan_anker.py` Exit 0 für alle offenen Schritte (Zeilen in `anker.json` sind um 3–5 Zeilen gewandert, Texte stimmen).
**P11-33.** Sonnet 5.5, Effort medium, Wanduhr 18:21–18:55 (2026-11-14), Eingriffe 0, kein Auslöser aus §2.3.
**Nächster Schritt.** B1.2 (Typografie und Flächen), Startauftrag im Head.

## Session stopped — 2026-11-14 (B1.0 gebaut: Korpus, Spec und Writer-Probe, Basislinie steht)

**Ergebnis.** Die Writer-Probe läuft in Chromium 151 und Firefox 153, Basislinie = Spec (0 Abweichungen, je 45 rot von 54 Zellen), der Selbsttest `soll_falsch` kippt in beiden Browsern genau `kaestchen`. Kein Produktcode. Schrittbasis `4d1d8c3`.
**Gebaut.** `phase11_editor/probes/`: `p11_writer_spec.py` (Zellen mit `geschaerft_in`/`abnahme`/`vorhandensein`, `SOLL`, `RASTER_VORGABE`, `SUCHE_VORGABE`, `GEGENLAEUFE`) · `fixtures_p11/` (`01_tabelle_unter_text`, `02_notiz`, `03_raster`, `04_grenzen`, `MANIFEST.json`) · `p11_writer_probe.py` (b14 als Modul, Weiche wortgleich, sieben Spaces mit je vier Ordnern, `27_gross` nur lesend aus `fixtures_ed41`) · Belege `p11_writer_probe.json`, `p11_writer_probe_gegenlauf_soll_falsch.json` · `tests/test_p11_probe.py` (60 Fälle zusammen mit dem Rest von `phase11_editor/tests`).
**Messwerte heute.** Klickgenauigkeit 36/36 in beiden Browsern (Hit-Test und getipptes Zeichen; Firefox 153 kennt `caretRangeFromPoint`, beide Hit-Test-Wege stimmen 36/36 überein: V230 damit erledigt) · Tastenkosten Median 1,6 ms (Chromium), 2,0 ms (Firefox), `27_gross` Zeile 1000 · Doppel-/Dreifachklick, Ziehen, Grenzen, `undo20` grün.
**Befunde (datierte Korrekturen).** (1) `ebenen`: der Plan erwartete rot wegen Einzug < 16 px; gemessen ist der Inhaltseinzug 16,0 px je Ebene in Chromium (15,6 px in Firefox) — am Grenzwert, browserabhängig. Die Zelle misst deshalb den **sichtbaren Marker** je Ebene (Punkt oder Listenzeichen); heute keiner sichtbar → rot. Der Inhaltseinzug steht als Information im Beleg. (2) Die Zellen `raster_*`, `bytes_zelle`, `raster_op_*`, `raster_ablage_*`, `suche_*` prüfen heute nur Vorhandensein und knappe Wirkung (Selektoren: `RASTER_VORGABE`, `SUCHE_VORGABE` in der Spec; Vorschläge der Probe, die jeweiligen Schritte B1.9–B1.12 ziehen sie nach). (3) `bytes_zelle` heißt auch eine grüne Zelle der Darstellungs-Probe (V3); hier ist es die V8-Zelle. (4) `flaechen` zählt heute fünf Töne (Eingabefelder, Knöpfe ausgenommen), der Plan nannte vier; rot in beiden Fällen. (5) `rail_fest`: die Rail selbst läuft über (415 px), der Baum nicht — Zustand wie in Plan F3.
**Messgerät.** Nach jedem Ziel Cursor zurück, Scroll auf 0, Koordinaten neu gemessen; Seite nie gescrollt. Je Browser frische Saat, Stopp über die PID-Datei im `finally`.
**Messung.** `pytest` 2003 grün, 0 rot (406,2 s, bereinigte Umgebung) · `doc_health` 0 · `ui_budget` 6/6 (238,1 / 74,0 / 253,2 KB); Probe je Browser 54 Zellen, 45 rot, 0 Abweichungen.
**P11-33.** Sonnet 5.5, Effort high, Wanduhr 16:35–18:25 (2026-11-14), Abbruch am 5-Stunden-Limit nach 16:55, Fortsetzung 18:11, Eingriffe 1 (Fortsetzung nach Limit), kein Auslöser aus §2.3.
**Nächster Schritt.** B1.1 (Oberfläche: `ladeansicht`, `rail_fest`, `listenkopf`) — die drei Zellen sind rot und messen schon; ihre drei Gegenläufe (`ohne_wechsel`, `rail_scrollt`, `kopf_glas`) gehören in B1.1.

## Session stopped — 2026-11-14 (B0.3 gebaut: Probe-Instanz vorbereitet, Ausführung beim Nikinger)

**Ergebnis.** Code ✅, P11-3 ⬜ bis der Nikinger die Befehle unter "Offen beim Nikinger" ausgeführt hat. Schrittbasis `bc5c613`.
**Gebaut.** `phase11_editor/scripts/probe_instanz_kopie.sh` (rsync `--delete --delete-excluded`, Index nie kopiert, JSON-Zeile; drei Abbrüche: gleiche Pfade auch über Symlink und Schrägstrich, Ziel ohne `-staging`, Quelle fehlt) · `install_units.sh`: Platzhalter `__STAGING_REPO_ROOT__`/`__STAGING_VENV__` (Vorgabe `REPO_ROOT`/`VENV`), Unit-Filter `install_units.sh [<unit> …]` (ohne Filter wie bisher; mit Filter weder `enable` noch `start`; unbekannter Name bricht vor dem Schreiben ab), Nähte `SHAREFYX_SYSTEMD_DEST` und `SHAREFYX_SYSTEMCTL` · `sharefyx-staging.service` nutzt die zwei Platzhalter in `Documentation=`, `WorkingDirectory=`, `ExecStart=`.
**Tests.** `phase11_editor/tests/test_probe_instanz_kopie.py` (8) · `phase3_edge/tests/test_units.py` +5 hermetische Tests (Filter, Vorgaben, ohne Filter alle Units und `enable --now`, unbekannte Unit). Hermetisch geprüft gegen die echte `local.env` (Kopie, tmp-Ziel, Stub): die Staging-Unit rendert byte-gleich mit der installierten, alle Units außer `sharefyx-tail-proxy.service` (bekannte Kommentarzeile) ebenfalls.
**Rot gesehen.** Je Abbruch ohne seine Prüfung: genau seine Tests rot (gleiche Pfade 2, Suffix 1, Quelle 1) · ohne `--delete-excluded`: Index-Test rot · Filter-Zweig tot: Filter- und Unbekannt-Test rot · Filter ohne Zweig für `enable`: Filter-Test rot. Nicht gelaufen (Sache des Nikingers): `health_gate --port=8766` vor dem Start der Unit.
**Nichts ausgeführt** mit `sudo`, `systemctl`, echtem `DATA_ROOT` oder `/etc/systemd/system`; `phase3_edge/local.env` unverändert.
**Messung.** `pytest` 1983 grün, 0 rot (448,6 s, bereinigte Umgebung; `--collect-only` am Stand `bc5c613`: 1971, hier 1983 = 13 neue − 1 Anker-Fall des erledigten Schritts) · `doc_health` 0 · `ui_budget` 6/6 (238,1 / 74,0 / 253,2 KB). Darstellungs-Probe nicht gelaufen: kein Produktcode geändert.
**P11-33.** Sonnet 5.5, Effort high, Wanduhr 16:20–16:33 (2026-11-14), Eingriffe 0, kein Auslöser aus §2.3.
**Auffälligkeit.** Der Block "Current state" in der Wurzel-`CLAUDE.md` nennt noch "nächster Schritt B0.1"; außerhalb der erlaubten Pfade, nicht angefasst.
**Nächster Schritt.** Der Nikinger führt die Befehle aus (P11-3), kein Blocker für **B1.0** (Probe-Fundament, Claude Code).

## Session stopped — 2026-11-14 (B0.2 fertig: Baseline gemessen, keine Abweichung vom Rahmen §8)

**Ergebnis.** P11-2 ✅. Baseline am Stand `5e6a863` (vor dem Commit), Tabelle im Head unter "Baseline B0.2". Keine Zahl weicht von §8 ab, kein Befund.
**Messung.** `pytest` 1972 grün, 0 rot (460,3 s, bereinigte Umgebung) · `doc_health` 0 · `ui_budget` 6/6 (238,1 / 74,0 / 253,2 KB) · Darstellungs-Probe Chromium 151 und Firefox 153 je 26 rot von 62, 0 Abweichungen. Beleg-Neulauf änderte nur Zeitwerte, zurückgesetzt. Probe lief gleichzeitig zur Suite; beide grün.
**Geändert.** Nur Doku: Head (Modulstatus, Abnahme 2 ✅ von 34, Baseline-Tabelle), `anker.json` B0.2 erledigt, Größenangabe in `docs/INDEX.md`. Kein Code.
**P11-33.** Sonnet 5.5, Effort medium, Wanduhr 16:10–16:20 (2026-11-14), Eingriffe 0, kein Auslöser aus §2.3.
**Nächster Schritt.** **B0.3** (Probe-Instanz: Kopierskript, Staging-Platzhalter, Unit-Filter, sieben Befehle für den Nikinger), Startauftrag oben.

## Session stopped — 2026-11-14 (B0.1 fertig: Karte in zwei Dateien geteilt, Wächter mit Gegenproben, E6 nachgezogen)

**Ergebnis.** P11-1 ✅. `docs/INDEX.md` 37.956 → **10.149 B** (Grenze 32.960), neu `docs/INDEX_ABGESCHLOSSEN.md` (**32.577 B**, 📦-Kopf): elf Abschnitte verbatim per `move_sections.py` (Phase 10, 10.5, 8.6, 8.5, 9, 8, 7, 6, 6.5, Completed phases, Concept docs), Überschrift und Zeiger bleiben; `## `-Zeilen 15 (Karte 1: vier echte + elf Zeiger) und 11 (Karte 2). `doc_health._read_index_lines` liest beide Karten (zweite optional), `check_index_lines` nennt beide Dateien. Neu `phase11_editor/tests/test_index_karten.py` (Reserve, genau eine Zeile in einer Karte, `doc_health` liest beide; Gegenproben: in beiden, in keiner, je in einer, zweite Karte fehlt). `phase11_editor/SESSIONS_ARCHIVE.md` angelegt, Planungsblock rotiert (Skript).
**Wächter angepasst (mit Absicht, Plan: vorher auflisten).** `test_index_shortening` (Karte wird für den Rundeweg wieder zusammengesetzt) · `test_register_archive` (Zeile des Registers) · `test_doc_rotations` · `test_index_archive` (Zeiger-Tests lesen beide Karten) · `test_acceptance_numbers`: P9-3/V145 nennen die Größe der **ungeteilten** Karte (38.299 B) und sind jetzt wie P9-6 eingefrorene Momentaufnahmen. **Datierte Drift:** die Matrix selbst ist unverändert.
**E6.** `frontmatter.py`: zwei Kommentarzeilen, kein Code (`git diff --stat -- phase1_storage/storage` zeigt genau diese Datei); gleicher Nachsatz in `phase1_storage/CLAUDE.md` (B20). Wurzel-`CLAUDE.md`: Satz „L0 = zwei Dateien" (38.190 B).
**Haushalt-Befunde (Nr. 8).** a) `.claude/RESUME.md` fehlt, Ausnahme `doc_health.py:22` bleibt: No-Op · b) Alt-Benennung „Space-Server" = Gattungsname, `EXPECTED_VERSION=v3.0.1` gehört zu B17: No-Op · c) keine verwaisten Dateien; die fünf alten Branches sind seit 2026-11-14 gelöscht (lokal und `origin`): nichts mehr zu tun. Memory (`project_phase_status.md`, `MEMORY.md`) nachgezogen.
**Messung.** `pytest` 1972 grün, 0 rot (7:07 min, bereinigte Umgebung; der erste Lauf fand einen Wächter-Fehler an der Karten-Selbstzeile, behoben) · `doc_health` 0 · `ui_budget` 6/6 OK.
**P11-33.** Sonnet 5.5, Effort high, Wanduhr 15:49–16:12 (2026-11-14), Eingriffe 0, kein Auslöser aus §2.3.
**Nächster Schritt.** **B0.2** (Baseline messen), Startauftrag oben.

## Session stopped — 2026-11-14 (Planung P11 fertig: Plan in zwei Dateien, 111 Anker geprüft, nichts am Produkt gebaut)

**Ergebnis.** P11 ist geplant: Rahmen `docs/concepts/phase11_editor_plan.md` (Locks P11-A–W, Abnahme P11-1–34, `[VERIFY]` V220–V235, Bedarf an Eurofleet, Fehlbilder) und Schritte `docs/concepts/phase11_editor_plan_block1.md` (B0.1–B0.3, B1.0–B1.16, je mit Ankern, Tests, Rot-Probe und Startauftrag). 111 Anker in `anker.json`, jeder genau einmal (`scripts/plan_anker.py`, Wächter `tests/test_plan_anker.py`).
**Entschieden (Nikinger 2026-11-13).** Zuschnitt angenommen · CodeMirror 5 bleibt, Zeichen werden eingeklappt · Tabellen „wie in Excel" · Abnahmezeilen für die Writer-Optik · Ausführer: beide · Probe-Instanz als zweiter Dienst auf dieser VM, vor dem ersten Editor-Deploy · Deploy-Logik bleibt im Repo · E6–E9, E11, E12 nach Empfehlung · Feedback-Ablage nur für den Nikinger, auf der VM · Feedback 1/3/5 erst mit `v4.1.0` · INDEX dauerhaft teilen.
**Gemessen.** `main@1128fdb` (2026-11-12): `pytest` 1938 grün, 1 rot (die damals unversionierte Notiz) · `doc_health` 1 · `ui_budget` 6/6 (238,1 / 74,0 KB) · Darstellungs-Probe 26 rot von 62, beide Browser. Prototyp Einklappen (2026-11-13): Klick 19/19, Bytes gleich, 5,0–6,1 ms je Taste, Mausregel nötig; Raster machbar in beiden Browsern. Die Prototypen liegen nicht im Repo. Arbeitsbaum mit dem Plan (2026-11-14): `pytest` 1965 grün, 0 rot · `doc_health` 0.
**Abschluss-Durchgang (2026-11-14, Claude Code; die Planungssitzung endete am Limit vor dem Commit).** Am Code und an den npm-Quellen nachgeprüft und eingearbeitet: B0.3-Befehle (Update-Log-Gate der Probe-Instanz, `health_gate --current-link`, Unit-Filter statt Neuschreiben aller Units, `authctl.py invite <space>`) · CM5 verschmilzt gleiche `+`-Ursprünge binnen 1250 ms zu einem Undo-Schritt (`changeGeneration(true)`) · Esc und Link-Klick im Raster · überlappende Klapp-Bereiche werfen · `tabellen.js:175` gegen das `\n` am Ende der marked-Ausgabe · marked und `searchcursor` ohne Netz aus dem npm-Cache · zwei zahnlose Undo-Gegenläufe (B1.10, B1.12) über einen Ursprung ohne `+` scharf gemacht · B1.13 ausgeplant (der Glyphen-Teil braucht Netz) · Haushalt-Befunde in B0.1 Nr. 8 · `rotate_session_block.sh` braucht `SESSIONS_ARCHIVE.md` → B0.1 Nr. 9 · 22 neue Anker.
**Entschieden (Nikinger 2026-11-14).** Push von `7d0b592` · Lesart „wie in Excel" (P11-G) bestätigt · V227: dieselbe DEK-Datei bleibt · Regelkandidat „Sichtung zuerst als Bild an der Wegwerf-Instanz" kommt beim Closeout P11 in die Wurzel · B1.13: die zwei Font-Downloads sind freigegeben · Feedback 5 = Variante A (Kopf schwarz wie Liste und Rail, ohne Glas), am Vergleichsbild der Wegwerf-Instanz · alle fünf alten Branches gelöscht, lokal und auf `origin` (`hotfix-b1` steckt inhaltlich in `main`, die anderen waren gemergt oder überholt) · **C-Schritte baut Claude Code als Sonnet-5.5-Agenten, einzeln nacheinander, gestartet aus der Planungssitzung; Effort je Schritt, Standard medium, bis high freigegeben.**
**Advisor.** Planung: zwei Durchgänge als Review-Agent (Renderer zuerst, Zell-Bearbeitung im Quelltext, Zelle `gleichtext`). Abschluss-Durchgang ohne Advisor (Nikinger 2026-11-14).
**Mit diesem Commit.** Plan, Head, Anker-Werkzeug und Wächter, eurofleet-Notiz mit INDEX-Zeile, ROADMAP-Zeile P11, Wurzel-„Current state"; zwei alte Kartenzeilen verbatim ins Kürzungs-Archiv (die dauerhafte Lösung ist B0.1).
**Nächster Schritt.** **B0.1** (Claude Code), Startauftrag oben. Vorher beim Nikinger: den Bedarf an Eurofleet weiterreichen (Abschnitt „Offen beim Nikinger").

