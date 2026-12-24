#!/usr/bin/env python3
"""Applica il livello DMC al sorgente di Kodi: identita', stringhe, grafica, skin DoDi.

Uso:  python3 scripts/dmc_rebrand.py <cartella_kodi> [--keep-estuary] [--strip-languages]
Di solito viene lanciato da scripts/rebrand.sh.
"""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _write_text_lf(self, data, encoding="utf-8", errors=None, newline=None):
    """Scrive mantenendo i fine riga originali del file (CRLF per i .bat di Windows, LF altrimenti)."""
    nl = "\n"
    try:
        with open(self, "rb") as f:
            if b"\r\n" in f.read():
                nl = "\r\n"
    except OSError:
        pass
    with open(self, "w", encoding=encoding, errors=errors, newline=nl) as f:
        return f.write(data)


Path.write_text = _write_text_lf
sys.path.insert(0, str(ROOT / "branding"))

DONATE_EN = ("DoDi Media Center is developed by Adry Doditech and is based on Kodi, an open source project "
             "by the XBMC Foundation, released under the GPL. Thank you for using our software!")
DONATE_IT = ("DoDi Media Center è sviluppato da Adry Doditech ed è basato su Kodi, un progetto open source "
             "della XBMC Foundation, rilasciato con licenza GPL. Grazie per usare il nostro software!")
KODI_RE = re.compile(r"Kodi(?! Foundation| Translation)")


def load_env():
    env = {}
    for line in (ROOT / "upstream.env").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"')
    return env


def set_key(path: Path, key: str, value: str):
    txt = path.read_text(encoding="utf-8")
    pat = re.compile(rf"^{re.escape(key)} .*$", re.M)
    line = f"{key} {value}"
    txt = pat.sub(lambda m: line, txt) if pat.search(txt) else txt.rstrip("\n") + "\n" + line + "\n"
    path.write_text(txt, encoding="utf-8")


def step_identity(src: Path, env):
    vt = src / "version.txt"
    site = env.get("DMC_WEBSITE", "https://github.com")
    set_key(vt, "APP_NAME", env["DMC_SHORT"])
    set_key(vt, "COMPANY_NAME", env["DMC_AUTHOR"])
    set_key(vt, "DEV_NAME", env["DMC_AUTHOR"])
    for k in ("ABOUT_WEBSITE", "FORUM_WEBSITE", "DOCS_WEBSITE", "WEBSITE"):
        set_key(vt, k, site)
    set_key(vt, "APP_PACKAGE", env["DMC_ANDROID_PACKAGE"])
    set_key(vt, "PACKAGE_IDENTITY", "AdryDoditech.DMC")
    set_key(vt, "PACKAGE_DESCRIPTION", f"{env['DMC_NAME']} is a free, open source media center for TV, boxes and PCs.")
    print("[DMC] 1/6 Identita' (nome, autore, sito, package)")


def rewrite_po(path: Path, is_english: bool, donate_id: str, donate_it: bool, name: str):
    text = path.read_text(encoding="utf-8")
    blocks = text.split("\n\n")
    out = []
    for i, block in enumerate(blocks):
        if i == 0 and 'msgid ""' in block:      # intestazione del file
            out.append(block)
            continue
        if donate_id and f'msgctxt "#{donate_id}"' in block:
            comments = [l for l in block.split("\n") if l.startswith("#")]
            if is_english:
                new = [f'msgctxt "#{donate_id}"', f'msgid "{DONATE_EN}"', 'msgstr ""']
            else:
                tr = DONATE_IT if donate_it else DONATE_EN
                new = [f'msgctxt "#{donate_id}"', f'msgid "{DONATE_EN}"', f'msgstr "{tr}"']
            out.append("\n".join(comments + new))
            continue
        field, lines = None, []
        for line in block.split("\n"):
            if line.startswith("msgid "):
                field = "msgid"
            elif line.startswith("msgstr"):
                field = "msgstr"
            elif line.startswith("msgctxt") or line.startswith("#"):
                field = None
            target = "msgid" if is_english else "msgstr"
            if field == target and (line.startswith(target) or line.startswith('"')):
                line = KODI_RE.sub(name, line)
            lines.append(line)
        out.append("\n".join(lines))
    path.write_text("\n\n".join(out), encoding="utf-8")


def step_strings(src: Path, env):
    en = src / "addons/resource.language.en_gb/resources/strings.po"
    donate_id = ""
    if en.exists():
        m = re.search(r'msgctxt "#(\d+)"\nmsgid "Kodi is brought to you', en.read_text(encoding="utf-8"))
        donate_id = m.group(1) if m else ""
    count = 0
    for po in sorted((src / "addons").glob("resource.language.*/resources/strings.po")):
        lang = po.parent.parent.name.replace("resource.language.", "")
        rewrite_po(po, lang == "en_gb", donate_id, lang == "it_it", env["DMC_NAME"])
        count += 1
    print(f"[DMC] 2/6 Stringhe riscritte in {count} lingue (crediti a Kodi mantenuti nella schermata Info)")


def step_core_files(src: Path, env, make_default: bool):
    name = env["DMC_NAME"]
    st = src / "system/settings/settings.xml"
    txt = st.read_text(encoding="utf-8")
    txt = re.sub(r'(id="services\.devicename"[^>]*>\s*<level>\d+</level>\s*<default>)Kodi(</default>)',
                 lambda m: m.group(1) + name + m.group(2), txt)
    if make_default:
        txt = re.sub(r'(id="lookandfeel\.skin"[^>]*>\s*<level>\d+</level>\s*<default>)skin\.estuary(</default>)',
                     lambda m: m.group(1) + "skin.dodi" + m.group(2), txt)
    st.write_text(txt, encoding="utf-8")

    # IMPORTANTE: Kodi abilita le add-on incluse solo se sono nel manifest.
    # Senza questa riga skin.dodi risulta installata ma DISABILITATA e l'avvio fallisce.
    mf = src / "system/addon-manifest.xml"
    mt = mf.read_text(encoding="utf-8")
    if "<addon>skin.dodi</addon>" not in mt:
        new = re.sub(r"([ \t]*)<addon>skin\.estuary</addon>",
                     lambda m: m.group(0) + "\n" + m.group(1) + "<addon>skin.dodi</addon>", mt, count=1)
        if new == mt:
            raise SystemExit("[DMC] ERRORE: skin.estuary non trovata in system/addon-manifest.xml")
        mf.write_text(new, encoding="utf-8")

    # Rete di sicurezza: se la skin scelta non si carica, ripiega su Estuary invece di chiudersi.
    app = src / "xbmc/application/Application.cpp"
    at = app.read_text(encoding="utf-8")
    old = "std::static_pointer_cast<const CSettingString>(setting)->GetDefault();"
    if old in at and "DMC-FALLBACK" not in at:
        at = at.replace(old, '"skin.estuary"; // DMC-FALLBACK', 1)
        app.write_text(at, encoding="utf-8")
    elif "DMC-FALLBACK" not in at:
        raise SystemExit("[DMC] ERRORE: punto di fallback skin non trovato in Application.cpp")

    print("[DMC] PATCH-AVVIO-V2 applicata: skin.dodi nel manifest + ripiego su Estuary")

    cm = src / "CMakeLists.txt"
    lines = cm.read_text(encoding="utf-8").split("\n")
    if not any("skin.dodi" in l for l in lines):
        for i, l in enumerate(lines):
            if l.startswith("list(APPEND SKINS") and "skin.estuary" in l:
                lines.insert(i + 1, l.replace("skin.estuary", "skin.dodi"))
                break
        else:
            print("[DMC]   ATTENZIONE: riga SKINS di skin.estuary non trovata in CMakeLists.txt")
    cm.write_text("\n".join(lines), encoding="utf-8")

    nsi = src / "project/Win32BuildSetup/genNsisInstaller.nsi"
    if nsi.exists():
        t = nsi.read_text(encoding="utf-8", errors="replace")
        t = t.replace("moved to the Kodi repository", "moved to the add-on repository")
        nsi.write_text(t, encoding="utf-8")
    print("[DMC] 3/6 Nome dispositivo, skin predefinita, registrazione skin nel build, installer")


def slim_flags():
    """Legge le opzioni CMake dal file build/slim.env."""
    f = ROOT / "build" / "slim.env"
    if not f.exists():
        return []
    m = re.search(r'SLIM_CMAKE_FLAGS="([^"]*)"', f.read_text(encoding="utf-8"))
    return [x for x in (m.group(1).split() if m else []) if not x.startswith("-DCMAKE_BUILD_TYPE")]


def step_slim(src: Path):
    """Versione leggera: opzioni di build ridotte, niente controllo versione di Kodi, servizi di rete spenti."""
    # 1) Opzioni CMake del build Windows (BuildSetup.bat le passa a cmake tramite %cmakeProps%)
    flags = " ".join(slim_flags())
    # Windows: le opzioni di build ridotte NON sono ancora provate su Windows (hanno rotto la compilazione):
    # restano disattivate. Si attivano solo con la variabile DMC_SLIM_WINDOWS=1.
    import os
    bs = src / "tools/buildsteps/windows/BuildSetup.bat"
    if bs.exists() and flags and os.environ.get("DMC_SLIM_WINDOWS") == "1":
        t = bs.read_text(encoding="utf-8")
        old = "%cmakeProps% %base_dir%"
        if old in t and "DMC-SLIM" not in t:
            t = t.replace(old, f"%cmakeProps% {flags} %base_dir%", 1)
            t = t.replace("  cmake.exe -G", "  rem DMC-SLIM\n  cmake.exe -G", 1)
            bs.write_text(t, encoding="utf-8")
        elif "DMC-SLIM" not in t:
            print("[DMC]   ATTENZIONE: riga cmake di BuildSetup.bat non trovata, opzioni slim non applicate")

    # 2) Rimuove il controllo versione (avviserebbe di nuove versioni di Kodi, non di DMC)
    vc = src / "addons/service.xbmc.versioncheck"
    if vc.exists():
        shutil.rmtree(vc)
    mf = src / "system/addon-manifest.xml"
    mt = mf.read_text(encoding="utf-8")
    mt2 = re.sub(r"[ \t]*<addon[^>]*>service\.xbmc\.versioncheck</addon>\r?\n?", "", mt)
    if mt2 != mt:
        mf.write_text(mt2, encoding="utf-8")

    # 3) Impostazioni predefinite piu' leggere
    st = src / "system/settings/settings.xml"
    t = st.read_text(encoding="utf-8")
    t = re.sub(r'(id="services\.zeroconf"[^>]*>\s*<level>\d+</level>\s*<default>)true(</default>)',
               lambda m: m.group(1) + "false" + m.group(2), t)
    st.write_text(t, encoding="utf-8")
    print("[DMC] SLIM: versioncheck rimosso, annuncio servizi di rete spento (opzioni di build ridotte: solo Android)")


def step_italian(src: Path, env):
    """Include l'italiano e lo imposta come lingua predefinita. Se il download fallisce resta l'inglese (nessun danno)."""
    import gzip
    import io
    import urllib.request
    import xml.etree.ElementTree as ET
    import zipfile

    lang_id = "resource.language.it_it"
    bases = ["https://mirrors.kodi.tv/addons/omega", "http://mirrors.kodi.tv/addons/omega",
             "https://kodi.mirror.garr.it/addons/omega"]
    dest = src / "addons" / lang_id
    ok = dest.exists()
    if not ok:
        for base in bases:
            try:
                raw = urllib.request.urlopen(base + "/addons.xml.gz", timeout=60).read()
                root = ET.fromstring(gzip.decompress(raw))
                ver = next((a.get("version") for a in root.iter("addon") if a.get("id") == lang_id), None)
                if not ver:
                    continue
                data = urllib.request.urlopen(f"{base}/{lang_id}/{lang_id}-{ver}.zip", timeout=120).read()
                with zipfile.ZipFile(io.BytesIO(data)) as z:
                    z.extractall(src / "addons")
                ok = (dest / "addon.xml").exists()
                if ok:
                    print(f"[DMC] Italiano scaricato: {lang_id} {ver}")
                    break
            except Exception as e:  # rete, formato, ecc.
                print(f"[DMC]   download italiano da {base} non riuscito: {e}")
    if not ok:
        print("[DMC]   ATTENZIONE: italiano NON incluso, DMC restera' in inglese")
        return False

    # manifest: add-on di sistema abilitata
    mf = src / "system/addon-manifest.xml"
    mt = mf.read_text(encoding="utf-8")
    if lang_id not in mt:
        new = re.sub(r"([ \t]*)<addon>resource\.language\.en_gb</addon>",
                     lambda m: m.group(0) + "\n" + m.group(1) + f"<addon>{lang_id}</addon>", mt, count=1)
        if new == mt:
            print("[DMC]   ATTENZIONE: en_gb non trovata nel manifest, italiano non attivato")
            shutil.rmtree(dest, ignore_errors=True)
            return False
        mf.write_text(new, encoding="utf-8")

    # Android/Linux: il pacchetto contiene SOLO le add-on elencate in cmake/installdata/common/addons.txt.
    # Senza questa riga l'italiano e' nel manifest ma non nell'APK -> arresto all'avvio (SIGSEGV).
    at = src / "cmake/installdata/common/addons.txt"
    if at.exists():
        raw = at.read_bytes().decode("utf-8")
        nlx = "\r\n" if "\r\n" in raw else "\n"
        if lang_id not in raw:
            raw = raw.replace("addons/resource.language.en_gb/*", "addons/resource.language.en_gb/*" + nlx + f"addons/{lang_id}/*", 1)
            at.write_bytes(raw.encode("utf-8"))
            print("[DMC] ITALIANO: aggiunto a addons.txt (pacchetto Android)")
    # impostazioni predefinite: lingua e regione
    st = src / "system/settings/settings.xml"
    t = st.read_text(encoding="utf-8")
    t = re.sub(r'(id="locale\.language"[^>]*>\s*<level>\d+</level>\s*<default>)resource\.language\.en_gb(</default>)',
               lambda m: m.group(1) + lang_id + m.group(2), t)
    li = dest / "langinfo.xml"
    if li.exists():
        r = re.search(r'<region name="([^"]+)"', li.read_text(encoding="utf-8", errors="ignore"))
        if r:
            t = re.sub(r'(id="locale\.country"[^>]*>\s*<level>\d+</level>\s*<default>)[^<]*(</default>)',
                       lambda m: m.group(1) + r.group(1) + m.group(2), t, count=1)
    st.write_text(t, encoding="utf-8")
    print("[DMC] ITALIANO: incluso e impostato come lingua predefinita")
    return True


def step_skin(src: Path, strip_lang: bool):
    est, dst, overlay = src / "addons/skin.estuary", src / "addons/skin.dodi", ROOT / "skin/skin.dodi"
    if not est.exists():
        sys.exit("[DMC] skin.estuary non trovata nel sorgente")
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(est, dst)
    for shot in (dst / "resources").glob("screenshot-*.jpg"):
        shot.unlink()
    if strip_lang:
        for d in (dst / "language").glob("resource.language.*"):
            if d.name not in ("resource.language.en_gb", "resource.language.it_it"):
                shutil.rmtree(d)
    skip_dirs = {"language"}
    skip_files = {"xml/Font.xml", "xml/Includes.xml"}      # restano quelli di Estuary
    n = 0
    for f in sorted(overlay.rglob("*")):
        rel = f.relative_to(overlay).as_posix()
        if f.is_dir() or rel.split("/")[0] in skip_dirs or rel in skip_files:
            continue
        if rel.startswith("media/") and not f.name.startswith("dodi_"):
            continue            # le texture di Estuary non vanno mai sovrascritte
        (dst / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, dst / rel)
        n += 1
    inc = dst / "xml/Includes.xml"
    t = inc.read_text(encoding="utf-8")
    if "Includes_DoDi.xml" not in t:
        t = t.replace("<includes>", '<includes>\n\t<include file="Includes_DoDi.xml" />', 1)
        inc.write_text(t, encoding="utf-8")
    print(f"[DMC] 4/6 Skin DoDi = Estuary + {n} file DoDi sovrapposti")


def ensure_pillow():
    """Assicura che Pillow (libreria PIL per le immagini) sia disponibile, in tutti i modi possibili."""
    import importlib
    import site

    def ok():
        importlib.invalidate_caches()
        try:
            user_site = site.getusersitepackages()
            if user_site not in sys.path and Path(user_site).exists():
                site.addsitedir(user_site)  # la cartella utente puo' nascere dopo l'avvio di Python
            importlib.import_module("PIL")
            return True
        except ImportError:
            return False

    if ok():
        return
    print("[DMC]   installo Pillow...")
    for extra in ([], ["--break-system-packages"], ["--user"]):
        r = subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "pillow"] + extra)
        if r.returncode == 0 and ok():
            return
    if sys.platform.startswith("linux"):
        subprocess.run(["sudo", "-n", "apt-get", "install", "-y", "--no-install-recommends", "python3-pil"])
        if ok():
            return
    sys.exit("[DMC] ERRORE: impossibile installare Pillow (libreria PIL)")


def step_graphics(src: Path):
    ensure_pillow()
    import apply_branding
    apply_branding.apply(src)
    print("[DMC] 5/6 Loghi, splash, icone e immagini dell'installer DMC")


def step_report(src: Path):
    print("[DMC] 6/6 Controllo finale")
    hits = []
    for rel in ("version.txt", "system/settings/settings.xml", "CMakeLists.txt"):
        p = src / rel
        if p.exists() and re.search(r"Kodi|kodi\.tv", p.read_text(encoding="utf-8", errors="ignore")):
            hits.append(rel)
    print("  Kodi ancora presente (atteso per crediti/licenza o nomi interni) in:", ", ".join(hits) or "nessun file controllato")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kodi_dir")
    ap.add_argument("--keep-estuary", action="store_true", help="non impostare DoDi come skin predefinita")
    ap.add_argument("--strip-languages", action="store_true", help="tieni solo en_gb e it_it")
    a = ap.parse_args()
    src = Path(a.kodi_dir).resolve()
    if not (src / "version.txt").exists():
        sys.exit(f"[DMC] version.txt non trovato in {src}")
    env = load_env()
    step_identity(src, env)
    step_italian(src, env)
    step_strings(src, env)
    step_core_files(src, env, make_default=not a.keep_estuary)
    step_skin(src, a.strip_languages)
    step_slim(src)
    if a.strip_languages:
        for d in (src / "addons").glob("resource.language.*"):
            if d.name not in ("resource.language.en_gb", "resource.language.it_it"):
                shutil.rmtree(d)
    step_graphics(src)
    step_report(src)
    print("[DMC] Rebranding completato.")


if __name__ == "__main__":
    main()
