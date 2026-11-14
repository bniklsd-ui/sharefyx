"""P11 B1.1 (2026-11-14): statische Wächter für Ladeansicht, feste Rail-Fußzeile und Listenkopf."""
import re
from pathlib import Path

S = Path(__file__).resolve().parents[2] / "phase5_ui" / "webui" / "static"


def _lies(rel):
    return (S / rel).read_text("utf-8")


def test_wechselklasse_faellt_im_selben_zweig_wie_is_loading():
    js = _lies("js/loading.js")
    assert "wechselKlasse = null" in js
    assert 'el.classList.remove("is-loading");\n      if (wechselKlasse) el.classList.remove(wechselKlasse);' in js
    assert 'el.classList.add("is-loading");\n      if (wechselKlasse) el.classList.add(wechselKlasse);' in js


def test_select_item_setzt_wechsel_nur_bei_offenem_item():
    js = _lies("js/editor.js")
    assert 'shellEl.dataset.view === "detail" ? "is-wechsel" : null' in js
    assert "{ wechselKlasse: wechsel }" in js
    css = _lies("app.css")
    assert re.search(r"\.detail\.is-wechsel > \*,[^{]*\.detail\.is-wechsel \.CodeMirror span\.cm-formatting \{ visibility: hidden; \}", css)


def test_scope_zeile_liegt_im_festen_fuss_der_rail():
    tree = _lies("js/tree.js")
    body = tree.split("function renderScopeRow()", 1)[1].split("\nexport function renderRail", 1)[0]
    assert "railTreeEl" not in body
    assert body.count("railScopeEl.appendChild") == 2
    html = _lies("app.html")
    a, b, c = (html.index(x) for x in ('id="rail-tree"', 'id="rail-scope"', 'class="rail__account"'))
    assert a < b < c
    css = _lies("app.css")
    assert re.search(r"\.rail__tree \{[^}]*overflow-y: auto", css)
    assert re.search(r"\.rail \{[^}]*overflow: hidden", css)


def test_listenkopf_ist_schwarz_und_nicht_im_glas():
    css = _lies("app.css")
    assert not re.search(r"^\s*\.list__head,", css, re.M)
    block = re.search(r"\n\.list__head \{([^}]*)\}", css).group(1)
    assert "background: var(--bg-void)" in block and "position: sticky" in block and "border-bottom" in block
