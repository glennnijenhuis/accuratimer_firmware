# AccuraTimer firmware (OTA-kanaal)

De AccuraTimer-app leest `version.json` van `main` en downloadt
`https://raw.githubusercontent.com/glennnijenhuis/accuratimer_firmware/<software>/<hardware>.bin`.
De **tag** met de softwareversie bepaalt dus welk bestand een apparaat krijgt, niet `main`.

Regels:

- Overschrijf nooit een bin onder een versie die al getagd is. Verhoog de versie in de firmware en publiceer opnieuw.
- In `version.json` staat per hardware de nieuwste versie bovenaan; de app neemt de eerste regel die past.
- Elke versie in `version.json` heeft een tag waarop `<hardware>.bin` staat.

De workflow `Validate catalog` controleert dit bij elke push en PR (`python3 scripts/validate_catalog.py`).
