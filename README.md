# AccuraTimer firmware (OTA-kanaal)

De AccuraTimer-app leest `version.json` van `main` en downloadt
`https://raw.githubusercontent.com/glennnijenhuis/accuratimer_firmware/<software>/<hardware>.bin`.
De **tag** met de softwareversie bepaalt dus welk bestand een apparaat krijgt, niet `main`.

Regels:

- Overschrijf nooit een bin onder een versie die al getagd is. Verhoog de versie in de firmware en publiceer opnieuw.
- In `version.json` staat per hardware de nieuwste versie bovenaan; de app neemt de eerste regel die past.
- Elke versie in `version.json` heeft een tag waarop `<hardware>.bin` staat.

De workflow `Validate catalog` controleert dit bij elke push en PR (`python3 scripts/validate_catalog.py`).

## Bètakanaal

Naast `firmware` kan `version.json` een lijst `beta` hebben, met dezelfde opbouw.

- Alleen apps waarin **Instellingen → Bèta-firmware** aan staat kijken naar `beta`. Zij krijgen de hoogste versie uit `firmware` en `beta` samen. Oudere apps lezen `beta` niet en blijven op stabiel.
- Een bèta publiceer je met Actions → Release in `accuratimer-ir`, kanaal `beta`.
- Werkt hij goed, dan zet **Actions → Promote beta** (in deze repo) dezelfde versie bovenaan `firmware`. Er wordt niets opnieuw gebouwd: iedereen krijgt dezelfde getagde bin als de testers.

## BLE-contract

`contract/ble_contract.txt` is wat de timer naar de app stuurt, per racescenario. Het komt uit `accuratimer-ir` (`test_ble_contract`) en de Release-workflow zet het hier bij elke release neer. De app-CI faalt zolang de kopie in de app hiervan afwijkt.

## Protocol

`protocol/protocol.toml` is de gedeelde lijst met BLE-UUID's, foutcodes, capabilities en afstandcodes. Hij komt uit `accuratimer-ir` en de Release-workflow zet hem hier bij elke release neer. De CI van de app en de website faalt zolang hun gegenereerde bestand uit een andere versie komt.

## Release notes ("Wat is nieuw")

`release-notes.json` bevat per firmwareversie een korte lijst wat er nieuw is, in het Nederlands (`nl`) en Engels (`en`), optioneel Spaans (`es`). Nieuwste versie bovenaan:

```json
{ "version": "v3.2.0", "date": "2027-01-10",
  "nl": ["Eerste punt.", "Tweede punt."],
  "en": ["First point.", "Second point."] }
```

- De app laat de tekst zien bij "Update beschikbaar", de website op accuratimer.com/updates. Beide lezen dit bestand van `main`, dus een tikfout verbeteren kan hier direct, zonder nieuwe app- of website-release.
- Zet de tekst hier **vóór** je Actions → Release draait. De Release-workflow stopt als de versie nog geen notes heeft, en zet ze in de GitHub Release.
- Schrijf voor skaters en trainers, niet voor ontwikkelaars: wat merk je op de baan.
- `python3 scripts/release_notes.py` controleert het bestand (ook in CI). Elke versie vanaf 3.1.0 in `version.json` moet notes hebben.
