# DoDi Media Center (DMC)

Media center **gratuito e open source** per TV, box e PC, sviluppato da **Adry Doditech**.
Basato sul codice di Kodi (GPL-2.0-or-later), con skin originale in stile tvOS e un build "slim" pensato per dispositivi leggeri.

## Obiettivi

- **Gratuito per sempre**, tutto gestito su GitHub (codice, build, release, repository addon, sito).
- **Leggero**: build "slim" con i moduli non essenziali disattivati, lingue limitate, skin ottimizzata per TV.
- **Piattaforme**: Android TV / Google TV, Amazon Fire TV Stick, Windows, Linux.
- **Skin originale "DoDi"**: stile Apple TV (locandine grandi, sfondo fanart scurito con sfumatura, focus con zoom morbido).
- **Compatibilità** con gli addon Python di Kodi e con un repository addon dedicato (solo addon legali).

## Come funziona questo repository

Questo repository **non contiene il codice di Kodi**. Contiene solo il livello DMC:

| Cartella | Contenuto |
|---|---|
| `upstream.env` | Repository e versione di Kodi su cui si basa DMC (una riga da cambiare per aggiornare) |
| `scripts/` | Script che scaricano Kodi e applicano il rebranding (`dmc_rebrand.py`) |
| `build/` | Opzioni CMake del build slim |
| `branding/` | `apply_branding.py`: disegna logo, splash, icone e immagini dell'installer DMC al posto di quelli di Kodi |
| `skin/skin.dodi/` | Skin originale DoDi |
| `repo/` | Repository addon DMC (pubblicato su GitHub Pages) e strumenti di generazione |
| `.github/workflows/` | Build automatiche (Linux, Windows, Android/Fire TV) e pubblicazione repository addon |

Vantaggi: repository piccolo, patch ben visibili, aggiornare Kodi significa cambiare `KODI_REF` in `upstream.env`.

## Avvio rapido (locale)

```bash
./scripts/fetch_upstream.sh            # clona Kodi in work/kodi alla versione di upstream.env
./scripts/rebrand.sh work/kodi         # rebranding completo: nome, loghi, splash, icone, installer, skin DoDi predefinita
# poi compila seguendo il workflow della tua piattaforma in .github/workflows/
```

## Pubblicare su GitHub

```bash
cd dodi-media-center
git init -b main && git add . && git commit -m "Inizio DoDi Media Center"
gh repo create dodi-media-center --public --source=. --push
```

Poi in **Settings > Pages** imposta la sorgente su **GitHub Actions** per pubblicare il repository addon.

## Stato del progetto (pre-alpha)

| Componente | Stato |
|---|---|
| Struttura repo, licenza, crediti | Pronto |
| Script fetch + rebranding | Prima versione, da provare e rifinire sulla versione scelta di Kodi |
| Workflow Linux / Windows / Android | Scheletri da calibrare (le build di Kodi vanno messe a punto con qualche tentativo) |
| Skin DoDi | Costruita sopra la struttura di Estuary (tutte le finestre funzionano) con colori DoDi e Home in stile Apple TV; le altre finestre vanno riscritte una a una (vedi `ROADMAP.md`) |
| Repository addon | Generatore pronto, nessun addon ancora |

> DoDi è la skin predefinita. Per tornare a Estuary usa `scripts/rebrand.sh --keep-estuary`.

## Licenza e marchi

- Codice sotto **GPL-2.0-or-later**, come Kodi. Il testo è in `LICENSE`.
- "Kodi" è un marchio della XBMC Foundation: DMC non ne usa nome e logo. Prima di pubblicare verifica la policy sul marchio della fondazione.
- Crediti completi in [CREDITS.md](CREDITS.md).
- DMC non include né promuove addon che danno accesso a contenuti pirata.
