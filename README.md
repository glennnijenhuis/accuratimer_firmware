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
