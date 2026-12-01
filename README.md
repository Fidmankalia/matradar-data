# Matradar data

Every week this repository's GitHub Action streams the OpenStreetMap planet file from
[planet.openstreetmap.org](https://planet.openstreetmap.org/), keeps only food places (restaurants, cafés,
fast food, bars, pubs, bakeries and food shops) and cuts them into 0.25° tiles that the
[Matradar](https://github.com/Fidmankalia) app downloads around the user. No server
computes anything – the app just fetches a few small files.

## Data licence

Data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available
under the [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The published tiles are a derived database under the same licence.

## Tile format

`t/<ty>/<tx>.json`, gzip-compressed (served with `Content-Encoding: gzip`), where
`ty = floor((lat + 90) / 0.25)` and `tx = floor((lon + 180) / 0.25)`.

```json
{"v": 1, "p": [["n123", "Café Kanel", 59.33012, 18.06873, 2, "Mo-Fr 08:00-18:00", "y--n"], ...]}
```

Each row is `[id, name, lat, lon, kinds, hours?, diet?]`:

- `id` – `n`/`w`/`r` + OSM node/way/relation id
- `kinds` – bit mask over `restaurant, cafe, fast_food, bar, pub, bakery, supermarket,
  convenience, grocery, greengrocer, butcher, seafood, deli, health_food` (bit 0 first)
- `hours` – OSM `opening_hours` (`""` if missing)
- `diet` – vegetarian, vegan, gluten-free, halal: `y` yes/only, `n` no, `-` not tagged

A missing tile means no food places there. `manifest.json` holds the build date.

## Running it

Actions → **Build tiles** → *Run workflow*. Leave *source* empty for the whole planet, or
try one extract such as `https://download.openstreetmap.fr/extracts/europe/sweden-latest.osm.pbf` with *upload* off – the tiles are then
kept as a downloadable artifact instead.

Secrets: `R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY` (Cloudflare R2,
bucket `matradar-tiles`). Without them the build runs but nothing is uploaded.

## Code licence

Scripts: MIT, © 2026 GameReady.
