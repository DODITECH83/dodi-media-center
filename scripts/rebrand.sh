#!/usr/bin/env bash
# Applica il livello DMC al sorgente di Kodi: rebranding, skin DoDi, opzioni slim.
#
# Uso: scripts/rebrand.sh [cartella_kodi] [--default-skin] [--strip-languages]
#   --default-skin     imposta skin.dodi come skin predefinita (solo quando la skin e' completa)
#   --strip-languages  tiene solo le lingue en_gb e it_it (build piu' leggero)
#
# NOTA: e' una prima versione. Dopo ogni cambio di versione di Kodi controlla
# l'elenco "occorrenze residue" stampato alla fine e rifinisci a mano.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck disable=SC1091
source "$ROOT/upstream.env"

SRC=""
DEFAULT_SKIN=0
STRIP_LANG=0
for arg in "$@"; do
  case "$arg" in
    --default-skin)    DEFAULT_SKIN=1 ;;
    --strip-languages) STRIP_LANG=1 ;;
    *)                 SRC="$arg" ;;
  esac
done
SRC="${SRC:-$ROOT/work/kodi}"

if [ ! -f "$SRC/version.txt" ]; then
  echo "[DMC] version.txt non trovato in $SRC (esegui prima scripts/fetch_upstream.sh)" >&2
  exit 1
fi

echo "[DMC] 1/5 Identita' in version.txt"
# Il nome usato per binario e cartella dati non deve contenere spazi: usiamo la sigla.
sed -i -E "s/^APP_NAME .*/APP_NAME ${DMC_SHORT}/" "$SRC/version.txt"
sed -i -E "s/^COMPANY_NAME .*/COMPANY_NAME Adry-Doditech/" "$SRC/version.txt"
if grep -qE '^APP_PACKAGE ' "$SRC/version.txt"; then
  sed -i -E "s/^APP_PACKAGE .*/APP_PACKAGE ${DMC_ANDROID_PACKAGE}/" "$SRC/version.txt"
else
  echo "[DMC]   APP_PACKAGE non presente in version.txt: il package Android va impostato a mano"
fi

echo "[DMC] 2/5 Nome visibile nelle stringhe inglesi"
rebrand_po() {
  # $1 = file .po, $2 = campo da modificare (msgid per en_gb, msgstr per le traduzioni)
  if [ -f "$1" ]; then
    # Salta le righe che citano la fondazione o il sito.
    sed -i -E "/^$2 /{/Foundation|XBMC|kodi\.tv/! s/Kodi/${DMC_NAME}/g}" "$1"
  else
    echo "[DMC]   $1 non trovato: salto"
  fi
}
# In en_gb il testo inglese sta in msgid; nelle traduzioni sta in msgstr.
rebrand_po "$SRC/addons/resource.language.en_gb/resources/strings.po" msgid
rebrand_po "$SRC/addons/resource.language.it_it/resources/strings.po" msgstr

echo "[DMC] 3/5 Skin DoDi"
rm -rf "$SRC/addons/skin.dodi"
cp -r "$ROOT/skin/skin.dodi" "$SRC/addons/skin.dodi"
ADDONS_TXT="$SRC/cmake/installdata/common/addons.txt"
if [ -f "$ADDONS_TXT" ]; then
  if ! grep -q 'skin\.dodi' "$ADDONS_TXT"; then
    # Duplica la riga di Estuary sostituendo il nome, cosi' la skin viene installata col build.
    if grep -q 'skin\.estuary' "$ADDONS_TXT"; then
      sed -i -E 's/^(.*)skin\.estuary(.*)$/&\n\1skin.dodi\2/' "$ADDONS_TXT"
    else
      echo "[DMC]   riga skin.estuary non trovata in addons.txt: aggiungi skin.dodi a mano"
    fi
  fi
else
  echo "[DMC]   addons.txt non trovato: controlla come questa versione di Kodi elenca gli addon inclusi"
fi
if [ "$DEFAULT_SKIN" -eq 1 ]; then
  sed -i 's#<default>skin.estuary</default>#<default>skin.dodi</default>#' "$SRC/system/settings/settings.xml"
  echo "[DMC]   skin.dodi impostata come predefinita"
else
  echo "[DMC]   skin predefinita invariata (Estuary). Usa --default-skin quando DoDi e' completa"
fi

echo "[DMC] 4/5 Lingue"
if [ "$STRIP_LANG" -eq 1 ]; then
  find "$SRC/addons" -maxdepth 1 -type d -name 'resource.language.*' \
    ! -name 'resource.language.en_gb' ! -name 'resource.language.it_it' \
    -exec rm -rf {} +
  echo "[DMC]   tenute solo en_gb e it_it"
else
  echo "[DMC]   tutte le lingue mantenute"
fi

echo "[DMC] 5/5 Controllo occorrenze residue"
echo "  - file con 'org.xbmc.kodi':   $(grep -rIl 'org\.xbmc\.kodi' "$SRC" 2>/dev/null | grep -v '/\.git/' | wc -l)"
echo "  - file con 'Kodi' in tools/android e project/: $(grep -rIl 'Kodi' "$SRC/tools/android" "$SRC/project" 2>/dev/null | wc -l)"
echo "[DMC] Rebranding di base completato. Icone e loghi DMC vanno copiati da branding/ (vedi ROADMAP)."
