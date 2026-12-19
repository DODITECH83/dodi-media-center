#!/usr/bin/env bash
# Scarica Kodi alla versione indicata in upstream.env dentro work/kodi
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck disable=SC1091
source "$ROOT/upstream.env"

DEST="${1:-$ROOT/work/kodi}"

if [ -d "$DEST/.git" ] || [ -f "$DEST/version.txt" ]; then
  echo "[DMC] $DEST esiste gia': lo riuso. Cancellalo per ripartire da zero."
  exit 0
fi

mkdir -p "$(dirname "$DEST")"
echo "[DMC] Clono $KODI_REPO ($KODI_REF) in $DEST"
git clone --depth 1 --branch "$KODI_REF" "$KODI_REPO" "$DEST"
echo "[DMC] Fatto. Ora esegui: scripts/rebrand.sh $DEST"
