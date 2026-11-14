#!/usr/bin/env python3
"""Phase 11, Schritt B1.0 — die **Writer-Probe** (Basislinie, kein Produktcode).

Plan: `docs/concepts/phase11_editor_plan.md` §4 (P11-7 bis P11-22), §2.2, §7; Schritt `B1.0`.
Korpus, Zellen, Soll und Gegenlaeufe: `p11_writer_spec.py` (eine Quelle, ohne Seiteneffekte).

**Was gemessen wird.** Je Browser (Chromium, Firefox) eine frische Wegwerf-Instanz mit dem Korpus
`fixtures_p11/` (und `27_gross` aus `fixtures_ed41/`, nur lesend) in zwei Spaces: `alpha` (eigener Space,
Editor) und `beta` (fremd, nur Lesen: `#ro-preview`), dazu sieben Spaces mit je vier Ordnern fuer die Rail.
Je Zelle der Spec ein Wahrheitswert; die Rohwerte (Klickziele, Zeiten, Schriftgroessen) stehen im Beleg.

**Verbindliche Messmethoden** (Block-1-Plan, B1.0): `klick30` (zwei Bedingungen, Hit-Test des Browsers *und*
ein getipptes Zeichen; nach jedem Ziel Cursor zurueck, Scroll wiederherstellen, Koordinaten neu messen;
Firefox: `caretPositionFromPoint`, V230) · `gleichtext` (Textknoten des Editors ohne eingeklappte Bereiche,
Widgets ueber `textContent`, gegen `#ro-preview` desselben Bodys) · `tastenkosten` (`27_gross`, Zeile >= 900,
3 x 20 `replaceRange`, Median synchron) · `ladeansicht` (Abruf des zweiten Items um 900 ms verzoegert; Messung
bei 100 und 450 ms) · `rail_fest` (Fenster 1600 x 620, sieben Spaces mit je vier Ordnern). **Eingeklappt** heisst
„nicht im DOM": `visibility:hidden` zaehlt als **nicht** eingeklappt (P11-C).

Zellen mit `vorhandensein` (Raster, Suche): pruefen heute nur, dass die Bedienung da ist, in knapper Form
(Vorgabe-Selektoren: `RASTER_VORGABE`, `SUCHE_VORGABE`); der spaetere Schritt schaerft sie (`geschaerft_in`).

**Wegwerf-Instanz** (Root-`CLAUDE.md`): Server, Konto, TLS, Start/Stopp aus `p105_b14_layout_probe.py` (als
Modul geladen); freier Port, tmp-`DATA_ROOT`/`auth.sqlite3`/DEK, bereinigte Umgebung, Stopp **nur** ueber die
PID-Datei, auch im Fehlerfall (Hard Rule 9). Je Browser eine frische Saat. Die Probe **schreibt** (Edits, Entwuerfe):
nie gegen die Probe-Instanz oder die Produktion.

Aufruf:   `.venv/bin/python phase11_editor/probes/p11_writer_probe.py [--browser=chromium|firefox|beide] [--gegenlauf=NAME]`
Ergebnis: `phase11_editor/probes/<BELEG_JE_STAND[STAND]>` (nur ein Lauf mit **beiden** Browsern); ein Gegenlauf
schreibt `p11_writer_probe_gegenlauf_NAME.json` und vergleicht mit der Basislinie. Bilder: `/tmp/p11_shots/`.
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
REPO = HIER.parents[1]
ED41_PROBES = REPO / "phase10_5_finishing" / "probes"
E2E = Path.home() / ".claude-code-tools/e2e-venv/bin/python"
SHOTS = Path("/tmp/p11_shots")

sys.path.insert(0, str(HIER))
sys.path.insert(0, str(ED41_PROBES))
import p11_writer_spec as spec  # noqa: E402
import p105_ed41_spec as ed41  # noqa: E402

RESULT = HIER / spec.BELEG_JE_STAND[spec.STAND]

GEGENLAUF = None
BROWSER = "beide"
for _a in sys.argv[1:]:
    if _a.startswith("--gegenlauf="):
        GEGENLAUF = _a.split("=", 1)[1]
        if GEGENLAUF not in spec.GEGENLAEUFE:
            raise SystemExit("unbekannter Gegenlauf: %s (bekannt: %s)" % (GEGENLAUF, ", ".join(spec.GEGENLAEUFE)))
    elif _a.startswith("--browser="):
        BROWSER = _a.split("=", 1)[1]
BROWSERS = ["chromium", "firefox"] if BROWSER == "beide" else [BROWSER]
if GEGENLAUF and BROWSER != "beide":
    raise SystemExit("ein Gegenlauf laeuft immer in beiden Browsern")

# -- b14 als Modul (Muster p105_ed41_darstellung_probe.py:95-120) ---------------------------------
_argv = sys.argv
sys.argv = [_argv[0]]
_s = importlib.util.spec_from_file_location("p105_b14_layout_probe", ED41_PROBES / "p105_b14_layout_probe.py")
b14 = importlib.util.module_from_spec(_s)
sys.modules["p105_b14_layout_probe"] = b14
_s.loader.exec_module(b14)
sys.argv = _argv
REPO_ROOT = b14.REPO_ROOT
STATIC_QUELLE = REPO_ROOT / "phase5_ui" / "webui" / "static"

# Die Weiche: der Server liefert eine **Kopie** der statischen Dateien aus (Gegenlaeufe), wortgleich zur
# Darstellungs-Probe (`p105_ed41_darstellung_probe.py:108`).
WEICHE = '''_ed41_static = os.environ.get("ED41_STATIC_DIR")
if _ed41_static:
    from pathlib import Path as _P
    _ed41_orig = mapp.UiSettings
    def _ed41_settings(**kw):
        kw["static_dir"] = _P(_ed41_static)
        return _ed41_orig(**kw)
    mapp.UiSettings = _ed41_settings
'''
_ANKER = "settings = load_settings()\n"
if b14.SERVE_TLS_LAUNCHER.count(_ANKER) != 1:
    raise SystemExit("Anker des Starters nicht genau einmal -- b14.SERVE_TLS_LAUNCHER hat sich geaendert")
b14.SERVE_TLS_LAUNCHER = b14.SERVE_TLS_LAUNCHER.replace(_ANKER, WEICHE + _ANKER)

STATIC_KOPIE = b14.WEGWERF_ROOT / ("static-p11-%d" % b14.PID)
FIXTURE_JSON = b14.WEGWERF_ROOT / ("p11-fixtures-%d.json" % b14.PID)
IDS_JSON = b14.WEGWERF_ROOT / ("p11-ids-%d.json" % b14.PID)

#: Sieben Spaces mit je vier Ordnern (rail_fest); `alpha` ist der eigene Space.
RAIL_SPACES = ["alpha", "beta", "gamma", "delta", "epsilon", "zeta", "eta"]

# -- Saat --------------------------------------------------------------------------------------------

SAAT = r'''
import json, sys
from pathlib import Path
from datetime import datetime, timezone
import storage.files as sfiles
from storage.store import Store
from storage.acl import create_space, add_member
root = Path(sys.argv[1]); korpus = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
spaces = json.loads(sys.argv[4])
z = [0]
def fid():
    z[0] += 1
    return "itm_%08x" % z[0]
sfiles.generate_id = fid
for sp in spaces:
    create_space(root, sp)
for sp in spaces[1:]:
    add_member(root, sp, "alpha", write=False)
s = Store(root, git=False, now_fn=lambda: datetime(2026, 1, 1, 12, 0, 0, tzinfo=timezone.utc))
ids, dateien = {}, {}
for name, body in korpus["alpha"].items():
    it = s.create("alpha", type="note", status="active", title=name, body=body)
    ids["alpha:" + name] = it.id
for name, body in korpus["beta"].items():
    it = s.create("beta", type="note", status="active", title="fremd " + name, body=body)
    ids["beta:" + name] = it.id
for sp in spaces:
    for k in range(1, 5):
        s.create(sp, type="note", status="active", title="Ordner %s %d" % (sp, k), folder="ordner-%d" % k, body="x")
s.rebuild_index()
for key, iid in ids.items():
    sp = key.split(":", 1)[0]
    dateien[key] = str(next((root / sp).glob(iid + "__*.md")))
json.dump({"ids": ids, "dateien": dateien}, open(sys.argv[3], "w"), indent=1)
'''


def korpus_fuer_lauf() -> dict:
    """Name -> Text, aus den **Bytes** der Platte; `fixtures_ed41` nur lesend (`27_gross`)."""
    p11 = {n: b.decode("utf-8") for n, b in spec.fixtures_von_platte().items()}
    gross = ed41.fixtures_von_platte()["27_gross"].decode("utf-8")
    alpha = dict(p11)
    alpha["27_gross"] = gross
    return {"alpha": alpha, "beta": dict(p11)}


def seed(korpus: dict) -> dict:
    shutil.rmtree(b14.DATA_ROOT, ignore_errors=True)
    b14.DATA_ROOT.mkdir(parents=True, exist_ok=True)
    FIXTURE_JSON.write_text(json.dumps(korpus, ensure_ascii=False), encoding="utf-8")
    subprocess.run([str(REPO_ROOT / ".venv/bin/python"), "-c", SAAT, str(b14.DATA_ROOT), str(FIXTURE_JSON),
                    str(IDS_JSON), json.dumps(RAIL_SPACES)], check=True, cwd=str(REPO_ROOT),
                   env={**b14._saubere_umgebung(), "PYTHONPATH": str(REPO_ROOT / "phase1_storage")})
    return json.loads(IDS_JSON.read_text(encoding="utf-8"))


def statische_kopie() -> None:
    """Kopie der statischen Dateien mit den Patches des Gegenlaufs (jeder Anker genau einmal)."""
    gl = spec.GEGENLAEUFE.get(GEGENLAUF or "", {})
    os.environ.pop("ED41_STATIC_DIR", None)
    if not gl.get("static"):
        return
    shutil.rmtree(STATIC_KOPIE, ignore_errors=True)
    shutil.copytree(STATIC_QUELLE, STATIC_KOPIE)
    for rel, patches in gl["static"].items():
        datei = STATIC_KOPIE / rel
        text = datei.read_text(encoding="utf-8")
        for alt, neu in patches:
            if text.count(alt) != 1:
                raise SystemExit("Gegenlauf-Anker nicht genau einmal in %s: %r" % (rel, alt[:70]))
            text = text.replace(alt, neu)
        datei.write_text(text, encoding="utf-8")
    os.environ["ED41_STATIC_DIR"] = str(STATIC_KOPIE)


def body_bytes(datei: str) -> bytes:
    return Path(datei).read_bytes().split(b"\n---\n", 1)[1]


# -- Browser-Teil (e2e-venv) -------------------------------------------------------------------------

BROWSER_MAIN = r'''
ED = "/ui/static/js/editor.js"
OEFFNE = "async (id) => { const E = await import('/ui/static/js/editor.js'); E.clearDraft(id); await E.selectItem(id); return true; }"
CM_DA = "() => !!document.querySelector('#detail-editor .CodeMirror') && !document.getElementById('detail-editor').hidden"
DIALOG = "() => !document.getElementById('confirm-dialog').hidden"
CM = "document.querySelector('#detail-editor .CodeMirror').CodeMirror"
CURSOR = "() => { const c = " + CM + ".getCursor(); return [c.line, c.ch]; }"
BODY = "() => " + CM + ".getValue()"

# gemeinsame Helfer, in jede Auswertung vorangestellt
HELFER = r"""
const cm = document.querySelector('#detail-editor .CodeMirror').CodeMirror;
const zeilenNr = (anker) => { for (let i = 0; i < cm.lineCount(); i++) if (cm.getLine(i).indexOf(anker) !== -1) return i; return -1; };
const preVon = (n) => { const h = cm.getLineHandle(n); const v = cm.display.view.find(x => x.line === h);
  if (!v || !v.node || v.hidden) return null;
  return v.node.matches('pre.CodeMirror-line') ? v.node : v.node.querySelector('pre.CodeMirror-line'); };
const inWidget = (k, wurzel) => { for (let e = k.parentElement; e && e !== wurzel; e = e.parentElement) if (e.classList.contains('CodeMirror-widget')) return true; return false; };
const textknoten = (pre) => { const out = []; const w = document.createTreeWalker(pre, NodeFilter.SHOW_TEXT); let k;
  while ((k = w.nextNode())) { if (!inWidget(k, pre)) out.push(k); } return out; };
const zeilenText = (pre) => textknoten(pre).map(k => k.data).join('');
const sichtbar = (k) => getComputedStyle(k.parentElement).visibility !== 'hidden';
const ruhe = (ms) => new Promise(r => requestAnimationFrame(() => setTimeout(r, ms || 30)));
const links = (pre, teil) => { for (const k of textknoten(pre)) { const i = k.data.indexOf(teil);
  if (i !== -1) { const r = document.createRange(); r.setStart(k, i); r.setEnd(k, i + 1); return r.getBoundingClientRect().left; } } return null; };
const marken = () => cm.getAllMarks().filter(m => m.collapsed || m.replacedWith).map(m => { const f = m.find();
  return !f ? null : (f.from ? [f.from.line, f.from.ch, f.to.line, f.to.ch] : [f.line, f.ch]); }).filter(x => x).map(x => x.join(':')).sort().join('|');
"""

def js(src):
    return "async (arg) => {" + HELFER + src + "}"

def warte_cm(page, item_id):
    page.wait_for_function(CM_DA, timeout=20000)
    page.wait_for_function("() => { try { return " + CM + ".getValue() !== undefined; } catch (e) { return false; } }", timeout=20000)
    page.wait_for_timeout(350)

def oeffne(page, iid):
    page.evaluate(OEFFNE, iid)
    warte_cm(page, iid)
    if page.evaluate(DIALOG):
        page.click("#confirm-cancel")
        page.wait_for_timeout(200)

def oeffne_ro(page, iid):
    page.evaluate(OEFFNE, iid)
    page.wait_for_function("() => document.getElementById('ro-preview').innerHTML.length > 50", timeout=20000)
    page.wait_for_timeout(400)

def weit(page, an=True):
    page.evaluate("(an) => " + CM + ".setOption('viewportMargin', an ? Infinity : 20)", an)

# -- Zellen: Schrift, Flaechen, Tabelle, Kaestchen, Text -------------------------------------------------

SCHRIFT = js(r"""
const stil = (el) => { const s = getComputedStyle(el); return {familie: s.fontFamily, px: parseFloat(s.fontSize)}; };
const textEl = (p, teil) => { const w = document.createTreeWalker(p, NodeFilter.SHOW_TEXT); let k;
  while ((k = w.nextNode())) { if (k.data.indexOf(teil) !== -1) return k.parentElement; } return null; };
const r = {};
for (const [name, anker, teil] of [['h1', '# Projektnotiz', 'Projektnotiz'], ['h2', '## Ziele', 'Ziele'],
    ['h3', '### Teilaufgaben', 'Teilaufgaben'], ['absatz', 'Diese Notiz fasst', 'Diese Notiz'],
    ['code', 'def berechne_summe', 'berechne_summe']]) {
  const n = zeilenNr(anker); const p = n < 0 ? null : preVon(n); const e = p ? textEl(p, teil) : null;
  r[name] = e ? stil(e) : null;
}
return r;
""")

SCHRIFT_LESE = r"""() => {
  const P = document.getElementById('ro-preview');
  const stil = (el) => { if (!el) return null; const s = getComputedStyle(el); return {familie: s.fontFamily, px: parseFloat(s.fontSize)}; };
  return {absatz: stil(P.querySelector('p')), h1: stil(P.querySelector('h1')), h2: stil(P.querySelector('h2')),
          h3: stil(P.querySelector('h3')), code: stil(P.querySelector('pre code'))};
}"""

MARKER = js(r"""
cm.setCursor({line: cm.lineCount() - 1, ch: 0});
await ruhe(60);
const fenz = []; let im = false;
for (let i = 0; i < cm.lineCount(); i++) { if (/^```/.test(cm.getLine(i))) { im = !im; fenz.push(true); } else fenz.push(im); }
const verstoss = []; let geprueft = 0;
for (let n = 0; n < cm.lineCount(); n++) {
  const q = cm.getLine(n);
  if (fenz[n] || /^\|/.test(q)) continue;
  const pre = preVon(n); if (!pre) continue;
  const d = zeilenText(pre); const f = [];
  if (/^#{1,6} /.test(q)) { geprueft++; if (/^\s*#{1,6}\s/.test(d)) f.push('raute'); }
  if (/^>\s/.test(q)) { geprueft++; if (/^\s*>/.test(d)) f.push('zitat'); }
  if (/\*\*[^*]+\*\*/.test(q)) { geprueft++; if (d.indexOf('**') !== -1) f.push('fett'); }
  if (/(^|[^*])\*[^*\s][^*]*\*([^*]|$)/.test(q) && !/\*\*/.test(q.replace(/\*\*[^*]+\*\*/g, ''))) { geprueft++; if (/\*/.test(d)) f.push('kursiv'); }
  if (/~~[^~]+~~/.test(q)) { geprueft++; if (d.indexOf('~~') !== -1) f.push('durch'); }
  if (/`[^`]+`/.test(q)) { geprueft++; if (d.indexOf('`') !== -1) f.push('code'); }
  if (/\[[^\]]+\]\([^)]+\)/.test(q)) { geprueft++; if (d.indexOf('](') !== -1) f.push('link'); }
  if (/^\s*[-*+] /.test(q)) { geprueft++; if (/^\s*[-*+]\s/.test(d)) f.push('liste'); }
  if (f.length) verstoss.push({zeile: n, fehler: f, dom: d.slice(0, 50)});
}
return {geprueft: geprueft, verstoss: verstoss};
""")

KANTE = js(r"""
const absatz = links(preVon(zeilenNr('Diese Notiz fasst')), 'Diese');
const out = {absatz: absatz, ueberschriften: {}};
for (const [n, anker, wort] of [['h1', '# Projektnotiz', 'Projektnotiz'], ['h2', '## Ziele', 'Ziele'], ['h3', '### Teilaufgaben', 'Teilaufgaben']]) {
  const p = preVon(zeilenNr(anker)); out.ueberschriften[n] = p ? links(p, wort) : null;
}
return out;
""")

GLEICHTEXT = js(r"""
const teile = [];
for (let n = 0; n < cm.lineCount(); n++) {
  const pre = preVon(n); if (!pre) continue;
  let t = '';
  const geh = (k) => { if (k.nodeType === 3) { t += k.data; return; }
    if (k.classList && k.classList.contains('CodeMirror-widget')) { t += k.textContent; return; }
    k.childNodes.forEach(geh); };
  pre.childNodes.forEach(geh);
  teile.push(t);
}
return teile.join(' ').replace(/\s+/g, ' ').trim();
""")

LESETEXT = r"""() => document.getElementById('ro-preview').textContent.replace(/\s+/g, ' ').trim()"""

ZIELE = js(r"""
const out = []; const re = /[A-Za-zÄÖÜäöüß]{4,}/g;
for (let n = 0; n < cm.lineCount(); n++) {
  const t = cm.getLine(n); let m; let k = 0; re.lastIndex = 0;
  while ((m = re.exec(t))) {
    const unter = cm.findMarks({line: n, ch: m.index}, {line: n, ch: m.index + m[0].length}).some(x => x.collapsed || x.replacedWith);
    if (unter) continue;
    if (k === 1) { out.push({line: n, ch: m.index, wort: m[0], text: t}); break; }
    k++;
  }
}
return out;
""")

# Koordinaten **neu** messen: Cursor zurueck, Scroll auf den Ausgangswert, Zeile in den Blick, ein Bild warten.
ZIEL_MESSEN = js(r"""
const [n, ch, wort] = arg;
cm.setCursor({line: 0, ch: 0}); cm.scrollTo(0, 0);
cm.scrollIntoView({line: n, ch: ch}, 150);
await ruhe(40);
const a = cm.charCoords({line: n, ch: ch}, 'window'); const b = cm.charCoords({line: n, ch: ch + 1}, 'window');
const breit = Math.abs(b.top - a.top) < 4 && b.left > a.left ? b.left - a.left : cm.defaultCharWidth();
const x = a.left + 0.25 * breit, y = (a.top + a.bottom) / 2;
let methode = null, knoten = null, offset = 0;
if (document.caretRangeFromPoint) { const r = document.caretRangeFromPoint(x, y); if (r) { methode = 'caretRangeFromPoint'; knoten = r.startContainer; offset = r.startOffset; } }
else if (document.caretPositionFromPoint) { const r = document.caretPositionFromPoint(x, y); if (r) { methode = 'caretPositionFromPoint'; knoten = r.offsetNode; offset = r.offset; } }
let pos2 = null;
if (document.caretRangeFromPoint && document.caretPositionFromPoint) { const q = document.caretPositionFromPoint(x, y); pos2 = !!q && q.offsetNode === knoten && q.offset === offset; }
let hit = false;
if (knoten && knoten.nodeType === 3) {
  let rest = knoten.data.slice(offset); let k = knoten;
  const pre = knoten.parentElement.closest('pre.CodeMirror-line');
  const w = pre ? document.createTreeWalker(pre, NodeFilter.SHOW_TEXT) : null;
  if (w) { w.currentNode = knoten; while (rest.length < wort.length && (k = w.nextNode())) rest += k.data; }
  hit = rest.indexOf(wort) === 0;
}
return {x: x, y: y, methode: methode, hit: hit, beide_gleich: pos2, seite_y: window.scrollY, scroll: cm.getScrollInfo().top};
""")

NACH_KLICK = js(r"""
const [n, ch, text] = arg;
const getippt = cm.getLine(n) === text.slice(0, ch) + 'Q' + text.slice(ch);
cm.undo(); await ruhe(20);
return {getippt: getippt, zurueck: cm.getLine(n) === text, cursor_ok: true};
""")

WORT_KOORD = js(r"""
const [n, ch, anteil] = arg;
cm.setCursor({line: 0, ch: 0}); cm.scrollTo(0, 0); cm.scrollIntoView({line: n, ch: ch}, 150); await ruhe(40);
const a = cm.charCoords({line: n, ch: ch}, 'window'); const b = cm.charCoords({line: n, ch: ch + 1}, 'window');
const breit = Math.abs(b.top - a.top) < 4 && b.left > a.left ? b.left - a.left : cm.defaultCharWidth();
return {x: a.left + anteil * breit, y: (a.top + a.bottom) / 2};
""")

SEL = r"""() => { const cm = """ + CM + r"""; return cm.getSelection(); }"""

GRENZEN = js(r"""
const [n, richtung] = arg;
cm.focus(); cm.setCursor({line: n, ch: richtung > 0 ? 0 : cm.getLine(n).length}); await ruhe(40);
return cm.getLine(n).length;
""")

UNDO20 = js(r"""
const orig = cm.getValue();
cm.setCursor({line: 0, ch: 0}); await ruhe(60);
const sig0 = marken();
const kandidaten = [];
const fenz = []; let im = false;
for (let i = 0; i < cm.lineCount(); i++) { if (/^```/.test(cm.getLine(i))) { im = !im; fenz.push(true); } else fenz.push(im); }
for (let i = 0; i < cm.lineCount(); i++) { const q = cm.getLine(i); if (q.length > 8 && !/^\|/.test(q) && !fenz[i] && !/^---$/.test(q)) kandidaten.push(i); }
const schritt0 = cm.historySize().undo;
for (let i = 0; i < 20; i++) { const n = kandidaten[(i * 2) % kandidaten.length]; cm.replaceRange('x', {line: n, ch: 3 + (i % 3)}, undefined, '+p' + i); await ruhe(5); }
const geaendert = cm.getValue(); const schritte = cm.historySize().undo - schritt0;
for (let i = 0; i < 20; i++) { cm.undo(); await ruhe(5); }
cm.setCursor({line: 0, ch: 0}); await ruhe(60);
const r = {schritte: schritte, text1: cm.getValue() === orig, sig1: marken() === sig0};
for (let i = 0; i < 20; i++) { cm.redo(); await ruhe(5); }
r.redo_text = cm.getValue() === geaendert;
for (let i = 0; i < 20; i++) { cm.undo(); await ruhe(5); }
cm.setCursor({line: 0, ch: 0}); await ruhe(60);
r.text2 = cm.getValue() === orig; r.sig2 = marken() === sig0; r.marken = sig0.split('|').length;
return r;
""")

TASTEN = js(r"""
const zeile = arg; const ts = [];
cm.scrollIntoView({line: zeile, ch: 0}, 50);
for (let r = 0; r < 3; r++) {
  for (let k = 0; k < 20; k++) {
    const t0 = performance.now();
    cm.replaceRange('x', {line: zeile, ch: 0});
    cm.getWrapperElement().offsetHeight; cm.display.lineDiv.getBoundingClientRect();
    ts.push(performance.now() - t0);
  }
  cm.replaceRange('', {line: zeile, ch: 0}, {line: zeile, ch: 20});
}
ts.sort((a, b) => a - b);
return {median: ts[30], p95: ts[57], n: ts.length};
""")

KAESTCHEN = js(r"""
const k = cm.getWrapperElement().querySelectorAll('input.sfx-todo');
const zeilen = []; for (let i = 0; i < cm.lineCount(); i++) if (/^\s*([-*+]|\d+\.)\s+\[[ xX]\]\s/.test(cm.getLine(i))) zeilen.push(i);
const je = zeilen.map(n => { const p = preVon(n); return p ? p.querySelectorAll('input.sfx-todo').length : -1; });
return {anzahl: k.length, erledigt: Array.from(k).filter(x => x.checked).length, aufgaben_zeilen: zeilen.length, je_zeile: je};
""")

PUNKT = js(r"""
const out = {punkte: [], nummern: []};
for (let n = 0; n < cm.lineCount(); n++) {
  const q = cm.getLine(n); const pre = preVon(n); if (!pre) continue;
  const aufgabe = /\[[ xX]\]/.test(q);
  const pk = /^\s*[-*+] /.test(q) && !aufgabe; const nr = /^\s*\d+\. /.test(q) && !aufgabe;
  if (!pk && !nr) continue;
  const punkt = Array.from(pre.querySelectorAll('.sfx-punkt')).some(e => e.getBoundingClientRect().width > 0 && getComputedStyle(e).visibility !== 'hidden');
  const kn = textknoten(pre).filter(k => sichtbar(k) && k.data.trim() !== '');
  const erst = kn.length ? kn[0].data.trim() : '';
  const ok = pk ? (punkt || /^[•◦▪‣·–-]$/.test(erst) || /^[•◦▪‣·]/.test(erst)) : /^\d+\./.test(erst);
  (pk ? out.punkte : out.nummern).push({zeile: n, ok: ok, erst: erst.slice(0, 14)});
}
return out;
""")

EBENEN = js(r"""
// Der sichtbare Marker je Ebene (Punkt-Widget oder sichtbares Listenzeichen). `visibility:hidden` zaehlt als
// nicht sichtbar. Zusaetzlich zur Information: der Inhaltseinzug (heute 16,0 px in Chromium -- am Grenzwert).
const out = {marker: [], inhalt: []};
for (const [anker, wort] of [['- Erster Punkt dieser', 'Erster'], ['  - Untergeordneter Punkt', 'Untergeordneter'], ['    - Tiefster Punkt', 'Tiefster']]) {
  const p = preVon(zeilenNr(anker)); let m = null;
  if (p) {
    const w = Array.from(p.querySelectorAll('.sfx-punkt')).find(e => e.getBoundingClientRect().width > 0 && getComputedStyle(e).visibility !== 'hidden');
    if (w) m = w.getBoundingClientRect().left;
    else for (const k of textknoten(p)) { if (sichtbar(k) && /^[•◦▪‣·-]$/.test(k.data.trim())) { const i = k.data.search(/\S/); const r = document.createRange(); r.setStart(k, i); r.setEnd(k, i + 1); m = r.getBoundingClientRect().left; break; } }
  }
  out.marker.push(m); out.inhalt.push(p ? links(p, wort) : null);
}
return out;
""")

TABELLE_BREITE = js(r"""
const scroller = cm.getScrollerElement();
const huellen = Array.from(cm.getWrapperElement().querySelectorAll('.sfx-tabelle'));
return {container: scroller.clientWidth, huellen: huellen.map(h => ({breite: h.getBoundingClientRect().width, scroll: h.scrollWidth, client: h.clientWidth})),
        seite_breiter: document.documentElement.scrollWidth > window.innerWidth};
""")

# Farben: Deckkraft ueber die Vorfahren verrechnen (ein Flaechenton = die sichtbare Farbe hinter dem Element)
FARBEN = r"""
const parse = (c) => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(',').map(x => parseFloat(x));
  return {r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1}; };
const komp = (el) => { const ebenen = []; for (let e = el; e; e = e.parentElement) { const c = parse(getComputedStyle(e).backgroundColor);
    if (c && c.a > 0) { ebenen.push(c); if (c.a >= 1) break; } }
  let r = 11, g = 14, b = 19;
  for (const c of ebenen.reverse()) { r = c.r * c.a + r * (1 - c.a); g = c.g * c.a + g * (1 - c.a); b = c.b * c.a + b * (1 - c.a); }
  return [Math.round(r), Math.round(g), Math.round(b)]; };
"""

FLAECHEN = js(FARBEN + r"""
const wurzel = document.getElementById('detail-editor'); const tone = {};
wurzel.querySelectorAll('*').forEach(e => {
  const r = e.getBoundingClientRect(); if (r.height < 28 || r.width < 300 || /^(INPUT|SELECT|TEXTAREA|BUTTON)$/.test(e.tagName)) return;
  if (e.closest('.CodeMirror-lines') || e.closest('.sfx-tabelle')) return;
  const c = parse(getComputedStyle(e).backgroundColor); if (!c || c.a < 0.5) return;
  const k = komp(e).join(','); (tone[k] = tone[k] || []).push((e.id ? '#' + e.id : '') + '.' + String(e.className).split(/\s+/)[0]);
});
return tone;
""")

LISTENKOPF = js(FARBEN + r"""
const kopf = document.getElementById('list-head'); const liste = document.getElementById('list');
const s = getComputedStyle(kopf);
return {kopf: komp(kopf), liste: komp(liste), backdrop: s.backdropFilter || s.webkitBackdropFilter || 'none', hg: s.backgroundColor};
""")

LADEANSICHT = js(r"""
const [alt, neu, verz, t1, t2] = arg;
const E = await import('/ui/static/js/editor.js');
const orig = window.fetch.bind(window);
window.fetch = (u, o) => String(u).indexOf('/items/' + neu) !== -1 ? new Promise(r => setTimeout(r, verz)).then(() => orig(u, o)) : orig(u, o);
const alt_body = cm.getValue(); const alt_titel = document.getElementById('field-title').value;
const wirksam = (el) => { for (let e = el; e && e !== document.documentElement; e = e.parentElement) { const s = getComputedStyle(e);
  if (s.display === 'none' || s.visibility === 'hidden' || parseFloat(s.opacity) < 0.05) return false; }
  const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
const messe = () => { const c = document.querySelector('#detail-editor .CodeMirror').CodeMirror; const ed = document.getElementById('detail-editor');
  return {laedt: document.getElementById('detail').classList.contains('is-loading'),
          alter_titel: document.getElementById('field-title').value === alt_titel && wirksam(document.getElementById('field-title')),
          alter_text: c.getValue() === alt_body && wirksam(c.getWrapperElement()),
          editor_da: !ed.hidden}; };
const t0 = performance.now();
const fertig = E.selectItem(neu);
await new Promise(r => setTimeout(r, t1 - (performance.now() - t0))); const m1 = messe();
await new Promise(r => setTimeout(r, t2 - (performance.now() - t0))); const m2 = messe();
await fertig; window.fetch = orig;
return {bei100: m1, bei450: m2, nachher_titel: document.getElementById('field-title').value !== alt_titel};
""")

RAIL = js(r"""
const rail = document.getElementById('rail'); const baum = document.getElementById('rail-tree');
const knoepfe = {einstellungen: document.getElementById('account-button'), abmelden: document.getElementById('logout-button'),
  alle_items: Array.from(rail.querySelectorAll('button')).find(b => /Alle Items/.test(b.textContent))};
const im_bild = (el) => { if (!el) return false; const r = el.getBoundingClientRect(); if (r.width <= 0 || r.bottom > window.innerHeight || r.top < 0) return false;
  const t = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!t && el.contains(t); };
const lesen = () => { const o = {}; for (const [k, e] of Object.entries(knoepfe)) o[k] = im_bild(e); return o; };
const ueberlauf = {rail: rail.scrollHeight - rail.clientHeight, baum: baum.scrollHeight - baum.clientHeight};
rail.scrollTop = 0; baum.scrollTop = 0; await ruhe(40); const oben = lesen();
rail.scrollTop = rail.scrollHeight; baum.scrollTop = baum.scrollHeight; await ruhe(40); const unten = lesen();
rail.scrollTop = 0; baum.scrollTop = 0;
return {ueberlauf: ueberlauf, oben: oben, unten: unten, hoehe: window.innerHeight, alle_items_da: !!knoepfe.alle_items};
""")

# -- Raster (Vorhandensein) --------------------------------------------------------------------------

RASTER_ZUSTAND = js(r"""
const V = arg;
const aktiv = document.querySelector('#detail-editor ' + V.aktiv);
let pos = null;
if (aktiv) { const td = aktiv.closest('td,th'); const tr = td ? td.closest('tr') : null; const tb = td ? td.closest('table') : null;
  pos = td && tb ? [Array.from(tb.rows).indexOf(tr), td.cellIndex] : [-1, -1]; }
const eing = document.querySelector('#detail-editor ' + V.eingabe);
return {aktiv: pos, eingabe: eing ? eing.value : null, huellen: document.querySelectorAll('#detail-editor ' + V.huelle).length,
        body: cm.getValue(), offen: !document.getElementById('detail-editor').hidden, cm_fokus: cm.hasFocus(),
        cursor: [cm.getCursor().line, cm.getCursor().ch], titel: document.getElementById('field-title').value};
""")

ZELLE_KOORD = js(r"""
const [t, r, c, teil] = arg;
const huellen = Array.from(document.querySelectorAll('#detail-editor .sfx-tabelle'));
const h = huellen[t]; if (!h) return null;
const tb = h.querySelector('table'); const zeile = tb.rows[r]; const zelle = zeile && zeile.cells[c]; if (!zelle) return null;
let ziel = zelle; if (teil) ziel = zelle.querySelector(teil) || zelle;
ziel.scrollIntoView({block: 'nearest'});
const q = ziel.getBoundingClientRect();
return {x: q.left + Math.min(q.width / 2, 40), y: q.top + q.height / 2};
""")

LEISTE = js(r"""
const V = arg; const l = document.querySelector('#detail-editor ' + V.leiste);
const lda = !!l && l.getBoundingClientRect().width > 0;
return {da: lda, labels: l ? Array.from(l.querySelectorAll('button')).map(b => b.getAttribute('aria-label') || '') : [],
        leiste_labels_tool: Array.from(document.querySelectorAll('#detail-editor .toolbar-btn')).map(b => (b.getAttribute('aria-label') || '') + '|' + (b.dataset.md || ''))};
""")

PASTE = js(r"""
const [mime, text, quelle] = arg;
const dt = new DataTransfer(); dt.setData(mime, text);
const ziel = document.activeElement || document.body;
const ev = new ClipboardEvent(quelle, {clipboardData: dt, bubbles: true, cancelable: true});
ziel.dispatchEvent(ev);
await ruhe(120);
return {abgebrochen: ev.defaultPrevented, text: dt.getData('text/plain'), x: window.__x || null, y: window.__y || null};
""")

SUCHE_ZUSTAND = js(r"""
const V = arg; const f = document.querySelector('#detail-editor ' + V.feld);
return {feld: !!f && f.getBoundingClientRect().width > 0, offen: !document.getElementById('detail-editor').hidden,
        sel: cm.listSelections()[0].from().line, selTo: cm.listSelections()[0].to().line, text: cm.getSelection().slice(0, 40),
        body_laenge: cm.getValue().length, historie: cm.historySize().undo};
""")

SUCHE_DOM = js(r"""
const n = arg; const p = preVon(n); return p ? zeilenText(p) : null;
""")


def main():
    ids = AUFTRAG["ids"]; soll = AUFTRAG["soll"]; korpus = AUFTRAG["korpus"]
    V = AUFTRAG["raster"]; S = AUFTRAG["suche"]
    out = {"browser": AUFTRAG["browser"], "seitenfehler": [], "dialoge_nativ": [], "roh": {}}
    shots = Path(AUFTRAG["shots"]); shots.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = getattr(p, AUFTRAG["browser"]).launch()
        ctx = browser.new_context(ignore_https_errors=True, viewport={"width": 1600, "height": 1000})
        ctx.add_init_script("localStorage.setItem('sfx:film:gesehen','4.0.0')")
        page = ctx.new_page()
        out["browser_version"] = browser.version
        page.on("pageerror", lambda e: out["seitenfehler"].append(str(e)[:200]))
        def _dlg(d):
            out["dialoge_nativ"].append(d.type + ":" + d.message[:60])
            d.dismiss()
        page.on("dialog", _dlg)
        login(page)
        R = out["roh"]
        a = lambda n: ids["alpha:" + n]
        notiz = korpus["02_notiz"]; raster = korpus["03_raster"]; grenz = korpus["04_grenzen"]; gross = korpus["27_gross"]
        taste = lambda k: (page.keyboard.press(k), page.wait_for_timeout(120))

        # -- Rail (Fenster 1600 x 620) und Listenkopf/Flaechen bei offener Notiz -------------------------
        oeffne(page, a("02_notiz"))
        weit(page)
        R["schrift"] = page.evaluate(SCHRIFT)
        R["marker"] = (page.evaluate("() => " + CM + ".setCursor({line: 0, ch: 0})"), page.evaluate(MARKER))[1]
        R["kante"] = page.evaluate(KANTE)
        R["kaestchen"] = page.evaluate(KAESTCHEN)
        R["punkt"] = page.evaluate(PUNKT)
        R["ebenen"] = page.evaluate(EBENEN)
        R["tabelle_breite"] = page.evaluate(TABELLE_BREITE)
        R["flaechen"] = page.evaluate(FLAECHEN)
        R["listenkopf"] = page.evaluate(LISTENKOPF)
        page.screenshot(path=str(shots / ("%s_editor_02_notiz.png" % AUFTRAG["browser"])))
        weit(page, False)

        page.set_viewport_size({"width": 1600, "height": 620})
        page.wait_for_timeout(300)
        R["rail"] = page.evaluate(RAIL)
        page.screenshot(path=str(shots / ("%s_rail_620.png" % AUFTRAG["browser"])))
        page.set_viewport_size({"width": 1600, "height": 1000})
        page.wait_for_timeout(200)

        # -- Lesesicht + gleichtext (je Korpus-Datei) ------------------------------------------------------
        R["gleichtext"] = {}
        for name in ("01_tabelle_unter_text", "02_notiz", "03_raster", "04_grenzen"):
            oeffne_ro(page, ids["beta:" + name])
            lese = page.evaluate(LESETEXT)
            if name == "02_notiz":
                R["schrift_lese"] = page.evaluate(SCHRIFT_LESE)
            oeffne(page, a(name))
            weit(page)
            ed = page.evaluate(GLEICHTEXT)
            weit(page, False)
            i = next((k for k in range(min(len(ed), len(lese))) if ed[k] != lese[k]), None)
            R["gleichtext"][name] = {"gleich": ed == lese, "editor": len(ed), "lese": len(lese),
                                      "erste_abweichung": None if i is None else {"bei": i, "editor": ed[max(0, i - 10):i + 20], "lese": lese[max(0, i - 10):i + 20]}}

        # -- klick30 ------------------------------------------------------------------------------------------
        oeffne(page, a("02_notiz"))
        page.evaluate("() => " + CM + ".focus()")
        ziele = page.evaluate(ZIELE)
        k = {"ziele": len(ziele), "treffer_hit": 0, "treffer_getippt": 0, "treffer_beide": 0, "methode": None, "beide_methoden_gleich": 0, "beide_methoden_gemessen": 0, "daneben": [], "seite_gescrollt": False}
        for z in ziele:
            m = page.evaluate(ZIEL_MESSEN, [z["line"], z["ch"], z["wort"]])
            k["methode"] = m["methode"]
            if m["beide_gleich"] is not None:
                k["beide_methoden_gemessen"] += 1; k["beide_methoden_gleich"] += bool(m["beide_gleich"])
            k["seite_gescrollt"] = k["seite_gescrollt"] or m["seite_y"] != 0
            page.mouse.click(m["x"], m["y"])
            page.keyboard.type("Q")
            page.wait_for_timeout(40)
            n = page.evaluate(NACH_KLICK, [z["line"], z["ch"], z["text"]])
            k["treffer_hit"] += bool(m["hit"]); k["treffer_getippt"] += bool(n["getippt"]); k["treffer_beide"] += bool(m["hit"] and n["getippt"] and n["zurueck"])
            if not (m["hit"] and n["getippt"] and n["zurueck"]) and len(k["daneben"]) < 6:
                k["daneben"].append({"zeile": z["line"], "wort": z["wort"], "hit": m["hit"], "getippt": n["getippt"], "zurueck": n["zurueck"]})
        R["klick30"] = k

        # -- doppelklick / dreifachklick / ziehen -----------------------------------------------------------
        def zeile_von(anker):
            return next(i for i, t in enumerate(notiz.split("\n")) if anker in t)
        dk = []
        for anker, wort in (("Sie enthaelt", "wichtige"), ("Sie enthaelt", "offene"), ("Sie enthaelt", "enthaelt"), ("Weitere Details", "Details")):
            n = zeile_von(anker); ch = notiz.split("\n")[n].index(wort) + 3
            m = page.evaluate(WORT_KOORD, [n, ch, 0.5])
            page.mouse.dblclick(m["x"], m["y"]); page.wait_for_timeout(120)
            sel = page.evaluate(SEL)
            dk.append({"wort": wort, "auswahl": sel, "ok": sel == wort})
        R["doppelklick"] = dk
        tk = []
        for anker in ("# Projektnotiz", "Diese Notiz fasst", "- Erster Punkt"):
            n = zeile_von(anker); text = notiz.split("\n")[n]
            m = page.evaluate(WORT_KOORD, [n, min(6, len(text) - 1), 0.5])
            page.mouse.click(m["x"], m["y"], click_count=3); page.wait_for_timeout(150)
            sel = page.evaluate(SEL)
            tk.append({"zeile": n, "ok": sel.rstrip("\n") == text, "auswahl": sel[:50]})
        R["dreifachklick"] = tk
        zg = []
        n = zeile_von("Sie enthaelt"); text = notiz.split("\n")[n]
        von = text.index("enthaelt"); bis = text.index("Befehle") + 7
        m1 = page.evaluate(WORT_KOORD, [n, von, 0.25]); m2 = page.evaluate(WORT_KOORD, [n, bis - 1, 0.75])
        m1 = page.evaluate(WORT_KOORD, [n, von, 0.25])
        page.mouse.move(m1["x"], m1["y"]); page.mouse.down()
        page.mouse.move((m1["x"] + m2["x"]) / 2, m1["y"], steps=8); page.mouse.move(m2["x"], m2["y"], steps=8); page.mouse.up()
        page.wait_for_timeout(150)
        sel = page.evaluate(SEL)
        zg.append({"soll": text[von:bis], "auswahl": sel, "ok": sel == text[von:bis]})
        R["ziehen"] = zg

        # -- grenzen -------------------------------------------------------------------------------------------
        oeffne(page, a("04_grenzen"))
        gr = []
        for n in (0, 8, 9):
            for richtung, key in ((1, "ArrowRight"), (-1, "ArrowLeft")):
                laenge = page.evaluate(GRENZEN, [n, richtung])
                folge = []
                for _ in range(laenge):
                    page.keyboard.press(key); page.wait_for_timeout(25)
                    c = page.evaluate(CURSOR); folge.append(c[1] if c[0] == n else -1)
                soll_f = list(range(1, laenge + 1)) if richtung > 0 else list(range(laenge - 1, -1, -1))
                gr.append({"zeile": n, "richtung": richtung, "ok": folge == soll_f, "abweichung": None if folge == soll_f else folge[:12]})
        R["grenzen"] = gr
        # undo20
        oeffne(page, a("02_notiz"))
        R["undo20"] = page.evaluate(UNDO20)

        # -- tastenkosten -------------------------------------------------------------------------------------
        oeffne(page, a("27_gross"))
        R["tastenkosten"] = page.evaluate(TASTEN, 1000)
        R["tastenkosten"]["text_wie_vorher"] = page.evaluate("(g) => " + CM + ".getValue() === g", gross)

        # -- ladeansicht ---------------------------------------------------------------------------------------
        oeffne(page, a("02_notiz"))
        L = soll["ladeansicht"]
        R["ladeansicht"] = page.evaluate(LADEANSICHT, [a("02_notiz"), a("04_grenzen"), L["verzoegerung_ms"], L["flackerfrei_ms"], L["leer_ms"]])
        page.wait_for_timeout(400)

        # -- Listen und Tasten (Body-Diff) ------------------------------------------------------------------
        def szenario(iid, orig_text, setze, tasten, tippe=None):
            oeffne(page, iid)
            page.evaluate("([a, b, c, d]) => { const cm = " + CM + "; cm.focus(); cm.setSelection({line: a, ch: b}, {line: c, ch: d}); }", setze)
            page.wait_for_timeout(100)
            for t_ in tasten:
                page.keyboard.press(t_); page.wait_for_timeout(120)
            if tippe:
                page.keyboard.type(tippe); page.wait_for_timeout(120)
            return page.evaluate(BODY)
        def nr(text, anker):
            return next(i for i, t in enumerate(text.split("\n")) if anker in t)
        N = notiz.split("\n")
        l1 = nr(notiz, "- Erster Punkt dieser"); zeile1 = N[l1]
        LT = {}
        LT["liste_enter"] = {"ist": szenario(a("02_notiz"), notiz, [l1, len(zeile1), l1, len(zeile1)], ["Enter"], "Neu"),
                             "soll": notiz.replace(zeile1 + "\n", zeile1 + "\n- Neu\n", 1)}
        LT["liste_leer_beendet"] = {"ist": szenario(a("02_notiz"), notiz, [l1, len(zeile1), l1, len(zeile1)], ["Enter", "Enter"]),
                                    "soll": notiz.replace(zeile1 + "\n", zeile1 + "\n\n", 1)}
        l3 = nr(notiz, "- Dritter Punkt zum"); z3 = N[l3]
        LT["liste_tab"] = {"ist": szenario(a("02_notiz"), notiz, [l3, len(z3), l3, len(z3)], ["Tab"]),
                           "soll": notiz.replace(z3, "  " + z3, 1)}
        LT["taste_rueck_marker"] = {"ist": szenario(a("02_notiz"), notiz, [l1, 2, l1, 2], ["Backspace"]),
                                    "soll": notiz.replace(zeile1, zeile1[2:], 1)}
        lp = nr(notiz, "Diese Notiz fasst"); zp = N[lp]
        LT["taste_tab_leerzeichen"] = {"ist": szenario(a("02_notiz"), notiz, [lp, 0, lp, 0], ["Tab"]),
                                       "soll": notiz.replace(zp, "  " + zp, 1)}
        i0 = zp.index("Notiz")
        LT["taste_strg_b"] = {"ist": szenario(a("02_notiz"), notiz, [lp, i0, lp, i0 + 5], ["Control+b"]),
                              "soll": notiz.replace(zp, zp[:i0] + "**Notiz**" + zp[i0 + 5:], 1)}
        R["liste_taste"] = {k_: {"gleich": v["ist"] == v["soll"], "ist_laenge": len(v["ist"]), "soll_laenge": len(v["soll"])} for k_, v in LT.items()}

        # -- Raster ------------------------------------------------------------------------------------------------
        RO = raster.split("\n")
        def zustand():
            return page.evaluate(RASTER_ZUSTAND, V)
        def klick_zelle(t, r_, c_, teil=None):
            m = page.evaluate(ZELLE_KOORD, [t, r_, c_, teil])
            if not m:
                return False
            page.mouse.click(m["x"], m["y"]); page.wait_for_timeout(200)
            return True
        def neu_raster():
            oeffne(page, a("03_raster")); page.wait_for_timeout(250)
        RS = {}
        neu_raster(); RS["waehlen"] = {"geklickt": klick_zelle(0, 1, 0), "z": zustand()}
        neu_raster(); klick_zelle(0, 1, 0); taste("ArrowRight"); taste("ArrowDown"); RS["pfeile"] = zustand()
        neu_raster(); klick_zelle(0, 1, 0); page.keyboard.type("Z"); page.wait_for_timeout(100); taste("Enter"); RS["tippen"] = zustand()
        neu_raster(); klick_zelle(0, 2, 1); taste("F2"); RS["f2"] = zustand()
        neu_raster(); klick_zelle(0, 1, 0); taste("F2"); taste("Enter"); z1 = zustand(); taste("F2"); taste("Tab"); RS["enter_tab"] = {"nach_enter": z1["aktiv"], "nach_tab": zustand()["aktiv"]}
        neu_raster(); klick_zelle(0, 1, 0); taste("F2"); page.keyboard.type("Q"); taste("Escape"); e1 = zustand(); taste("Escape"); e2 = zustand()
        RS["esc"] = {"nach_esc1": e1, "nach_esc2": e2}
        neu_raster(); klick_zelle(0, 1, 1); taste("Delete"); RS["entf"] = zustand()
        neu_raster(); klick_zelle(0, 1, 0); page.keyboard.type("Z"); taste("Enter"); klick_zelle(0, 1, 2); page.keyboard.type("Y"); taste("Enter"); taste("Control+z"); RS["undo"] = zustand()
        neu_raster(); klick_zelle(0, 1, 0); page.keyboard.type("a|b"); taste("Enter"); RS["pipe"] = zustand()
        neu_raster(); g = klick_zelle(0, 1, 0); RS["rueckfall"] = {"geklickt": g, "z": zustand()}
        neu_raster(); klick_zelle(0, 5, 0); vor_ = zustand()["aktiv"]; taste("ArrowDown"); RS["raus_rein"] = dict(zustand(), vor=vor_)
        neu_raster(); klick_zelle(0, 2, 2, "a"); RS["link"] = zustand()
        neu_raster(); klick_zelle(0, 1, 0); page.keyboard.type("Z"); taste("Enter"); page.keyboard.press("Control+s"); page.wait_for_timeout(700); RS["bytes"] = zustand()
        for nm, mime, text, quelle in (("kopie", "text/plain", "", "copy"),
                                       ("tsv", "text/plain", "P\tQ\nR\tS", "paste"),
                                       ("html", "text/html", "<table><tr><td>H1<script>window.__x=1</script></td><td><img src=x onerror=\"window.__y=1\">H2</td></tr></table>", "paste"),
                                       ("zu_breit", "text/plain", "a\tb", "paste")):
            neu_raster(); klick_zelle(0, 1, 2 if nm == "zu_breit" else 0)
            RS["ablage_" + nm] = {"vor": zustand()["aktiv"], "ereignis": page.evaluate(PASTE, [mime, text, quelle]), "z": zustand()}
        # Leiste
        neu_raster(); klick_zelle(0, 1, 0); RS["leiste"] = page.evaluate(LEISTE, V)
        R["raster"] = RS

        # -- Suche -------------------------------------------------------------------------------------------------
        SU = {}
        def suche_offen(iid):
            oeffne(page, iid); page.evaluate("() => { const cm = " + CM + "; cm.focus(); cm.setCursor({line: 0, ch: 0}); }")
            page.keyboard.press("Control+f"); page.wait_for_timeout(250)
            return page.evaluate(SUCHE_ZUSTAND, S)["feld"]
        feld = suche_offen(a("27_gross")); SU["feld_gross"] = feld
        if feld:
            page.fill(S["feld"], "Absatzzeile 1296 mit"); page.keyboard.press("Enter"); page.wait_for_timeout(200)
        SU["findet_1500"] = page.evaluate(SUCHE_ZUSTAND, S)
        feld = suche_offen(a("27_gross"))
        SU["ersetzen"] = {"feld": feld, "ersetzen_feld": bool(page.query_selector(S["ersetzen"])), "alle": bool(page.query_selector(S["alle"]))}
        if feld and SU["ersetzen"]["ersetzen_feld"] and SU["ersetzen"]["alle"]:
            before = page.evaluate(BODY)
            page.fill(S["feld"], "kursiv"); page.fill(S["ersetzen"], "KURSIV"); page.click(S["alle"]); page.wait_for_timeout(300)
            mitte = page.evaluate(BODY)
            page.evaluate("() => " + CM + ".focus()"); page.keyboard.press("Control+z"); page.wait_for_timeout(300)
            SU["ersetzen"].update({"geaendert": mitte != before, "ein_undo": page.evaluate(BODY) == before})
        feld = suche_offen(a("02_notiz")); SU["esc_feld"] = feld
        if feld:
            page.keyboard.press("Escape"); page.wait_for_timeout(250)
        SU["esc"] = page.evaluate(SUCHE_ZUSTAND, S)
        feld = suche_offen(a("02_notiz")); SU["aufgedeckt_feld"] = feld
        if feld:
            page.fill(S["feld"], "wichtige"); page.keyboard.press("Enter"); page.wait_for_timeout(250)
            SU["aufgedeckt_dom"] = page.evaluate(SUCHE_DOM, zeile_von("Sie enthaelt"))
        R["suche"] = SU
        page.screenshot(path=str(shots / ("%s_ende.png" % AUFTRAG["browser"])))
    Path(AUFTRAG["result"]).write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")


main()
'''


def browser_skript() -> str:
    kopf = b14.BROWSER_SKILL.split("\ndef main():\n", 1)[0]
    return kopf + BROWSER_MAIN


def ein_browser(browser: str, creds: dict, soll: dict) -> dict:
    korpus = korpus_fuer_lauf()
    saat = seed(korpus)
    statische_kopie()
    b14.PORT = b14._freier_port()
    b14.BASE = "https://127.0.0.1:%d" % b14.PORT
    resultat = b14.WEGWERF_ROOT / ("p11-roh-%s-%d.json" % (browser, b14.PID))
    skript = b14.WEGWERF_ROOT / ("browser_p11_%d.py" % b14.PID)
    try:
        b14._serve()
        auftrag = {
            "base": b14.BASE, "space": b14.SPACE, "password": creds["password"], "secret": creds["secret"],
            "repo_root": str(REPO_ROOT), "auth_db": str(b14.AUTH_DB), "result": str(resultat),
            "wachser_space": "beta", "extra_items": 0, "spaces": RAIL_SPACES, "browser": browser,
            "ids": saat["ids"], "soll": soll, "korpus": korpus["alpha"], "raster": spec.RASTER_VORGABE,
            "suche": spec.SUCHE_VORGABE, "shots": str(SHOTS / (GEGENLAUF or "basis")),
        }
        b14.AUFTRAG_DATEI.write_text(json.dumps(auftrag), encoding="utf-8")
        skript.write_text(browser_skript(), encoding="utf-8")
        proc = subprocess.run([str(E2E), str(skript), str(b14.AUFTRAG_DATEI)], cwd=str(REPO_ROOT),
                              capture_output=True, text=True, timeout=1500)
        if proc.returncode != 0:
            print(proc.stdout[-3000:], proc.stderr[-5000:], file=sys.stderr)
            raise SystemExit("Browser-Teil (%s) fehlgeschlagen" % browser)
    finally:
        b14._stop()
        for f in (b14.AUFTRAG_DATEI, skript):       # der Auftrag traegt Passwort + TOTP-Seed
            f.unlink(missing_ok=True)
    roh = json.loads(resultat.read_text(encoding="utf-8"))
    resultat.unlink()
    roh["platte_bytes_zelle"] = body_bytes(saat["dateien"]["alpha:03_raster"]).decode("utf-8")
    return roh


# -- Auswertung: Rohwerte -> Zellen ---------------------------------------------------------------------

def _ist_mono(familie: str) -> bool:
    return "mono" in (familie or "").lower()


def zellen(roh: dict, soll: dict) -> dict:
    R = roh["roh"]
    korpus = spec.fixtures_von_platte()
    raster = korpus["03_raster"].decode("utf-8")
    z: dict[str, bool] = {}

    # Schrift: Editor gegen Lesesicht und gegen das Soll (P11-7)
    S, L, so = R["schrift"], R["schrift_lese"], soll["schrift"]
    z["schrift"] = (all(S.get(k) for k in ("h1", "h2", "h3", "absatz", "code"))
                    and S["absatz"]["px"] == so["text_px"] and S["absatz"]["familie"] == L["absatz"]["familie"]
                    and not _ist_mono(S["absatz"]["familie"]) and _ist_mono(S["code"]["familie"]) and S["code"]["px"] == so["code_px"]
                    and S["h1"]["px"] == so["h1_px"] and S["h2"]["px"] == so["h2_px"] and S["h3"]["px"] == so["h3_px"])

    m = R["marker"]
    z["marker_eingeklappt"] = m["geprueft"] >= 10 and not m["verstoss"]
    k = R["kante"]
    z["kante"] = (k["absatz"] is not None and all(v is not None and abs(v - k["absatz"]) <= soll["kante"]["toleranz_px"]
                                                  for v in k["ueberschriften"].values()))
    z["gleichtext"] = all(v["gleich"] for v in R["gleichtext"].values())

    kl = R["klick30"]
    z["klick30"] = kl["ziele"] >= soll["klick30"]["min_ziele"] and kl["treffer_beide"] == kl["ziele"] and not kl["seite_gescrollt"]
    z["doppelklick"] = all(d["ok"] for d in R["doppelklick"])
    z["dreifachklick"] = all(d["ok"] for d in R["dreifachklick"])
    z["ziehen"] = all(d["ok"] for d in R["ziehen"])
    z["grenzen"] = all(g["ok"] for g in R["grenzen"])
    u = R["undo20"]
    z["undo20"] = u["schritte"] >= 20 and u["text1"] and u["sig1"] and u["redo_text"] and u["text2"] and u["sig2"]
    t = R["tastenkosten"]
    z["tastenkosten"] = t["median"] <= soll["tastenkosten"]["median_ms"] and t["p95"] <= soll["tastenkosten"]["hart_ms"] and t["text_wie_vorher"]

    ka = R["kaestchen"]
    z["kaestchen"] = (ka["anzahl"] == soll["kaestchen"]["aufgaben"] and ka["erledigt"] == soll["kaestchen"]["erledigt"]
                      and ka["aufgaben_zeilen"] == ka["anzahl"] and all(n == 1 for n in ka["je_zeile"]))
    pk = R["punkt"]
    z["listenpunkt"] = len(pk["punkte"]) >= 4 and all(p["ok"] for p in pk["punkte"]) and all(p["ok"] for p in pk["nummern"])
    e = R["ebenen"]["marker"]
    z["ebenen"] = None not in e and all(e[i + 1] - e[i] >= soll["ebenen"]["px_je_ebene"] for i in range(2))

    for nm in ("liste_enter", "liste_leer_beendet", "liste_tab", "taste_rueck_marker", "taste_tab_leerzeichen", "taste_strg_b"):
        z[nm] = R["liste_taste"][nm]["gleich"]

    # Raster (Vorhandensein: Wahl + knappe Wirkung)
    RS = R["raster"]
    ist = lambda s: s["z"] if "z" in s else s
    z["raster_waehlen"] = RS["waehlen"]["geklickt"] and RS["waehlen"]["z"]["aktiv"] == [1, 0]
    z["raster_pfeile"] = RS["pfeile"]["aktiv"] == [2, 1]
    soll_z = raster.replace("| alpha |", "| Z |", 1)
    z["raster_tippen_ersetzt"] = RS["tippen"]["aktiv"] is not None and RS["tippen"]["body"] == soll_z
    z["raster_f2_quelltext"] = RS["f2"]["eingabe"] == "**fett** und `code`"
    z["raster_enter_tab"] = RS["enter_tab"]["nach_enter"] == [2, 0] and RS["enter_tab"]["nach_tab"] == [2, 1]
    z["raster_esc"] = (RS["esc"]["nach_esc1"]["eingabe"] is None and RS["esc"]["nach_esc1"]["body"] == raster
                       and RS["esc"]["nach_esc1"]["aktiv"] is not None and RS["esc"]["nach_esc2"]["offen"])
    z["raster_entf"] = RS["entf"]["aktiv"] is not None and RS["entf"]["body"] == raster.replace("| alpha | beta |", "| alpha |  |", 1)
    z["raster_undo"] = RS["undo"]["aktiv"] is not None and RS["undo"]["body"] == soll_z
    z["raster_pipe"] = RS["pipe"]["body"] == raster.replace("| alpha |", "| a\\|b |", 1)
    rf = RS["rueckfall"]
    z["raster_rueckfall"] = rf["geklickt"] and rf["z"]["aktiv"] == [1, 0] and rf["z"]["huellen"] == 1
    rr = RS["raus_rein"]
    z["raster_raus_rein"] = rr["vor"] == [5, 0] and rr["cm_fokus"] and rr["cursor"][0] == 9 and rr["aktiv"] is None
    z["raster_link_klick"] = RS["link"]["aktiv"] == [2, 2] and RS["link"]["titel"] == "03_raster" and RS["link"]["offen"]
    z["bytes_zelle"] = RS["bytes"]["aktiv"] is not None and roh["platte_bytes_zelle"] == soll_z
    lt = RS["leiste"]
    lab = " ".join(lt["labels"]).lower()
    import re
    for nm, muster in (("zeile_ein", r"zeile.*(einf|davor|danach)|(einf|davor|danach).*zeile"), ("zeile_weg", r"zeile.*l(ö|oe)sch|l(ö|oe)sch.*zeile"),
                       ("spalte_ein", r"spalte.*(einf|links|rechts)|(einf|links|rechts).*spalte"), ("spalte_weg", r"spalte.*l(ö|oe)sch|l(ö|oe)sch.*spalte"),
                       ("ausrichtung", r"ausricht")):
        z["raster_op_" + nm] = lt["da"] and re.search(muster, lab) is not None
    z["raster_op_tabelle_einfuegen"] = any("tabelle" in x.lower() for x in lt["leiste_labels_tool"])
    z["raster_op_schutz"] = lt["da"] and len(lt["labels"]) >= 6
    z["raster_op_ein_undo"] = lt["da"] and len(lt["labels"]) >= 6
    k_ = RS["ablage_kopie"]
    z["raster_ablage_kopie"] = k_["vor"] == [1, 0] and k_["ereignis"]["text"] == "alpha"
    t_ = RS["ablage_tsv"]
    soll_tsv = raster.replace("| alpha | beta |", "| P | Q |", 1).replace("| delta | **fett** und `code` |", "| R | S |", 1)
    z["raster_ablage_tsv"] = t_["vor"] == [1, 0] and t_["z"]["body"] == soll_tsv
    h_ = RS["ablage_html"]
    z["raster_ablage_html_nur_text"] = (h_["vor"] == [1, 0] and "H1" in h_["z"]["body"] and "H2" in h_["z"]["body"]
                                        and "<script" not in h_["z"]["body"] and "onerror" not in h_["z"]["body"]
                                        and h_["ereignis"]["x"] is None and h_["ereignis"]["y"] is None)
    b_ = RS["ablage_zu_breit"]
    z["raster_ablage_zu_breit"] = b_["vor"] == [1, 2] and b_["z"]["body"] == raster

    SU = R["suche"]
    z["suche_findet_1500"] = SU["feld_gross"] and SU["findet_1500"]["sel"] == 1500
    e_ = SU["ersetzen"]
    z["suche_alle_ein_undo"] = bool(e_.get("geaendert")) and bool(e_.get("ein_undo"))
    z["suche_esc_laesst_editor_offen"] = SU["esc_feld"] and not SU["esc"]["feld"] and SU["esc"]["offen"]
    z["suche_treffer_aufgedeckt"] = SU["aufgedeckt_feld"] and "**wichtige" in (SU.get("aufgedeckt_dom") or "")

    tb = R["tabelle_breite"]
    breit = [h for h in tb["huellen"] if h["scroll"] > h["client"] + 1]
    z["tabelle_breite"] = (bool(tb["huellen"]) and bool(breit) and all(h["breite"] <= tb["container"] + 1 for h in tb["huellen"])
                           and not tb["seite_breiter"])

    la = R["ladeansicht"]
    z["ladeansicht"] = (not la["bei100"]["laedt"] and la["bei100"]["alter_text"] and la["bei100"]["alter_titel"]
                        and la["bei450"]["editor_da"] and not la["bei450"]["alter_text"] and not la["bei450"]["alter_titel"]
                        and la["nachher_titel"])
    ra = R["rail"]
    z["rail_fest"] = (max(ra["ueberlauf"].values()) > 0 and ra["alle_items_da"]
                      and all(ra["oben"].values()) and all(ra["unten"].values()))
    z["flaechen"] = len(R["flaechen"]) == soll["flaechen"]["toene"]
    lk = R["listenkopf"]
    z["listenkopf"] = lk["kopf"] == lk["liste"] and lk["backdrop"] in ("none", "")

    fehlt = set(spec.ZELLEN) - set(z)
    extra = set(z) - set(spec.ZELLEN)
    if fehlt or extra:
        raise SystemExit("Zellen passen nicht zur Spec: fehlt %s, extra %s" % (sorted(fehlt), sorted(extra)))
    return {n: bool(z[n]) for n in spec.ZELLEN}


def main() -> int:
    if not E2E.exists():
        raise SystemExit("Playwright-venv fehlt: %s" % E2E)
    soll = spec.soll_fuer_lauf(GEGENLAUF)
    creds = b14._setup()
    beleg = {"plan": "docs/concepts/phase11_editor_plan_block1.md B1.0", "stand": spec.STAND, "referenz": RESULT.name,
             "gegenlauf": GEGENLAUF, "soll": soll, "fixtures": len(spec.NEUE_FIXTURES), "browser": {}}
    try:
        for br in BROWSERS:
            roh = ein_browser(br, creds, soll)
            roh["zellen"] = zellen(roh, soll)
            roh["rot"] = [n for n, v in roh["zellen"].items() if not v]
            roh["abweichungen"] = [n for n, v in roh["zellen"].items() if v != spec.ERWARTET_BASIS[n]]
            roh["klickgenauigkeit"] = "%d/%d" % (roh["roh"]["klick30"]["treffer_beide"], roh["roh"]["klick30"]["ziele"])
            beleg["browser"][br] = roh
            print(br, roh.get("browser_version"), "rot:", len(roh["rot"]), "von", len(roh["zellen"]),
                  "abweichend:", roh["abweichungen"], file=sys.stderr)
    finally:
        b14._stop()
        for p in (STATIC_KOPIE, b14.CRED_DIR, b14.DATA_ROOT):
            shutil.rmtree(p, ignore_errors=True)
        for p in (FIXTURE_JSON, IDS_JSON, b14.AUTH_DB, b14.TLS_KEY, b14.TLS_CERT):
            Path(p).unlink(missing_ok=True)
    if GEGENLAUF:
        basis = json.loads(RESULT.read_text(encoding="utf-8"))
        for br, roh in beleg["browser"].items():
            alt = basis["browser"][br]["zellen"]
            roh["gekippt"] = sorted(n for n in roh["zellen"] if roh["zellen"][n] != alt[n])
        beleg["kippt_soll"] = sorted(spec.GEGENLAEUFE[GEGENLAUF]["kippt"])
        beleg["kippt_genau"] = all(r["gekippt"] == beleg["kippt_soll"] for r in beleg["browser"].values())
        ziel = HIER / ("p11_writer_probe_gegenlauf_%s.json" % GEGENLAUF)
        # [2026-11-14, Orchestrierung nach B1.1] Der Gegenlauf-Beleg trägt nur den Beweis (`zellen`,
        # `gekippt`, `kippt_genau`); die Rohdaten (`roh`, ≈ 19 KB je Browser) gehen nach /tmp. B1.14 baut
        # einen Gegenlauf je Zelle — mit Rohdaten wären das ≈ 3 MB JSON im Repo. Wächter:
        # `test_counter_run_evidence_carries_no_raw_data`.
        roh_ziel = Path("/tmp") / ("p11_writer_probe_gegenlauf_%s_roh.json" % GEGENLAUF)
        roh_ziel.write_text(json.dumps(beleg, ensure_ascii=False) + "\n", encoding="utf-8")
        for eintrag in beleg["browser"].values():
            eintrag.pop("roh", None)
            eintrag.pop("platte_bytes_zelle", None)
    elif BROWSER == "beide":
        ziel = RESULT
    else:
        ziel = Path("/tmp") / ("p11_writer_probe_%s.json" % BROWSER)
    ziel.write_text(json.dumps(beleg, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("BELEG:", ziel.name, {br: r["rot"] for br, r in beleg["browser"].items()})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
