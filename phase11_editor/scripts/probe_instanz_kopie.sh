#!/usr/bin/env bash
#
# probe_instanz_kopie.sh — kopiert den DATA_ROOT der Produktion in den DATA_ROOT der Probe-Instanz
# (P11-K, Schritt B0.3). Eine Richtung: echt -> Kopie. Die Quelle wird nur gelesen.
#
# Konfiguration ausschließlich über Umgebungsvariablen, kein Literal im Skript
# (Muster phase3_edge/scripts/backup_data_root.sh):
#   SHAREFYX_DATA_ROOT          Pflicht — Quelle (der echte DATA_ROOT)
#   SHAREFYX_STAGING_DATA_ROOT  Pflicht — Ziel; muss auf "-staging" enden
#
# Bricht ab (Exit 1, nichts wird kopiert), wenn
#   1. beide Pfade dieselbe Stelle meinen (--delete würde die Quelle leeren),
#   2. das Ziel nicht auf "-staging" endet (Schutz vor einem vertauschten Ziel),
#   3. die Quelle fehlt.
#
# `--delete-excluded` löscht auch den alten Index der Kopie (.index.sqlite3*); der Index wird nie
# kopiert (Hard Rule 2: Ableitung). Beim nächsten Start baut Store.__init__ ihn neu auf.
# Danach braucht die Probe-Instanz einen Neustart — erst der lädt die Kopie mit frischem Index.
#
# Ausgabe: genau eine JSON-Zeile auf stdout (Hard Rule 7), aller Fortschritt auf stderr.

set -euo pipefail

SRC="${SHAREFYX_DATA_ROOT:?SHAREFYX_DATA_ROOT muss gesetzt sein}"
DST="${SHAREFYX_STAGING_DATA_ROOT:?SHAREFYX_STAGING_DATA_ROOT muss gesetzt sein}"

# Gleichheit vor allem anderen prüfen: auch über Symlinks und abschließende Schrägstriche.
SRC_REAL="$(realpath -m -- "$SRC")"
DST_REAL="$(realpath -m -- "$DST")"
if [[ "$SRC_REAL" == "$DST_REAL" ]]; then
  echo "ABBRUCH: Quelle und Ziel sind dasselbe Verzeichnis ($SRC_REAL); --delete würde die Quelle leeren." >&2
  exit 1
fi

if [[ "$DST_REAL" != *-staging ]]; then
  echo "ABBRUCH: Ziel '$DST_REAL' endet nicht auf -staging; kopiert wird nur in einen Probe-Ordner." >&2
  exit 1
fi

if [[ ! -d "$SRC_REAL" ]]; then
  echo "ABBRUCH: Quelle '$SRC_REAL' fehlt oder ist kein Verzeichnis." >&2
  exit 1
fi

mkdir -p -- "$DST_REAL"
echo "kopiere $SRC_REAL -> $DST_REAL" >&2
rsync -a --delete --delete-excluded --exclude='.index.sqlite3*' -- "$SRC_REAL/" "$DST_REAL/" >&2

count_md() { find "$1" -path "$1/.git" -prune -o -type f -name '*.md' -print | wc -l; }
printf '{"ts":"%s","source_md":%s,"target_md":%s}\n' \
  "$(date -u +%Y-%m-%dT%H:%M:%S.%3NZ)" "$(count_md "$SRC_REAL")" "$(count_md "$DST_REAL")"
