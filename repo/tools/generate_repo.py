#!/usr/bin/env python3
"""Genera il repository addon di DMC.

Per ogni addon trovato in:
  - repo/repository.dodi        (l'addon "repository" da installare per primo)
  - repo/src/*                  (addon pubblicati dal progetto)
  - skin/skin.*                 (solo con --include-skins: attivalo quando la skin DoDi e' completa)
crea  <out>/<id>/<id>-<versione>.zip,  piu' <out>/addons.xml e <out>/addons.xml.md5.

Uso:
  python3 repo/tools/generate_repo.py --base-url https://utente.github.io/dodi-media-center/repo --out _site/repo
"""
import argparse
import hashlib
import shutil
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parents[1]
ROOT = REPO_DIR.parent
EXCLUDE_DIRS = {".git", "__pycache__", ".github"}
EXCLUDE_SUFFIX = {".pyc", ".pyo"}


def find_addons(include_skins=False):
    candidates = [REPO_DIR / "repository.dodi"]
    candidates += sorted((REPO_DIR / "src").glob("*"))
    if include_skins:
        candidates += sorted((ROOT / "skin").glob("skin.*"))
    return [p for p in candidates if p.is_dir() and (p / "addon.xml").exists()]


def build_addon(src: Path, out: Path, base_url: str):
    xml_text = (src / "addon.xml").read_text(encoding="utf-8").replace("{{BASE_URL}}", base_url)
    root = ET.fromstring(xml_text)
    addon_id, version = root.attrib["id"], root.attrib["version"]

    dest = out / addon_id
    dest.mkdir(parents=True, exist_ok=True)
    zip_path = dest / f"{addon_id}-{version}.zip"

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(src.rglob("*")):
            rel = f.relative_to(src)
            if f.is_dir() or EXCLUDE_DIRS & set(rel.parts) or f.suffix in EXCLUDE_SUFFIX:
                continue
            arc = f"{addon_id}/{rel.as_posix()}"
            if rel.as_posix() == "addon.xml":
                zf.writestr(arc, xml_text)       # con l'URL gia' sostituito
            else:
                zf.write(f, arc)

    # Copia le immagini dichiarate in <assets> accanto allo zip (le usa Kodi per l'anteprima)
    for tag in ("icon", "fanart", "banner", "clearlogo"):
        for el in root.iter(tag):
            asset = (el.text or "").strip()
            if asset and (src / asset).exists():
                target = dest / asset
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src / asset, target)

    return root, addon_id, version


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base-url", default="http://localhost:8000/repo",
                    help="URL pubblico della cartella del repository (senza slash finale)")
    ap.add_argument("--out", default=str(ROOT / "_site" / "repo"), help="cartella di output")
    ap.add_argument("--include-skins", action="store_true", help="pubblica anche le skin in skin/")
    args = ap.parse_args()

    base_url = args.base_url.rstrip("/")
    out = Path(args.out)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    addons = find_addons(args.include_skins)
    if not addons:
        sys.exit("Nessun addon trovato.")

    parts = []
    for src in addons:
        root, addon_id, version = build_addon(src, out, base_url)
        parts.append(ET.tostring(root, encoding="unicode").strip())
        print(f"  + {addon_id} {version}")

    addons_xml = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<addons>\n'
    addons_xml += "\n".join(parts) + "\n</addons>\n"
    (out / "addons.xml").write_text(addons_xml, encoding="utf-8")
    md5 = hashlib.md5(addons_xml.encode("utf-8")).hexdigest()
    (out / "addons.xml.md5").write_text(md5, encoding="utf-8")
    print(f"Repository generato in {out} ({len(addons)} addon) - md5 {md5}")


if __name__ == "__main__":
    main()
