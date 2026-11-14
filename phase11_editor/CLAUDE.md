---
status: live
purpose: Phase-11-Head — Modulstatus der Schritte B0.1–B1.16 und der Blöcke 2, 3, Z; Abnahmestand P11-1–34; offene Punkte beim Nikinger und bei Eurofleet; die Startaufträge im Wortlaut; genau ein Session-Block. Der Plan steht in zwei Dateien unter docs/concepts/.
read-when: Arbeiten in phase11_editor/ — zuerst lesen, zusammen mit dem Session-Block unten
detail: L2
up: ../ROADMAP.md
down:
  - ../docs/concepts/phase11_editor_plan.md          # 📕 Rahmen: Locks P11-A–W, Arbeitsregeln, Abnahme, [VERIFY], Bedarf an Eurofleet, Fehlbilder
  - ../docs/concepts/phase11_editor_plan_block1.md   # 📕 Block 0 + Block 1: Schritte, Anker, Tests, Startaufträge
  - anker.json                                       # die Anker des Plans, maschinenlesbar (P11-W)
  - ../docs/concepts/PHASE10_5_CLOSEOUT_HANDOVER.md  # 📕 Einstieg, Vormerkungen
  - ../docs/concepts/phase10_5_editor_4_1_plan.md    # 📗 Befunde F1–F14, Verträge §4
updated: 2026-11-14 (B1.2 gebaut: Plex Sans 16 px, Lesebreite 46rem, zwei Flächentöne, tote Teile weg, Randbefund behoben) | 2026-11-14 (B1.1 gebaut: drei Oberflächen-Punkte, Writer-Probe 42 rot von 54, Gegenläufe kippen genau) | 2026-11-14 (B0.3 gebaut: Kopierskript, Staging-Platzhalter, Unit-Filter, sieben Befehle im Head; P11-3 wartet auf den Nikinger) | 2026-11-14 (B0.2 gemessen: Baseline-Tabelle, P11-2 ✅) | 2026-11-14 (B0.1 gebaut: Modulstatus, P11-1 ✅, Eurofleet-Kenntnisnahme als drei Zeilen) | 2026-11-14 (Entscheidungen des Nikingers nachgetragen; Feedback 5 am Bild bestätigt, alle fünf alten Branches gelöscht; C-Schritte als Sonnet-5.5-Agenten) | 2026-11-14 (Abschluss-Durchgang vor dem ersten Commit: 111 Anker, B0.3-Befehle korrigiert, neue Fallen in B1.3/B1.6/B1.9/B1.12–B1.16) | 2026-11-13 (angelegt — Planungssitzung P11: Plan in zwei Dateien, 89 Anker geprüft, nichts am Produkt gebaut)
---
# Phase 11 — Editor in Writer-Optik

> **Auftrag:** der Editor sieht aus wie ein Word- oder Writer-Dokument, die Datei bleibt Markdown. Tabellen bearbeitet man
> wie in Excel. Danach folgt die Oberfläche festen Regeln. Block 1 wird als **`v4.1.0`** ausgeliefert; Zwischenstände gehen
> nur auf die Probe-Instanz. **Stand: B1.2 gebaut (Schrift der Lesesicht, Lesebreite, zwei Flächentöne); B1.1 Ladeansicht, Rail-Fußzeile, Listenkopf; B1.0 Writer-Probe steht; B0.3 Code ✅, Ausführung beim Nikinger; am Produkt ist nichts gebaut.**

## Modulstatus

| Schritt | Inhalt | Wer | Status |
|---|---|---|---|
| B0.1 | Haushalt: INDEX teilen, Doku-Code-Durchgang | Claude Code | ✅ 2026-11-14 |
| B0.2 | Baseline der Aufzeichnung | Claude Code | ✅ 2026-11-14 |
| B0.3 | Probe-Instanz (zweiter Dienst auf dieser VM) | Claude Code + Nikinger | Code ✅ 2026-11-14, Ausführung beim Nikinger (Befehle unten) |
| B1.0 | Probe-Fundament, kein Produktcode | Claude Code | ✅ 2026-11-14 |
| B1.1 | Oberfläche: Ladeansicht, Rail, Listenkopf 🖼 | Claude Code | ✅ 2026-11-14 |
| B1.2 | Typografie und Flächen 🖼 | Claude Code | ✅ 2026-11-14 |
| B1.3 | Renderer-Fassade und Sicherheit (marked 18.1.3) | Ausführer | ⬜ |
| B1.4 | Erweiterungen und Konformität | Ausführer | ⬜ |
| B1.5 | Editor-Modus = Wahrheit | Ausführer | ⬜ |
| B1.6 | Einklappen I: Inline | Claude Code | ⬜ |
| B1.7 | Einklappen II: Blockmarker, Listen, Kästchen 🖼 | Claude Code | ⬜ |
| B1.8 | Listen und Tasten | Ausführer | ⬜ |
| B1.9 | Raster I: Zelle wählen und bearbeiten 🖼 | Claude Code | ⬜ |
| B1.10 | Raster II: Struktur | Ausführer | ⬜ |
| B1.11 | Raster III: Bereich und Zwischenablage | Ausführer | ⬜ |
| B1.12 | Suchen und Ersetzen | Ausführer | ⬜ |
| B1.13 | Komfort und Glyphen (streichbar) | Ausführer | ⬜ |
| B1.14 | Darstellungs-Gate | Claude Code | ⬜ |
| B1.15 | Sichtung auf der Probe-Instanz, echte Daten 🖼 📊 | Claude Code + Nikinger | ⬜ |
| B1.16 | Release `v4.1.0` | Claude Code + Nikinger | ⬜ |
| Block 2 | Oberfläche nach Regeln; Feedback-Knopf | offen | ⬜ (Anker plant eine eigene Sitzung nach `v4.1.0`) |
| Block 3 | Review-Rest (B14, B16, B17, B21, `ev=tool`), B12 messen | Ausführer | ⬜ |
| Z | Closeout P11 | Claude Code + Nikinger | ⬜ |

🖼 = Bildurteil nur durch Claude Code oder den Nikinger · 📊 = hängt an der Form echter Daten.

## Deploy-Tabelle

| # | Version | SHA | `health_gate` | Ausgabe |
|---|---|---|---|---|
| — | `v4.0.2` | `d2ca573` | 8/9 am Folgetag (Datumsartefakt) | live seit 2026-11-06; ein Lauf ohne `--require-todays-update-log` steht aus |
| G | `v4.1.0` | — | — | nach B1.15; Ablauf Plan §2.4, die Probe-Instanz zuerst |

## Abnahmestand

**34 Zeilen** (P11-1–34), Kriterien wortgleich im Plan §4. Zählregel: ✅ erfüllt mit Beleg · ⚠️ erfüllt in anderer Form ·
⬜ offen. **Summe: 7 ✅ · 0 ⚠️ · 27 ⬜ (von 34).**

| # | Kurz | Stand | # | Kurz | Stand |
|---|---|---|---|---|---|
| 1 | INDEX dauerhaft entlastet | ✅ 10.149 B (≤ 32.960), `test_index_karten.py` | 18 | Tabelle nie breiter als der Container | ✅ `tabelle_breite` grün, beide Browser |
| 2 | Baseline im Head | ✅ Tabelle "Baseline B0.2" | 19 | Suchen und Ersetzen | ⬜ |
| 3 | Probe-Instanz läuft | ⬜ Befehle im Head, Ausführung beim Nikinger | 20 | Ladeansicht ohne alte Notiz | ✅ `ladeansicht` grün, beide Browser |
| 4 | Eine Wahrheit, GFM ≥ 95 % | ⬜ | 21 | Rail-Fußzeile fest | ✅ `rail_fest` grün, beide Browser |
| 5 | Sicherheit zweischichtig | ⬜ | 22 | Zwei Flächentöne; Listenkopf | ✅ `flaechen` und `listenkopf` grün, beide Browser |
| 6 | Editor-Modus ohne Widersprüche | ⬜ | 23 | Byte-Vertrag V1–V8 | ⬜ |
| 7 | Schrift wie die Lesesicht | ✅ `schrift` grün, beide Browser | 24 | Budget, drei Korridore | ⬜ |
| 8 | Keine Zeichen außerhalb des Cursor-Elements | ⬜ | 25 | Darstellungs-Gate | ⬜ |
| 9 | Editor-Text = Lesesicht-Text | ⬜ | 26 | **Sichtung mit echten Notizen** | ⬜ |
| 10 | Klick 100 %, Doppelklick, Ziehen | ⬜ | 27 | Live `v4.1.0` | ⬜ |
| 11 | Grenzen, 20 × Undo/Redo | ⬜ | 28 | Komfort und Glyphen (streichbar) | ⬜ |
| 12 | Tastenkosten ≤ 8 ms | ⬜ | 29 | Regelwerk und Regel-Probe | ⬜ |
| 13 | Kästchen, Punkt, Ebenen | ⬜ | 30 | Feedback-Ablage ohne Leseweg | ⬜ |
| 14 | Listen und Tasten | ⬜ | 31 | Review-Rest | ⬜ |
| 15 | Raster: Zelle | ⬜ | 32 | B12 gemessen | ⬜ |
| 16 | Raster: Struktur | ⬜ | 33 | Trailer und Ausführer-Daten | ⬜ |
| 17 | Raster: Bereich, Zwischenablage | ⬜ | 34 | Closeout | ⬜ |

## Offen beim Nikinger

- **Bedarf an Eurofleet weiterreichen** (Plan §5; zuerst Kontextgrenze und Kontingent vor B1.3, `tailscale serve` mit B0.3): `tailscale serve` für die Probe-Instanz · Kontextgrenze ≤ 200.000 für die MiniMax-Modelle · Kontingent-Auskunft · optional Wächter, Deploy-Bündel, WebKit-Bibliotheken.
- **B0.3: Probe-Instanz einrichten — sieben Schritte, `sudo` nur in ii und iv.** Kosten: keine. Alles im Repo-Wurzelverzeichnis
  `/home/savefyx/dev/savefxy`, in dieser Reihenfolge. Die Produktion bleibt unberührt: `sharefyx-mcp.service` wird weder neu
  geschrieben noch gestartet (Unit-Filter), die zwei PID-Zeilen belegen es. Platz: ≈ 310 MB je Release, `deploy.sh` behält fünf.

  **0. Vorher, kein eigener Befehl: Haupt-PID der Produktion merken** (Plan: „vor ii"; die sieben Befehle sind i–vii).
  ```
  systemctl show -p MainPID sharefyx-mcp.service
  ```
  **i. Zwei Zeilen in `phase3_edge/local.env`** (maschinenlokal, nicht im Repo; das führende `\n` schützt vor fehlendem Zeilenende):
  ```
  printf '\nSTAGING_REPO_ROOT=/opt/sharefyx/staging\nSTAGING_VENV=/opt/sharefyx/staging/.venv\n' >> phase3_edge/local.env
  ```
  **ii. Nur die Staging-Unit rendern** (`sudo`; mit Argument läuft kein `enable --now sharefyx-mcp.service`):
  ```
  sudo phase3_edge/scripts/install_units.sh sharefyx-staging.service
  ```
  **iii. Daten kopieren** (echt → Kopie, bricht ab bei gleichem Pfad, Ziel ohne `-staging` oder fehlender Quelle; Ausgabe: eine JSON-Zeile mit der Zahl der `.md` in Quelle und Ziel, beide gleich):
  ```
  SHAREFYX_DATA_ROOT=/home/savefyx/savefyx-data SHAREFYX_STAGING_DATA_ROOT=/home/savefyx/savefyx-data-staging phase11_editor/scripts/probe_instanz_kopie.sh
  ```
  **iv. Auf die Probe-Instanz deployen** (`sudo` nur für `systemctl`; bewusst **ohne** `SHAREFYX_DATA_ROOT`, sonst bündelt der Deploy vorab die echten Daten; ≈ 10 min, die Release-Tests laufen mit; der Neustart lädt die Kopie mit frischem Index; `SHAREFYX_ALLOW_STALE_UPDATELOG=1` nur hier, nie für die Produktion):
  ```
  SHAREFYX_RELEASES_DIR=/opt/sharefyx/staging-releases SHAREFYX_CURRENT_LINK=/opt/sharefyx/staging SHAREFYX_SERVICE=sharefyx-staging SHAREFYX_PORT=8766 SHAREFYX_ALLOW_STALE_UPDATELOG=1 SHAREFYX_SYSTEMCTL="sudo systemctl" phase5_ui/scripts/deploy.sh main
  ```
  **v. Gate gegen Port 8766** (`<v>` = Badge `.rail__version` in `phase5_ui/webui/static/app.html`, derzeit `v4.0.2`; `<sha>` = das Feld `sha` der JSON-Zeile aus iv; ohne `--current-link` prüfte das Skript das Release der Produktion und meldete grün für das falsche):
  ```
  phase8_5_picker_release/scripts/health_gate.sh --port=8766 --current-link=/opt/sharefyx/staging --expected-version=<v> --expected-sha=<sha>
  ```
  **vi. Konto anlegen** (erst **nach** dem ersten Start, `StateDirectory` legt den Ordner an; `<space>` ist positional; Ergebnis ist ein Einladungslink, kein Secret im Repo):
  ```
  SPACE_AUTH_DB=/var/lib/sharefyx-staging/auth.sqlite3 SPACE_PUBLIC_BASE_URL=<Adresse der Probe-Instanz> /opt/sharefyx/staging/.venv/bin/python /opt/sharefyx/staging/phase4_auth/scripts/authctl.py invite <space>
  ```
  **vii. Im Tailnet freigeben, nie öffentlich** (`tailscale serve` für Port 8766, **nie** `tailscale funnel`; die genaue Zeile steht bewusst nicht hier, weil V226 offen ist: das richtet der Nikinger oder Eurofleet ein, Bedarf 1, kein Agent) — danach die Haupt-PID erneut lesen, sie muss mit Schritt 0 übereinstimmen:
  ```
  systemctl show -p MainPID sharefyx-mcp.service
  ```
  **Abnahme P11-3:** Gate grün gegen 8766 · Anmeldung mit dem Staging-Konto · Zahl der Items = Zahl der Quelle · von außerhalb des Tailnets nicht erreichbar · gleiche Haupt-PID wie in Schritt 0. Rot-Gegenprobe: `health_gate --port=8766` **vor** iv ist rot (nichts läuft). „Staging zeigt alte Daten" ist kein Fehler: kopiert wird nur auf Befehl, erst der Neustart (iv) lädt den neuen Index; ein Produktionskonto gibt es dort nicht (eigene `auth.sqlite3`, derselbe DEK, V227).
- **Aus dem Closeout offen:** `health_gate` für `v4.0.2` ohne `--require-todays-update-log` · die Termine BT-5, AL-1 Zeile 15, AL-2/AL-6, AL-4, V203 (Handover §8 Nr. 10).
- **Später zu entscheiden:** Version für Block 2/3 · marked 18.2.0 nur bei Sicherheitsfix (V220) · die vier Storage-Befunde B11, B13, B19, B22.

## Offen bei Eurofleet

Die acht Bedarfe mit Termin stehen im Plan §5. Dazu aus dem Closeout §6 Nr. 15, nur zur Kenntnis (kein Code):

- Ollama braucht ein abgeleitetes Modell mit `num_ctx 16384`.
- `opencode run` liest stdin: mit `</dev/null` aufrufen.
- `/tmp/opencode` regelmäßig räumen.

## Baseline B0.2

Gemessen am Stand `5e6a863` (nach B0.1, vor dem B0.2-Commit), 2026-11-14, bereinigte Umgebung, Wegwerf-Instanz. Gegen Rahmen §8: **keine Abweichung**.

| Messung | Wert | Rahmen §8 |
|---|---|---|
| `pytest` | **1972 grün, 0 rot** (460,3 s; lief parallel zur Probe) | 1939 + neue Wächter grün, 0 rot ✓ |
| `doc_health` | **0 Befunde** | 0 ✓ |
| `ui_budget` | **6/6 OK**: Liste roh 28,7 von 64 KB · Liste gzip 1,4 von 12 KB · Einzel-Item 0,7 von 8 KB · Erstaufruf 238,1 von 250 KB · Editor nachgeladen 74,0 von 80 KB · bis interaktiv 253,2 von 400 KB | 6/6, 238,1 / 74,0 / 253,2 ✓ |
| Darstellungs-Probe `--browser=beide` | Chromium 151.0.7922.34 **26 rot von 62**, Firefox 153.0 **26 rot von 62**, je 0 Abweichungen vom Stand S2 | 26 von 62, 0 ✓ |

Neulauf der Probe: im Beleg `p105_ed41_darstellung_s2.json` änderten sich nur Zeitwerte (Median, p95, Zeichenzeiten), per `git checkout` zurückgesetzt.

## Startaufträge

**Rahmen (vor jeden Schritt-Auftrag setzen, `<Schritt>` ersetzen):**

> Du arbeitest im Repo `savefxy` an **Phase 11, Schritt `<Schritt>`**. Lies in dieser Reihenfolge: den Session-Block in
> `phase11_editor/CLAUDE.md`; `docs/concepts/phase11_editor_plan.md` §0, §2 und §7 ganz; in
> `docs/concepts/phase11_editor_plan_block1.md` **nur** den Abschnitt `## <Schritt>`. Begrenze jede Shell-Ausgabe mit
> `| cut -c1-240`. Rufe zuerst `.venv/bin/python phase11_editor/scripts/plan_anker.py <Schritt>` auf. Baue **genau diesen
> Schritt** in **einer** Sitzung (Kontext höchstens 200.000 Tokens; bei 150.000 ohne Abschluss: Schnitt und Übergabe).
> Tests nur mit bereinigter Umgebung (§2.1 Nr. 3). Nur Wegwerf-Instanzen, Stopp über die PID-Datei; kein `sudo`, kein
> `systemctl`, kein Push, kein Deploy. Ein Commit am Ende nach §2.1 Nr. 5, mit deinem Modell-Trailer. Bei einem Auslöser aus
> §2.3: Stopp und Meldung im Session-Block. Der Schritt-Auftrag folgt.

**Schritt-Aufträge** (wortgleich im Plan, je am Ende des Schritts):

- **B0.1:** Teile die Doku-Karte in `docs/INDEX.md` und `docs/INDEX_ABGESCHLOSSEN.md`, lehre `doc_health.py` beide Dateien, baue den Wächter mit Gegenproben, zieh E6 als Kommentar nach und leg `phase11_editor/SESSIONS_ARCHIVE.md` an, bevor du den Planungsblock rotierst. Fertig, wenn `docs/INDEX.md` ≤ 32.960 B ist, `doc_health` 0 meldet und die volle Suite grün ist.
- **B0.2:** Miss die Baseline nach B0.1 (Suite, `doc_health`, `ui_budget`, Darstellungs-Probe beide Browser) und trag Zahlen und SHA in den Head ein. Jede Abweichung vom Rahmen §8 ist ein Befund.
- **B0.3:** Baue das Kopierskript mit seinen drei Abbrüchen, die zwei Staging-Platzhalter und den Unit-Filter in `install_units.sh` samt Tests. Schreib die sieben Befehle für den Nikinger in der Reihenfolge des Plans vollständig in den Head. Führe selbst nichts aus, was `sudo` braucht.
- **B1.0:** Baue Korpus, Spec und Writer-Probe nach den verbindlichen Messmethoden; kein Produktcode. Fertig, wenn die Probe in Chromium und Firefox läuft, die Basislinie mit der Spec übereinstimmt (0 Abweichungen) und der Selbsttest genau eine Zelle kippt.
- **B1.1:** Baue die drei Oberflächen-Punkte: neutrale Ladeansicht beim Notizwechsel, feste Rail-Fußzeile mit „Alle Items", Listenkopf im Ton seiner Fläche. Fertig, wenn `ladeansicht`, `rail_fest`, `listenkopf` in beiden Browsern grün sind, jeder der drei Gegenläufe genau seine Zelle kippt und drei Vorher/Nachher-Bilder im Session-Block genannt sind.
- **B1.2:** Stell den Editor auf das typografische System der Lesesicht (Plex Sans 16 px, Überschriften 22/18/16, Code Mono), gib Editor und Lesesicht eine gemeinsame Lesebreite, reduziere die Editor-Flächen auf zwei Töne und räum die toten Teile ab. Fertig, wenn `schrift`, `flaechen`, `tabelle_breite` grün sind, `klick30` 100 % bleibt und die Bilder im Session-Block stehen.
- **B1.3:** Vendore marked 18.1.3 (SHA-256 im Plan), bau `js/markdown.js` zur Fassade um (`ensureRenderer`, `markdownToHtml`, `blockRanges`), ersetze das Vor-Escapen durch den HTML-Token-Override (SI1) und erweitere den Sanitizer (SI2), teile das Budget in drei Korridore. Fertig, wenn die Darstellungs-Probe im Stand S3a `html_als_text` und `keine_aktiven` grün zeigt, beide Gegenläufe genau ihre Zelle kippen und `ui_budget` alle Zeilen OK meldet.
- **B1.4:** Bau die marked-Erweiterungen (Format inline und Block, Fußnoten ohne IDs) und die Overrides, stell das Tabellen-Widget auf `blockRanges` der Fassade um, extrahiere die GFM-Beispiele einmal als Fixture und ergänze den einen Satz in `_FORMAT_HINT`. Fertig, wenn im Stand S3b `konformitaet` ≥ 95 % ist, alle `l_*`-Zellen grün sind und die drei Gegenläufe genau ihre Zellen kippen.
- **B1.5:** Stell den CM5-Modus auf GFM (durchgestrichen, Aufgaben, kein xml), gib dem Editor ein eigenes Theme mit Kontrast ≥ 4,5 : 1, lass den Overlay Codespans auslassen, versteck `:::` nur bei gültigem Block und zieh die Kästchen-Regel auf GFM. Fertig, wenn im Stand S4 alle `konflikt_*`, `kontrast` und `e_durchgestrichen` grün sind und die drei Gegenläufe genau ihre Zellen kippen.
- **B1.6:** Bau `js/editor/marken.js`: Inline-Paare und Format-Formen werden per `markText` eingeklappt und nur aufgedeckt, solange der Cursor das Element berührt; Maus erst 450 ms nach dem Loslassen; Buchführung nur über `cm.findMarks`. Fertig, wenn `klick30`, `doppelklick`, `dreifachklick`, `ziehen`, `grenzen`, `undo20` in beiden Browsern grün sind, `tastenkosten` ≤ 8 ms ist und die drei Gegenläufe genau ihre Zellen kippen.
- **B1.7:** Erweitere `marken.js` zum einen Zeilenbauer: Überschrift- und Zitatzeichen, Listenpunkt als Widget mit Ebenen-Einzug, Kästchen aus `editor.js` übernommen, Code- und Trennlinien als Zeilenklassen. Fertig, wenn `marker_eingeklappt`, `kante`, `gleichtext`, `listenpunkt`, `ebenen`, `kaestchen` grün sind, `tastenkosten` ≤ 8 ms bleibt, die vier Gegenläufe genau ihre Zellen kippen und die Bilder im Session-Block stehen.
- **B1.8:** Bau `js/editor/tasten.js` mit den Listen- und Tastenregeln des Plans und ergänze die Knöpfe Durchgestrichen und Aufgabe. Fertig, wenn alle `liste_*`- und `taste_*`-Zellen in beiden Browsern grün sind und jeder Gegenlauf genau seine Zelle kippt.
- **B1.9:** Bau `js/editor/raster.js`: Zellcursor, Pfeile, Tippen ersetzt, F2/Enter/Doppelklick bearbeiten den Quelltext der Zelle in einem Eingabefeld, Enter und Tab schreiben per `replaceRange` genau diese Zelle, Esc verwirft, Rückfall auf den Rohtext bei abweichender Zellzahl. Fertig, wenn alle `raster_*`-Zellen und `bytes_zelle` in beiden Browsern grün sind, die sechs Gegenläufe genau ihre Zellen kippen und drei Bilder im Session-Block stehen.
- **B1.10:** Erweitere das Raster um die Strukturbefehle des Plans, je als ein Undo-Schritt, mit einer kleinen Leiste über der gewählten Tabelle. Fertig, wenn jede `raster_op_*`-Zelle den erwarteten Body-Diff zeigt und jeder Gegenlauf genau seine Zelle kippt.
- **B1.11:** Bau Bereichsauswahl, Kopieren als TSV und Einfügen von TSV und HTML-Tabellen (nur Text) ins Raster. Fertig, wenn die vier `raster_ablage_*`-Zellen grün sind und der Gegenlauf `html_als_markup` genau seine Zelle kippt.
- **B1.12:** Vendore `searchcursor` 5.65.16 und bau `js/editor/suche.js` mit eigenem Feld: Suchen, Ersetzen, Alle ersetzen als ein Undo-Schritt. Fertig, wenn die vier `suche_*`-Zellen grün sind und der Gegenlauf genau seine Zelle kippt.
- **B1.13:** Bau `js/editor/komfort.js` mit Gliederung, Zählung, Strg/Cmd+Klick auf Links (mit Rückfrage) und dem Zeilenvergleich im Konfliktdialog; den Glyphen-Teil (Download freigegeben 2026-11-14) baut Claude Code. Fertig, wenn `gliederung` und `link_folgen_fragt` grün sind, beide Gegenläufe genau ihre Zelle kippen und `ui_budget` alle Zeilen OK meldet.
- **B1.14:** Schließ das Darstellungs-Gate: jede Zelle beider Proben bekommt einen Gegenlauf, der genau sie kippt; bau den Katalog-Wächter und den optionalen statischen Check in `health_gate.sh`; trag den Deploy-Ablauf in den Head ein. Fertig, wenn beide Proben in beiden Browsern grün sind und jeder Gegenlauf `kippt_genau` meldet.
- **B1.15:** Begleite die Sichtung des Nikingers auf der Probe-Instanz: bereite die Befehle vor, nimm jeden Fund als nachgebaute Fixture mit Zelle auf und behebe ihn. Fertig, wenn der Nikinger P11-26 abnimmt.
- **B1.16:** Bereite das Release `v4.1.0` nach §2.4 vor (D0–D3) und lies nach dem Deploy des Nikingers die echte `health_gate`-Ausgabe in den Session-Block. Du deployst nicht selbst.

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
