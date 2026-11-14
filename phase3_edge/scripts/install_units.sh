#!/usr/bin/env bash
#
# install_units.sh — ersetzt die sechs Platzhalter (__REPO_ROOT__, __DATA_ROOT__, __VENV__,
# __ALLOWED_HOSTS__, __AUTH_MODE__, __PUBLIC_BASE_URL__) in den Unit-Vorlagen aus
# phase3_edge/local.env und installiert die Ergebnisse nach /etc/systemd/system/. Bricht ab,
# wenn local.env fehlt oder ein Platzhalter unersetzt bleibt (Plan §4 Step 4, P4 §5 Step 7).
#
# **P4 Step 7:** `sharefyx-mcp.service` zog nach `phase4_auth/systemd/` um (die MCP-Unit ist ab
# P4 inhaltlich eine P4-Unit — StateDirectory, zweites Credential, zwei neue Environment-Zeilen).
# Die beiden Backup-Units (`sharefyx-backup.service`/`.timer`) bleiben in `phase3_edge/systemd/`
# — dieses Skript bleibt P3-Eigentum, liest jetzt aber aus **beiden** Verzeichnissen.
#
# Legt KEINE Credential-Datei an — das ist ein manueller Schritt des Nikingers (Plan §2.1,
# README.md „Rotation im Dienstbetrieb").
#
# **P5 Step 1 (S7):** `phase5_ui/systemd/sharefyx-purge.{service,timer}` (Auth-Store-Purge,
# `authctl.py purge-expired`) kommt als drittes Quellverzeichnis dazu — kein neuer Platzhalter,
# dieselben sechs wie bisher.
#
# **P5 Step 8:** drei OPTIONALE Platzhalter für die Staging-Unit (`__STAGING_PORT__`,
# `__STAGING_DATA_ROOT__`, `__STAGING_BASE_URL__`). Optional mit Default, nicht Pflicht: sonst
# bräche dieses Skript auf jeder bestehenden Installation ab, sobald die neue Unit dazukommt.
# Ebenfalls neu hier: `sharefyx-authbackup.{service,timer}` (P5-R) — keine eigenen Platzhalter.
#
# **[2026-11-14, P11 B0.3]:** zwei weitere OPTIONALE Platzhalter, `__STAGING_REPO_ROOT__` und
# `__STAGING_VENV__` (Vorgabe: `REPO_ROOT` und `VENV`) — die Probe-Instanz läuft aus einem eigenen
# Release-Link (`/opt/sharefyx/staging`), nicht aus dem der Produktion. Ohne die zwei Zeilen in
# `local.env` rendert alles wie vorher. Dazu ein **Unit-Filter**: mit Argumenten werden nur die
# genannten Units installiert (`sharefyx-staging.service`), `enable --now sharefyx-mcp.service` läuft
# dann NICHT — die Produktion wird weder neu geschrieben noch angefasst. Zwei Nähte für Tests:
# `SHAREFYX_SYSTEMD_DEST` (Ziel statt /etc/systemd/system) und `SHAREFYX_SYSTEMCTL` (Stub).
#
# Aufruf: sudo phase3_edge/scripts/install_units.sh [<unit> …]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PHASE_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
REPO_DIR="$(cd "$PHASE_DIR/.." && pwd)"
LOCAL_ENV="$PHASE_DIR/local.env"
SYSTEMD_SRCS=("$PHASE_DIR/systemd" "$REPO_DIR/phase4_auth/systemd" "$REPO_DIR/phase5_ui/systemd")
SYSTEMD_DEST="${SHAREFYX_SYSTEMD_DEST:-/etc/systemd/system}"
SYSTEMCTL="${SHAREFYX_SYSTEMCTL:-systemctl}"

if [[ ! -f "$LOCAL_ENV" ]]; then
  echo "ABBRUCH: $LOCAL_ENV fehlt. cp phase3_edge/local.env.example phase3_edge/local.env, dann ausfüllen." >&2
  exit 1
fi

# S8 (Sicherheits-Review 2026-07-29): `local.env` gehört `savefyx`, dieses Skript läuft aber
# unter `sudo` als root. `source` würde beliebigen Bash-Code aus einer `savefyx`-schreibbaren
# Datei als root ausführen. Striktes KEY=VALUE-Parsen statt `source` schließt das — es wird nie
# Shell-Code interpretiert, nur einfache Zuweisungen aus Zeilen, die exakt diesem Muster
# entsprechen. (Das Review nennt genau dieses Parsen als eigene Fix-Skizze; die Plan-Tabelle
# forderte stattdessen eine root-Ownership-Prüfung per `stat` — das widerspräche aber dem
# dokumentierten Modell, in dem `savefyx` `local.env` selbst anlegt, siehe README.md/Runbook.)
while IFS= read -r _line || [[ -n "$_line" ]]; do
  [[ -z "$_line" || "$_line" == \#* ]] && continue
  if [[ ! "$_line" =~ ^[A-Za-z_][A-Za-z0-9_]*\=.*$ ]]; then
    echo "ABBRUCH: $LOCAL_ENV enthält eine Zeile, die kein KEY=VALUE ist: ${_line}" >&2
    exit 1
  fi
  declare "${_line%%=*}=${_line#*=}"
done < "$LOCAL_ENV"

# Warnung, kein Abbruch (P4 Step 7, 2026-07-29): ohne 127.0.0.1 in ALLOWED_HOSTS beantwortet der
# Dienst unter AUTH_MODE=both|oauth jede lokale Anfrage mit "400 Invalid host header" — das
# TrustedHostMiddleware der Wurzel-App bekommt genau diese Liste (mcpserver/app.py ::
# create_app()). Betroffen: oauth_smoke.py --base-url (P4-Runbook Schritt 4), diagnose.sh
# Prüfung 2, jedes lokale curl auf /health. Kein Abbruch, weil eine Maschine, die nie lokal
# geprüft wird, damit legitim laufen kann.
if [[ -n "${ALLOWED_HOSTS:-}" && "${AUTH_MODE:-}" != "token" && ",${ALLOWED_HOSTS}," != *",127.0.0.1,"* ]]; then
  echo "WARNUNG: ALLOWED_HOSTS enthält kein 127.0.0.1 — lokale Aufrufe (oauth_smoke.py" \
       "--base-url, diagnose.sh, curl /health) bekommen '400 Invalid host header'." >&2
fi

for var in REPO_ROOT DATA_ROOT VENV ALLOWED_HOSTS AUTH_MODE PUBLIC_BASE_URL; do
  if [[ -z "${!var:-}" ]]; then
    echo "ABBRUCH: $var ist in $LOCAL_ENV leer oder fehlt." >&2
    exit 1
  fi
done

# [2026-08-05, P5 Step 8] Staging-Platzhalter. Bewusst OPTIONAL mit Default statt Pflicht: eine
# Maschine, die nur produktiv läuft, soll nicht plötzlich an einer fehlenden Zeile in local.env
# scheitern — sonst würde dieses Skript beim nächsten `install_units.sh` auf jeder bestehenden
# Installation abbrechen. Wer Staging nicht benutzt, bekommt eine installierte, aber nicht
# aktivierte Unit (dieses Skript ruft `enable --now` nur für sharefyx-mcp.service auf).
STAGING_PORT="${STAGING_PORT:-8766}"
STAGING_DATA_ROOT="${STAGING_DATA_ROOT:-${DATA_ROOT}-staging}"
STAGING_BASE_URL="${STAGING_BASE_URL:-${PUBLIC_BASE_URL}:${STAGING_PORT}}"
# [2026-11-14, P11 B0.3] Die Probe-Instanz läuft aus eigenem Release-Link; ohne die zwei Zeilen in
# local.env bleibt die Staging-Unit, wie sie war (Release der Produktion).
STAGING_REPO_ROOT="${STAGING_REPO_ROOT:-${REPO_ROOT}}"
STAGING_VENV="${STAGING_VENV:-${VENV}}"

shopt -s nullglob
units=()
for src in "${SYSTEMD_SRCS[@]}"; do
  units+=("$src"/*.service "$src"/*.timer)
done
shopt -u nullglob

# [2026-11-14, P11 B0.3] Unit-Filter: nur die genannten Units installieren. Ein unbekannter Name
# bricht ab, bevor irgendetwas geschrieben wird.
filtered=0
if [[ $# -gt 0 ]]; then
  filtered=1
  wanted=("$@")
  selected=()
  for want in "${wanted[@]}"; do
    found=""
    for unit in "${units[@]}"; do
      if [[ "$(basename "$unit")" == "$want" ]]; then
        found="$unit"
        break
      fi
    done
    if [[ -z "$found" ]]; then
      echo "ABBRUCH: Unit '$want' gibt es in keinem Quellverzeichnis (${SYSTEMD_SRCS[*]})." >&2
      exit 1
    fi
    selected+=("$found")
  done
  units=("${selected[@]}")
fi

if [[ ${#units[@]} -eq 0 ]]; then
  echo "ABBRUCH: keine Unit-Dateien in ${SYSTEMD_SRCS[*]} gefunden." >&2
  exit 1
fi

mkdir -p "$SYSTEMD_DEST"

for unit in "${units[@]}"; do
  name="$(basename "$unit")"
  dest="$SYSTEMD_DEST/$name"
  sed \
    -e "s#__REPO_ROOT__#${REPO_ROOT}#g" \
    -e "s#__DATA_ROOT__#${DATA_ROOT}#g" \
    -e "s#__VENV__#${VENV}#g" \
    -e "s#__ALLOWED_HOSTS__#${ALLOWED_HOSTS}#g" \
    -e "s#__AUTH_MODE__#${AUTH_MODE}#g" \
    -e "s#__PUBLIC_BASE_URL__#${PUBLIC_BASE_URL}#g" \
    -e "s#__STAGING_PORT__#${STAGING_PORT}#g" \
    -e "s#__STAGING_DATA_ROOT__#${STAGING_DATA_ROOT}#g" \
    -e "s#__STAGING_BASE_URL__#${STAGING_BASE_URL}#g" \
    -e "s#__STAGING_REPO_ROOT__#${STAGING_REPO_ROOT}#g" \
    -e "s#__STAGING_VENV__#${STAGING_VENV}#g" \
    -e "s#__LEGACY_ORIGIN__#${LEGACY_ORIGIN:-}#g" \
    -e "s#__LEGACY_UNTIL__#${LEGACY_UNTIL:-}#g" \
    "$unit" > "$dest"

  if grep -qE '__[A-Z_]+__' "$dest"; then
    echo "ABBRUCH: $dest enthält noch einen unaufgelösten Platzhalter." >&2
    rm -f "$dest"
    exit 1
  fi
  echo "installiert: $dest"
done

$SYSTEMCTL daemon-reload
if [[ "$filtered" == "1" ]]; then
  echo "Unit-Filter aktiv: nur ${#units[@]} Unit(s) installiert; sharefyx-mcp.service weder neu" \
       "geschrieben noch gestartet (kein enable --now)."
  exit 0
fi
$SYSTEMCTL enable --now sharefyx-mcp.service

echo "sharefyx-mcp.service installiert und gestartet."
echo "Credential-Dateien (/etc/sharefyx/spaces.cred, /etc/sharefyx/auth-users.cred) sind NICHT" \
     "Teil dieses Skripts — siehe README.md, Abschnitt 'Token ausgeben, rotieren, widerrufen'" \
     "bzw. phase4_auth/CLAUDE.md fürs Auth-Credential."
