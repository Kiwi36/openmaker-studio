# Preparazione privata — KiwiLab.print / OpenMaker Studio

**Non premere Deploy finché non è stata approvata la pubblicazione.**
Una URL workers.dev può essere pubblica anche quando il repository GitHub
è privato. Questa preparazione non modifica il sito ChatGPT esistente.

## GitHub
1. Apri https://github.com/Kiwi36/openmaker-studio.
2. Verifica che il repository sia Private.
3. Nella scheda Code, seleziona Add file > Upload files.
4. Dalla cartella estratta openmaker-studio, carica **il suo contenuto**:
   file e cartelle allo stesso livello, non l'archivio ZIP e non la cartella
   contenitore. Trascina le cartelle mantenendo la struttura interna.
5. Commit changes, messaggio: Prepare OpenMaker Studio beta deployment.
6. Verifica che dist/index.html e wrangler.jsonc siano presenti nei percorsi
   corretti. Se il README iniziale crea un conflitto, aggiornalo con il
   README del pacchetto.

## Cloudflare
La GPL v3 è stata scelta. Solo dopo aver approvato il lancio beta:
- Repository: Kiwi36/openmaker-studio
- Project name: openmaker-studio
- Build command: vuoto (dist/ e' gia' compilata)
- Deploy command: npx wrangler deploy
- Preview command: lascia quello proposto da Cloudflare
- Root directory, se richiesta: root del repository
- Piano Free, nessun acquisto di dominio
- Deploy; attendi il risultato. Apri la URL workers.dev assegnata.
  L'integrazione Git puo' pubblicare automaticamente nuovi commit sul ramo
  configurato: verifica il flusso di aggiornamento prima di usarlo.

## Verifiche prima della pubblicazione
- Licenza GPL v3 scelta; verifica che LICENSE, NOTICE.md e i file vendor siano presenti.
- Ripeti la stampa fisica del Ribbon Cone rinforzato (entrambe le parti).
  Il test digitale non garantisce resistenza, scorrimento o tolleranze reali.
- Verifica anteprima 3D, colori, texture, animazione, salvataggi locali,
  esportazione STL e SCAD su URL reale.
- Verifica il piano Free e i limiti Cloudflare al momento del lancio.
- Prima della candidatura ufficiale Blender Extensions, prepara il manifest
  e la licenza conforme. L'addon qui e' ancora nel formato ZIP legacy.

I tre file separati in release-assets sono destinati a future release o test
privati (aggiorna le licenze negli archivi installabili prima di distribuirli); non occorre caricarli per il sito.
