# Addon del repository DMC

Ogni addon vive in una sottocartella di `repo/src/` con il proprio `addon.xml`:

```
repo/src/
  plugin.video.esempio/
    addon.xml
    default.py
    resources/icon.png
```

Il workflow **Pubblica repository addon** li comprime e li pubblica su GitHub Pages a ogni push su `main`.
Per rilasciare un aggiornamento basta aumentare `version` nell'`addon.xml`.

## Regole di accettazione
- Solo addon con licenza compatibile e che accedono a **contenuti legali** (servizi con licenza, contenuti propri, pubblico dominio, fonti ufficiali).
- Nessun addon che aggira protezioni, paywall o DRM.
- Il codice deve essere leggibile (niente offuscamento) e dichiarare le dipendenze in `<requires>`.
