# Roadmap

## Fase 0 - Fondamenta (questo scaffolding)
- [x] Struttura repository overlay, licenza, crediti
- [x] Script fetch upstream e rebranding
- [x] Scheletri workflow Linux / Windows / Android
- [x] Skin DoDi: Home + componenti base
- [x] Generatore repository addon

## Fase 1 - Primo build funzionante
- [ ] Scegliere l'ultima versione stabile di Kodi e aggiornare `KODI_REF` in `upstream.env`
- [ ] Far passare il build Linux in CI
- [x] Rebranding completo (nome, loghi, splash, icone, installer, stringhe, package Android `it.doditech.dmc`)
- [ ] Build Android arm64 + armv7 (Fire TV Stick di vecchia generazione è a 32 bit)
- [ ] Banner Android TV 320x180 e icona launcher

## Fase 2 - Skin DoDi completa
Finestre da realizzare (ID Kodi):
- [ ] Libreria video (`MyVideoNav`), dettagli (`DialogVideoInfo`)
- [ ] Libreria musica (`MyMusicNav`), schermata riproduzione musica
- [ ] Riproduzione a schermo intero (`VideoFullScreen`) e OSD (`VideoOSD`)
- [ ] TV live / PVR
- [ ] Browser addon e impostazioni (`AddonBrowser`, `Settings`, `SettingsCategory`)
- [ ] Dialoghi (`DialogSelect`, `DialogYesNo`, `DialogNotification`, tastiera...)
- [x] DoDi è già la skin predefinita (base Estuary + Home DoDi); le finestre sopra vanno riscritte una alla volta

## Fase 3 - Leggerezza
- [ ] Misurare dimensione APK, RAM all'avvio e tempo di avvio rispetto a Kodi
- [ ] Disattivare servizi non necessari, bundle solo lingue it/en
- [ ] Cache immagini ridotta e miniature a risoluzione contenuta
- [ ] Profili "slim" e "completo"

## Fase 4 - Ecosistema
- [ ] Repository addon DMC pubblico su GitHub Pages
- [ ] Sito del progetto e documentazione
- [ ] Release automatiche con installer Windows e APK firmato
