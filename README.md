# Video 3D

Raccolta di video realizzati con Blender (Cycles) e GitHub Actions. Formato 9:16, 1080x1920, 24 fps.

| Cartella | Contenuto |
|---|---|
| `comune/` | geometria (bulloni, ingranaggi, tubi, molle), materiali, animazione, font |
| `video/<nome>/` | un video: `scena.py`, `montaggio.py`, `musica.py`, `controllo.py`, `modello/` |

**Render:** scrivere in `RENDER.txt` `cartella blocchi nota` (60 fotogrammi per blocco) e fare push. Il video finito è negli Artifacts dell'esecuzione.

**Nuovo video:** creare `video/<nome>/` con gli stessi script e riusare `comune/`.

## Video
### jesko-attack
Com'è fatta la Koenigsegg Jesko Attack, 45 secondi, in italiano e inglese. Le parti meccaniche sono ricostruzioni, non CAD originali:

- **Cambio:** denti, ordine degli ingranaggi, posizione delle frizioni e combinazioni delle marce dal brevetto [US 2022/0128127 A1](https://patents.google.com/patent/US20220128127A1/en) di Koenigsegg (FIG. 1-8). I rapporti coincidono con la targhetta di un cambio di serie. La disposizione degli alberi nello spazio segue lo schema del brevetto, non la scatola reale; il rapporto della retromarcia è quello del brevetto, diverso dalla targhetta.
- **Motore:** alesaggio 92 mm, corsa 95,25 mm, V di 90°, albero piatto a 180° e accessori disposti come nella foto ufficiale. Interni stimati.
- **Sospensioni:** Triplex, ammortizzatori, traversa a X e barra a Z come nelle foto ufficiali. Misure stimate.
- **Telaio e flussi d'aria:** indicativi.

Modello auto: This work is based on ["2020 Konigsegg Jesko"](https://sketchfab.com/3d-models/2020-konigsegg-jesko-646cd7fc40244e9ba9a62823556a4ad5) by [SRT Performance](https://sketchfab.com/TheRealSRT) licensed under [CC-BY-4.0](http://creativecommons.org/licenses/by/4.0/). Modifiche: divisione in pannelli, materiali, animazione.

Progetto indipendente, non affiliato a Koenigsegg Automotive AB. Dati: koenigsegg.com, autozine.org, gardnerweb.com.

### chiron-pur-sport
Com'è fatta la Bugatti Chiron Pur Sport, 45 secondi. Le parti meccaniche sono ricostruzioni, non CAD originali:

- **Motore W16:** alesaggio e corsa 86 mm, interasse 73 mm, due bancate VR8 a 90° con 15° tra le file, ordine di accensione 1-14-9-4-7-12-15-6-13-8-3-16-11-2-5-10, da cui derivano gli otto perni a 45°. Turbo, scarichi, tubi e collettori disposti come nelle [foto Bugatti](https://newsroom.bugatti.com/press-releases/bugatti-w16-engine-the-last-of-its-kind). Interni e misure restanti stimati.
- **Cambio:** disposizione dal [disegno Bugatti del 2004](https://newsroom.bugatti.com/press-releases/the-world-s-first-twin-clutch-gearbox-with-seven-speeds), che mostra il cambio della Veyron. I denti sono calcolati dalle velocità per marcia della [scheda tecnica Pur Sport](https://bugatti-newsroom.imgix.net/6673ed80bde16a1e5495301d/211122_BU_Chiron%20Pur%20Sport_ENG-1.pdf); i rapporti reali non sono pubblicati. Settima e retromarcia stimate.
- **Sospensioni, trazione, telaio, flussi d'aria:** forme indicative; dischi e numero di pistoncini dai dati Bugatti.

Modello auto: ["2021 Bugatti Chiron Pur Sport"](https://sketchfab.com/3d-models/2021-bugatti-chiron-pur-sport-f791c209b88249e9856a552672b64fea) di [Ddiaz Design](https://sketchfab.com/ddiaz-design), [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), modificato. **Il video che ne deriva ha la stessa licenza: niente uso commerciale.**

Progetto indipendente, non affiliato a Bugatti.

### door-lock (xrayanything, pilota)
Come funziona una serratura a perni, 34 secondi, in inglese. Modello originale, costruito da zero con misure reali: spina 12,98 mm, passo perni 3,96 mm, scatto di profondità 0,381 mm (0,015 pollici, sistema Schlage: [scheda LSA Michigan](https://lsamichigan.org/Tech/KeyBittingSpecifications-TylerJThomas.pdf)). Lo schema con i fori disallineati è volutamente esagerato. Voce sintetica [Kokoro-82M](https://github.com/thewh1teagle/kokoro-onnx) (Apache 2.0); effetti e musica generati da `musica.py`.

Font: Inter, licenza in `comune/font/`.

## elevator
Cosa succede se si spezzano i cavi di un ascensore (inglese, 36 s, 1080x1920). Modello interamente originale.
- Fonti: How Stuff Works (limitatore, masse centrifughe, corona fissa), MSHA e Firgelli (cunei tirati dalla fune ferma), Science ABC (coefficiente di sicurezza delle funi 11-12, ASME A17.1), ASME, Otis e American Heritage (dimostrazione del 1854, balestra e denti nelle guide).
- Semplificato o esagerato: la caduta iniziale dura piu del reale (il limitatore scatta poco sopra la velocita nominale), gioco e angolo dei cunei esagerati, disposizione delle parti indicativa, piattaforma di Otis ricostruita da descrizioni.
- Voce: Kokoro-82M `af_bella` (Apache 2.0), un'unica ripresa; tempi delle parole misurati con Whisper. Prove in `consegna:voci/`.
- Musica: scritta per il video, strumenti FluidR3 (MIT). Contatore: velocita della caduta della scena (caduta libera 1,15 s, poi frenata).
- Parti comuni ai nuovi video: `comune/scena_base.py`, `monta.py`, `audio.py`, `voce_ai.py`, `accelera.py`, `controlla.py`. Voci: scrivere `VOCE.txt`.

## seat-belt
Come funziona la cintura di sicurezza (inglese, 40 s, 1080x1920). Modello originale, proporzioni indicative.
- Fonti: brevetti USA 6834822 (sensore a sfera, barra di torsione), 5622327 (massa oscillante sullo srotolamento rapido), 5529258 (pretensionatore pirotecnico), 9079565 (limitatore di carico).
- Semplificato: sfera e leva in scala maggiore, pretensionatore a cremagliera (ne esistono altri tipi), fasi separate che in un urto quasi si sovrappongono, non tutte le auto hanno tutti i dispositivi.
- Voce Kokoro `af_bella`, musica con strumenti FluidR3. `comune/stringi.py` accorcia le pause senza cambiare velocita.

## click-pen
Come funziona la penna a scatto (inglese, 38 s, 1080x1920). Modello originale, proporzioni indicative.
`clic.py` simula il meccanismo (pulsante, rotella, nervature) ed e' usato da scena, montaggio e musica.
Fonti: descrizione del meccanismo Parker Jotter (noahodyssey.commons.gc.cuny.edu, makezine.com); rotazione del refill (fountainpennetwork.com, forum); usura piu' uniforme (brevetto US 3941490, meccanismo diverso).

## Qualita' alta (dal video della pistola della benzina in poi)
In `video/<nome>/parametri.sh`: `BLOCCO=30` (o 20 se i fotogrammi sono pesanti), `LARG=1080`, `CAMP=32`, `export ALTA=1`. In `RENDER.txt` il numero di blocchi raddoppia (38 s = 38 blocchi).
Render a 1080x1920 nativi invece di 720x1280 ingranditi, parti accese meno piatte, riduzione del rumore piu' precisa. Ogni fotogramma costa circa 2,3 volte tanto.
Senza questi parametri i video vecchi si rifanno come prima. Prove locali: `ALTA=1 python scena.py lista ...`.

## gas-pump
Come fa la pistola della benzina a fermarsi da sola, e perche' il beccuccio diesel e' piu' largo (inglese, 46 s, 1080x1920, qualita' alta). Modello originale, parti ingrandite.
`pistola.py` calcola la catena membrana, perno, sfere, stantuffo, leva, valvola ed e' usato da scena, montaggio e musica.
Fonti: brevetti US 3085600, US 3946773, US 3996977, US 4276916 (meccanismo); US 10081241 e SAE J285 (beccucci da 13/16 e 15/16 di pollice).
