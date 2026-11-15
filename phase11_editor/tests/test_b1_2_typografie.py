"""P11 B1.2 (2026-11-14): statische Wächter für Typografie, Lesebreite, Flächen und den Rückbau.

Die Messung im Browser (`schrift`, `flaechen`, `tabelle_breite`) macht die Writer-Probe; diese Wächter halten die
Stellen fest, an denen ein späterer Schritt die Entscheidung still zurücknehmen könnte.
"""
import re
from pathlib import Path

S = Path(__file__).resolve().parents[2] / "phase5_ui" / "webui" / "static"


def _lies(rel):
    return (S / rel).read_text("utf-8")


def _ohne_kommentare(css):
    return re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)


def _regel(css, selektor):
    m = re.search(r"(?:^|\n)" + re.escape(selektor) + r"\s*\{([^}]*)\}", css)
    assert m, selektor + " fehlt"
    return m.group(1)


def test_der_editor_traegt_die_schrift_der_lesesicht():
    css = _ohne_kommentare(_lies("app.css"))
    cm = _regel(css, ".CodeMirror")
    assert "font-family: var(--font-ui)" in cm and "font-size: var(--fs-body)" in cm
    # feste Laenge: die Zeilen springen sonst (P10.5 Block 13.1); 26 px = 1,6 x 16 px gerundet
    assert re.search(r"line-height:\s*26px;", cm)
    assert "font-size: var(--fs-page)" in _regel(css, ".CodeMirror .cm-header-1")
    assert "font-size: var(--fs-title)" in _regel(css, ".CodeMirror .cm-header-2")
    h3 = re.search(r"\.CodeMirror \.cm-header-3,[^{]*\{([^}]*)\}", css).group(1)
    assert "font-size: var(--fs-body)" in h3
    for sel in (".CodeMirror .cm-header", ".CodeMirror .cm-comment"):
        assert "line-height: 0" in _regel(css, sel), sel + ": keine eigene Zeilenbox"
    code = _regel(css, ".CodeMirror .cm-comment")
    assert "font-family: var(--font-mono)" in code and "font-size: 13px" in code


def test_editor_und_lesesicht_teilen_die_lesebreite():
    css = _ohne_kommentare(_lies("app.css"))
    # [2026-11-15, B1.2b, Nikinger: "die Raender sind ziemlich gross"] `--lesebreite` ist nur noch die
    # Obergrenze (90rem, vorher feste 46rem); darunter fuellt die Spalte die Flaeche bis auf
    # `--seitenrand` (48-128 px). Mit dem alten Wert 46rem waere dieser Waechter rot.
    assert re.search(r"--lesebreite:\s*90rem;", css)
    assert re.search(r"--seitenrand:\s*clamp\(3rem,\s*7vw,\s*8rem\);", css)
    for sel in (".CodeMirror-lines", ".editor__textarea"):
        assert "var(--seitenrand)" in _regel(css, sel), sel
    assert "max(var(--seitenrand)" in _regel(css, ".preview")
    assert "max-width: var(--lesebreite)" in _regel(css, ".CodeMirror-lines")
    assert "margin: 0 auto" in _regel(css, ".CodeMirror-lines")
    assert "max-width: var(--lesebreite)" in _regel(css, ".editor__textarea")
    assert "var(--lesebreite)" in _regel(css, ".preview")
    assert "72ch" not in css


def test_breite_tabellen_scrollen_in_widget_und_lesesicht():
    css = _ohne_kommentare(_lies("app.css"))
    widget = _regel(css, ".CodeMirror .sfx-tabelle")
    assert "max-width: 100%" in widget and "overflow-x: auto" in widget
    lese = _regel(css, ".preview:not(.sfx-tabelle) table")
    assert "overflow-x: auto" in lese and "max-width: 100%" in lese


def test_der_editor_hat_zwei_flaechentoene():
    css = _ohne_kommentare(_lies("app.css"))
    root = re.search(r":root\s*\{(.*?)\n\}", css, re.DOTALL).group(1)
    tok = dict(re.findall(r"--([a-z-]+):\s*([^;]+);", root))
    assert tok["leiste"].strip() == "var(--surface-raised)"
    assert tok["panel-body"].strip() == "var(--editor-bg)"
    for t in ("panel-body-head", "panel-meta", "panel-meta-head"):
        assert tok[t].strip() == "var(--leiste)", t
    assert "background: var(--leiste)" in _regel(css, ".editor__append")
    assert "background: var(--leiste)" in _regel(css, ".editor__head")


def test_die_toten_teile_sind_weg_die_lebenden_bleiben():
    html, js, css = _lies("app.html"), _lies("js/editor.js"), _lies("app.css")
    assert "editor-preview" not in html and "editor__preview" not in html
    assert "editorPreviewEl" not in js
    assert "toolbar-btn--wide" not in css
    assert "function setRawMode" in js          # nicht tot (ED-5)
    assert re.search(r"^\.glass\b", css, re.M) or ".glass" in css


def test_die_versionsnummer_liegt_vor_dem_editor():
    """Randbefund: `.CodeMirror` ist `position: relative` und lag über der Nummer (abgeschnittenes „v1")."""
    css = _ohne_kommentare(_lies("app.css"))
    nummer = _regel(css, ".version-band__number")
    assert "z-index: 1" in nummer and "pointer-events: none" in nummer


def test_cm_misst_nach_dem_laden_der_schrift_neu():
    """V225: ohne `refresh()` nach `document.fonts.ready` misst CM5 mit der Ersatzschrift."""
    js = _lies("js/editor.js")
    assert "document.fonts.ready.then(function () { if (cm) cm.refresh(); })" in js
