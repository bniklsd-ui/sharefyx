// P10.5, Block 4 (2026-10-22), Z3/Z4 — der Ladezustand.
//
// Auf der langsamen Strecke wartet der Mensch mehrere Sekunden, ohne zu sehen, ob gearbeitet
// wird (M1: `/overview` 4,8 s). Dieser Baustein sagt „es läuft noch" — aber **erst ab 200 ms**.
// Darunter gibt es kein Flackern: ein schneller Abruf soll den Bildschirm nicht überhaupt
// anflackern. Die 200 ms sind die Grenze aus dem Plan (Block 4, Schritt 4.4), dieselbe Zahl
// wie in der Abnahme P10.5-17 („Ladezustand genau ab 200 ms").
//
// **Der Platzhalter trägt nie eine Versionsangabe** (P10.5-S). Das ist hier nicht nur
// Konvention, sondern by construction: dieses Modul schreibt **keinen Text** in die
// Oberfläche — es setzt eine CSS-Klasse, und das Gerüst entsteht rein aus CSS. Damit kann
// hier weder eine Versionsnummer noch ein Zähler erscheinen, und nichts davon kann je in
// einen Schreibvorgang gelangen.
//
// **Warum eine eigene Datei:** vier Aufrufstellen (Übersicht, Liste, Item-Öffnen, Karte) brauchen
// dieselbe Logik. Eine Datei statt vier Kopien — dieselbe Begründung wie bei `state.js` und
// `api.js` in diesem Projekt.

// Wie viele Abrufe hängen **gerade** an einem Element? Zwei können es gleichzeitig geben:
// der 20-s-Poll und ein Schreibvorgang, oder der Poll und der Aktualisieren-Knopf. Ohne
// Zähler würde der **schnellere** Abruf die Klasse abnehmen, während der langsamere noch
// läuft — der Ladezustand verschwände, obwohl noch etwas kommt. Der Zähler läuft je Element
// und die Klasse fällt erst, wenn der **letzte** Abruf fertig ist.
var offeneLadezustaende = new WeakMap();

// Setzt die Klasse `is-loading` auf `el`, solange `promise` nach `delayMs` noch offen ist.
// P11 B1.1 (F1): `wechselKlasse` (z. B. `is-wechsel`) wird zusammen mit `is-loading` gesetzt und
// im selben Zweig entfernt; sie blendet den alten Inhalt aus, damit unter dem Gerüst kein
// fremder Text steht.
// Gibt das Promise **unverändert** zurück: der Aufrufer hängt seine eigenen `.then()` an
// dasselbe Promise, und die Reihenfolge bleibt: der Abruf löst auf, die Klasse fällt, der
// Inhalt wird gezeichnet — alles vor dem nächsten Bild.
export function withLoading(el, promise, { delayMs = 200, wechselKlasse = null } = {}) {
  if (!el || !promise || typeof promise.then !== "function") return promise;
  var finished = false;
  var timer = null;

  offeneLadezustaende.set(el, (offeneLadezustaende.get(el) || 0) + 1);

  function done() {
    finished = true;
    if (timer !== null) {
      window.clearTimeout(timer);
      timer = null;
    }
    var offen = (offeneLadezustaende.get(el) || 1) - 1;
    offeneLadezustaende.set(el, offen);
    if (offen <= 0) {
      offeneLadezustaende.delete(el);
      el.classList.remove("is-loading");
      if (wechselKlasse) el.classList.remove(wechselKlasse);
    }
  }

  // Zwei Zweige, **ein** Handler: ein Fehler muss den Ladezustand genauso beenden wie ein
  // Erfolg — sonst bliebe das Gerüst bei einem 500er für immer stehen. Der abgeleitete Promise
  // löst in beiden Fällen auf (die Ablehnung ist damit behandelt), das ursprüngliche Promise
  // bleibt unangetastet und wird vom Aufrufer quittiert.
  promise.then(done, done);

  timer = window.setTimeout(function () {
    timer = null;
    if (!finished) {
      el.classList.add("is-loading");
      if (wechselKlasse) el.classList.add(wechselKlasse);
    }
  }, delayMs);

  return promise;
}
