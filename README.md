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

Font: Inter, licenza in `comune/font/`.
