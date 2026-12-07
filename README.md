# Algendetector
Deze code is geschreven als onderdeel van een AI-cursus, gegeven door het [Fonds Bijzondere Journalistieke projecten](https://fondsbjp.nl/).

Met de code in deze repo kun je satellietbeelden binnenhalen via Sentinel. Deze beelden kun je vervolgens opknippen om er een model mee te trainen, bijvoorbeeld via [Teachable Machine](https://teachablemachine.withgoogle.com/train). Deze deelnemer wilde dit gebruiken om algenvorming te herkennen. 



## Installatie
Installeer de libraries uit `requirements.txt`, bij voorkeur in een _virtual environment_ (`pip install -r requirements.txt`).

Voor de beelden heb je een _OAuth client_ van Copernicus nodig ([zie hier](https://dataspace.copernicus.eu/analyse/apis/sentinel-hub)). Kopieer `.env.example` naar `.env` en vul je gegevens in. Commit `.env` nooit.

## Gebruik
Zet `algae_list.xlsx` in `data/` en draai `python fetch_algae_tiles.py`.

Voor elke periode in de tabbladen "Bloei" en "Geen bloei" zoekt het script de onbewolkte opname die het dichtst bij de voorgestelde beelddatum ligt. De bewolking wordt gemeten binnen de uitsnede zelf, niet over de hele satellietscène.

De resultaten staan in `data/tiles/`:
- `jpgs/bloom` en `jpgs/no_bloom`: de afbeeldingen, per klasse, klaar om te uploaden
- `geotiffs/`: dezelfde beelden als TIFF
- `manifest.csv`: per periode de gebruikte datum en het aandeel bewolking (kolom `status`: `ok`, `no clear image` of `failed`)

Let op: "geen maatregel" is geen bewijs dat er geen bloei was. Controleer de beelden zelf voordat je ze gebruikt.

### Instellingen
In `variables/settings.py`:
- `tile_size_in_meters`: breedte en hoogte van de uitsnede
- `max_cloud_fraction`: maximaal aandeel bewolking (0.02 = 2%)
- `image_size_in_pixels`: formaat van de afbeelding. Sentinel-2 heeft pixels van 10 meter, een groter formaat voegt dus geen detail toe

Bestaande afbeeldingen worden niet opnieuw opgehaald. Mislukte of vastgelopen downloads (time-out na 60 seconden) worden overgeslagen; draai het script opnieuw om ze alsnog op te halen. Verwijder `data/tiles/` nadat je de uitsnede hebt aangepast.

## Land maskeren
Draai `python mask_water.py` nadat de download klaar is. In `data/tiles/jpgs_masked/` komt van elke afbeelding een versie waarin het land zwart is. De originelen blijven staan, zodat je beide varianten kunt vergelijken.

De waterkaart komt uit [TOP10NL](https://api.pdok.nl/brt/top10nl/ogc/v1/collections/waterdeel_vlak) van het Kadaster. Elke locatie krijgt voor alle datums hetzelfde masker. Met `shore_margin_in_meters` valt ook een strook langs de oever weg, waar pixels water en land mengen.

Gebruik je een model dat op gemaskeerde beelden is getraind, maskeer dan ook de beelden die je wilt laten beoordelen.

## Locaties
De coördinaten in `variables/locations.json` komen uit de laag "Zwemwater" van het [geoportaal van de provincie Fryslân](https://geoportaal.fryslan.nl/arcgis/rest/services/ProvinciaalGeoRegister/PGR2/MapServer/57). Ze liggen op het zwemstrand. Met `offset_east_in_meters` en `offset_north_in_meters` is het midden van de uitsnede richting open water geschoven.
