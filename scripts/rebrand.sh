#!/usr/bin/env bash
# Applica il livello DMC al sorgente di Kodi (identita', stringhe, grafica, skin DoDi).
# Tutto il lavoro e' in scripts/dmc_rebrand.py; questo file serve solo a trovare Python.
#
# Uso: scripts/rebrand.sh [cartella_kodi] [--keep-estuary] [--strip-languages]
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

PY=""
for c in python python3 py; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info[0] == 3 else 1)' >/dev/null 2>&1; then
    PY="$c"; break
  fi
done
[ -n "$PY" ] || { echo "[DMC] Python 3 non trovato" >&2; exit 1; }

ARGS=()
SRC=""
for arg in "$@"; do
  case "$arg" in
    --default-skin) ;;                       # ora e' il comportamento di default
    --keep-estuary|--strip-languages) ARGS+=("$arg") ;;
    *) SRC="$arg" ;;
  esac
done
SRC="${SRC:-$ROOT/work/kodi}"

exec "$PY" "$ROOT/scripts/dmc_rebrand.py" "$SRC" "${ARGS[@]+"${ARGS[@]}"}"
