---
status: live
purpose: L0 map of every project .md — one line each; start navigation here
read-when: locating any doc, or deciding whether a file is worth reading at all
detail: L0
up: ../CLAUDE.md
down: every project doc (that is the point)
updated: 2026-11-15 (P11 B1.2b: Größenangaben nachgezogen) | 2026-11-14 (P11 B1.2: Größenangaben nachgezogen) | 2026-11-14 (P11 B1.1: Größenangaben nachgezogen) | 2026-11-14 (P11 B0.3: Größenangaben Head und Session-Archiv nachgezogen) | 2026-11-14 (P11 B0.1: Karte **dauerhaft in zwei Dateien** — die Abschnitte der abgeschlossenen Phasen stehen verbatim in `docs/INDEX_ABGESCHLOSSEN.md`, hier bleiben Überschrift und Zeiger; neue Zeile für die zweite Karte und für `phase11_editor/SESSIONS_ARCHIVE.md`) | 2026-11-13 (P11 geplant: Abschnitt „Phase 11" mit vier Zeilen; zwei Kartenzeilen gekürzt, Volltext im Kürzungs-Archiv) | ältere Einträge: docs/INDEX_UPDATES_ARCHIVE.md
---
# Doc Index (L0)

> **The layer model** (full spec: [DOC_LAYERS_CONVENTION.md](./DOC_LAYERS_CONVENTION.md)):
> **L0** = this index **plus** [`INDEX_ABGESCHLOSSEN.md`](./INDEX_ABGESCHLOSSEN.md) (zwei Dateien seit 2026-11-14, P11 B0.1: hier die laufende Phase, dort die abgeschlossenen — jede `.md` hat genau eine Zeile in genau einer von beiden) · **L1** = a living doc's ≤15-line header card (read via `Read` with
> `limit: 15` — decide from the card whether to descend, follow its `up:`/`down:` links to hop) ·
> **L2** = lean living bodies (≤40KB) · **L3** = archives & dated snapshots, read only when auditing.
>
> **Maintenance:** new .md file ⇒ add one line here (closed phases: in `INDEX_ABGESCHLOSSEN.md`) in the same commit. Sizes are approximate.
> Oversize check: `find . -name "*.md" -not -path "./.agents/*" -not -path "*/.pytest_cache/*" -size +40k`
> — every hit must be a 📕/📦, never a 📗/🔄.
>
> **Ausnahmen** (vier Stellen, korrekt so): Harness-Dateien · Test-Fixtures (Card bräche
> den Byte-Vergleich) · maschinell geparste Dateien (z. B. `docs/UPDATE_LOG.md`) ·
> Vendor-/Lizenztext. Details: Plan §1.3.
>
> Glyphs: 🔄 active-phase · 🟡 code-complete, nicht live-bewiesen (Phasenstatus, wie in `ROADMAP.md`) ·
> 📗 live (maintained) · 📕 snapshot (dated, **never edit**) · 📦 archive (verbatim history).
> Für die Oversize-Regel oben zählt 🟡 wie 📗/🔄: ein 🟡-Dokument darf den Softcap nicht reißen.

## Root & governance

- [docs/INDEX.md](./INDEX.md) — 🔗 **diese Karte** (L0) · **10.393 B — unter dem 40-KiB-Softcap** (V145 ✅) · die Karten-Chronik steht in `docs/INDEX_ENTRIES_ARCHIVE.md` · **Nachtrag: `docs/INDEX_ENTRIES_ARCHIVE.md`**
- [docs/INDEX_ABGESCHLOSSEN.md](./INDEX_ABGESCHLOSSEN.md) — 📦 **32.577 B** · L0, Teil 2 (diese Karte ist Teil 1, laufende Phase; Grenze 32.960 B): die Kartenzeilen aller abgeschlossenen Phasen (P1–P10.5), verbatim aus dieser Karte; jede `.md` steht in genau einer der beiden Karten (P11 B0.1)
- [CLAUDE.md](../CLAUDE.md) — 📗 **38743 B** (vor der Rotation 114.771 B) · Wurzel-Regelwerk: Kernprinzip der dumme Server, **neun Hard Rules**, Working style, Doku-Hygiene und **Current state** (Session-Bloecke, newest-first, **kein** Ein-Block-Limit — P9-A). **Nachtrag: `docs/INDEX_ENTRIES_ARCHIVE.md`**
- [README.md](../README.md) — 📗 ~7KB · human overview + machine setup (venv, keyring, run, smoke test); **Nachtrag: `docs/INDEX_ENTRIES_ARCHIVE.md`**
- [ROADMAP.md](../ROADMAP.md) — 📗 **28744 B** · Phasen 1–11, Scope, Status (LG-6: Phase 8.5 → `ROADMAP_ARCHIVE.md`) · **Nachtrag: `docs/INDEX_ENTRIES_ARCHIVE.md`**
- [docs/ROADMAP_ARCHIVE.md](./ROADMAP_ARCHIVE.md) — 📦 **11.544 B** · abgeschlossene Roadmap-Abschnitte, verbatim
- [docs/ROADMAP_UPDATES_ARCHIVE.md](./ROADMAP_UPDATES_ARCHIVE.md) — 📦 **14.371 B** · L3: `updated:`-Kette von `ROADMAP.md`, verbatim (2026-10-07)
- [docs/DOC_LAYERS_CONVENTION.md](./DOC_LAYERS_CONVENTION.md) — 📗 ~5KB · Doc-Layers-Spec (v1, 2026-07-06) · **byte-identische Kopie aus dem Trading-Bot-Repo — nicht projektspezifisch anpassen, sonst divergieren zwei Kopien derselben Regel**
- [docs/concepts/sichtpruefung_automation_conventions.md](./concepts/sichtpruefung_automation_conventions.md) — 📗 **21.765 B** · Konventionen der Sichtprüfungs-Automatisierung · **Nachtrag: `docs/INDEX_ENTRIES_ARCHIVE.md`**
- [docs/concepts/sichtpruefung_automation_tooling.md](./concepts/sichtpruefung_automation_tooling.md) — 📗 ~26KB · **Nachtrag: `docs/INDEX_ENTRIES_ARCHIVE.md`**
- [docs/concepts/launch_film_learnings.md](./concepts/launch_film_learnings.md) — 📗 **6249 B** · Rezept + Lehren des Launch-Films v4.0.0 (Stil, den der Nikinger abnahm; Fallen) — zuerst lesen vor jedem neuen Film
- [docs/PROMPTS.md](./PROMPTS.md) — 📗 **31742 B** · fünf Workflow-Prompts (Start, Kickoff, Abschluss, Review, Addon); **Nachtrag: `docs/INDEX_ENTRIES_ARCHIVE.md`**

## Phase 11 — 🔄 geplant 2026-11-13 (Editor in Writer-Optik; B0.1 erledigt, nächster Schritt B0.2)

- [phase11_editor/CLAUDE.md](../phase11_editor/CLAUDE.md) — 🔄 21.984 B · Head: Modulstatus, Abnahme P11-1–34, Startaufträge
- [phase11_editor/SESSIONS_ARCHIVE.md](../phase11_editor/SESSIONS_ARCHIVE.md) — 📦 23.096 B · ältere Session-Blöcke des Phase-11-Heads, verbatim, newest-first
- [docs/concepts/phase11_editor_plan.md](./concepts/phase11_editor_plan.md) — 📕 ~37KB · Plan P11, Rahmen: Locks P11-A–W, Abnahme, [VERIFY] ab V220
- [docs/concepts/phase11_editor_plan_block1.md](./concepts/phase11_editor_plan_block1.md) — 📕 ~73KB · Plan P11, Block 0 + 1: Schritte, Anker, Startaufträge
- [docs/concepts/eurofleet_stand_2026-11-08.md](./concepts/eurofleet_stand_2026-11-08.md) — 📗 ~8KB · Notiz von eurofleet: Ausführer, Kontingent, Harness

## Phase 10 — ✅ abgeschlossen 2026-10-20 (Bestandsaufnahme, kein Produktcode; Plan P10.5)
> **Verbatim verschoben** nach `INDEX_ABGESCHLOSSEN.md` (`scripts/move_sections.py`) — dort unter derselben Überschrift.

## Phase 10.5 — ✅ abgeschlossen 2026-11-07 (Finishing; live v4.0.2; Einstieg P11: Handover unten)
> **Verbatim verschoben** nach `INDEX_ABGESCHLOSSEN.md` (`scripts/move_sections.py`) — dort unter derselben Überschrift.

## Phase 8.6 — ✅ abgeschlossen 2026-09-19 (UI-Politur, live `v3.0.2`; zwei Pläne)
> **Verbatim verschoben** nach `INDEX_ABGESCHLOSSEN.md` (`scripts/move_sections.py`) — dort unter derselben Überschrift.

## Phase 8.5 — ✅ abgeschlossen 2026-09-09 (Link-Picker-Politur, live `v3.0.2`)
> **Verbatim verschoben** nach `INDEX_ABGESCHLOSSEN.md` (`scripts/move_sections.py`) — dort unter derselben Überschrift.

## Phase 9 — ✅ abgeschlossen 2026-10-08 (Härtung: acht Steps + sieben Blöcke, live `v3.1.4`)
> **Verbatim verschoben** nach `INDEX_ABGESCHLOSSEN.md` (`scripts/move_sections.py`) — dort unter derselben Überschrift.

## Phase 8 — ✅ abgeschlossen 2026-09-08 (UI-Neuanstrich v3, Verknüpfungs-Graph)
> **Verbatim verschoben** nach `INDEX_ABGESCHLOSSEN.md` (`scripts/move_sections.py`) — dort unter derselben Überschrift.

## Phase 7 — ✅ abgeschlossen (Space-Verwaltung, Mehrfachauswahl; live `e88a624`)
> **Verbatim verschoben** nach `INDEX_ABGESCHLOSSEN.md` (`scripts/move_sections.py`) — dort unter derselben Überschrift.

## Phase 6 — 🟡 code-complete, nicht live-bewiesen (Freigaben, Ordner, Werkzeuge)
> **Verbatim verschoben** nach `INDEX_ABGESCHLOSSEN.md` (`scripts/move_sections.py`) — dort unter derselben Überschrift.

## Phase 6.5 — 🟡 code-complete, 13/14 live bestanden (Werkzeug-Ergonomie)
> **Verbatim verschoben** nach `INDEX_ABGESCHLOSSEN.md` (`scripts/move_sections.py`) — dort unter derselben Überschrift.

## Completed phases
> **Verbatim verschoben** nach `INDEX_ABGESCHLOSSEN.md` (`scripts/move_sections.py`) — dort unter derselben Überschrift.

## Concept docs (📕 snapshots — the plan a phase was built from)
> **Verbatim verschoben** nach `INDEX_ABGESCHLOSSEN.md` (`scripts/move_sections.py`) — dort unter derselben Überschrift.

## Project-wide session log (Wurzel-Current-State-Archiv)

- [docs/INDEX_ENTRIES_ARCHIVE.md](./INDEX_ENTRIES_ARCHIVE.md) — 📦 **46.456 B** · L3-Archiv der **datierten Nachträge aus den Einträgen dieser Karte**, verbatim, ein Abschnitt je Karte in der Reihenfolge der Karte (nicht newest-first). **Regel:** eine Kartenzeile bekommt **keinen** datierten Nachtrag mehr (`test_no_entry_line_carries_a_dated_addendum_any_more`) — die Karte ist **Stand**, das Archiv ist **Chronik**
- [docs/INDEX_KURZUNG_ARCHIVE.md](./INDEX_KURZUNG_ARCHIVE.md) — 📦 **15248 B** · L3-Archiv der aus der Karte gekürzten Texte — die acht Abschnittsköpfe und sechs Kartenzeilen-Chroniken, verbatim (zuletzt 2026-11-01, P10.5-2-Luft); die Karte trägt wieder Stand, dieses Archiv die Chronik des Kürzens

- [docs/INDEX_UPDATES_ARCHIVE.md](./INDEX_UPDATES_ARCHIVE.md) — 📦 **28.724 B** · L3-Archiv der `updated:`-Kette **dieser** Datei, verbatim, newest-first (erste Rotation 2026-09-19); **Nachtrag: `docs/INDEX_ENTRIES_ARCHIVE.md`**
- [docs/PROJECT_SESSION_LOG.md](./PROJECT_SESSION_LOG.md) — 📦 **271108 B** (vor der 24-Block-Rotation 101.450 B) · L3-Archiv der historischen `[YYYY-MM-DD]`-Session-Bloecke aus `CLAUDE.md` §Current state, newest-first, plus §Frontmatter-Archiv (die `updated:`-Kette der Wurzel-`CLAUDE.md`, 28 Eintraege, verbatim seit 2026-09-13). Wer die Chronik einer alten Phase sucht, faengt hier an, nicht im Wurzel-Head

## Referenzmaterial (nicht Teil des Plan/Konzept/Handover-Trios)

- [screenshots_latest/](../screenshots_latest/README.md) — 🔗 Symlink-Komfort · **Nachtrag: `docs/INDEX_ENTRIES_ARCHIVE.md`**
- [phase5_ui/THIRD_PARTY_LICENSES.md](../phase5_ui/THIRD_PARTY_LICENSES.md) — 📦 Lizenztext · **Nachtrag: `docs/INDEX_ENTRIES_ARCHIVE.md`**
- [docs/concepts/notiz_heft_example.html](./concepts/notiz_heft_example.html) — 📕 UI-Vorlage,
  vom Nikinger in P5 Step 7 ins Repo gelegt (vorher nur im Projektwissen, für Claude Code nicht
  zugänglich). **Achtung:** enthält eine clientseitige Vault-Verschlüsselung, die mit
  Rahmenentscheidung R4 unvereinbar ist. Nur als Layout-/Interaktionsvorlage lesen, nicht als
  Architekturvorlage — P5-V dokumentiert genau, was daraus geerntet wurde und was bewusst nicht
  (`phase5_ui/CLAUDE.md`, Step-7-Session-Block).
