#!/usr/bin/env python3
"""Turn `osmium export -f geojsonseq -a type,id` output (stdin) into tile lines (stdout).

Each output line is "<ty>/<tx>\t<row>", where <row> is a compact JSON array:

    [id, name, lat, lon, kinds, hours?, diet?]

- id     "n123" / "w123" / "r123" (OSM node / way / relation)
- kinds  bit mask over KINDS below (a café that is also a bakery has two bits)
- hours  OSM opening_hours, "" if missing (only present when hours or diet is)
- diet   four characters for vegetarian, vegan, gluten_free, halal:
         "y" = yes/only, "n" = no, "-" = not tagged (left out when all four are "-")

Ways and relations become the centre of their bounding box, like Overpass `out center`.
Keep KINDS in sync with src/categories.ts and src/tiles.ts in the app.
"""
import json
import math
import sys

DEG = 0.25
AMENITY = ['restaurant', 'cafe', 'fast_food', 'bar', 'pub']
SHOP = ['bakery', 'supermarket', 'convenience', 'grocery', 'greengrocer', 'butcher',
        'seafood', 'deli', 'health_food']
KINDS = AMENITY + SHOP
BIT = {k: 1 << i for i, k in enumerate(KINDS)}
DIETS = ['diet:vegetarian', 'diet:vegan', 'diet:gluten_free', 'diet:halal']
TYPES = {'node': 'n', 'way': 'w', 'relation': 'r'}
COLUMNS = round(360 / DEG)


def flag(value):
    if value in ('yes', 'only'):
        return 'y'
    if value == 'no':
        return 'n'
    return '-'


def points(geom):
    kind, c = geom['type'], geom['coordinates']
    if kind == 'Point':
        yield c
    elif kind in ('LineString', 'MultiPoint'):
        yield from c
    elif kind in ('Polygon', 'MultiLineString'):
        for ring in c:
            yield from ring
    elif kind == 'MultiPolygon':
        for poly in c:
            for ring in poly:
                yield from ring


def main():
    seen = set()
    out = sys.stdout
    kept = 0
    for line in sys.stdin:
        line = line.strip().lstrip('\x1e')
        if not line:
            continue
        feature = json.loads(line)
        props = feature.get('properties') or {}
        name = (props.get('name') or '').strip()
        if not name:
            continue
        mask = 0
        if props.get('amenity') in AMENITY:
            mask |= BIT[props['amenity']]
        if props.get('shop') in SHOP:
            mask |= BIT[props['shop']]
        if not mask:
            continue
        osm_id = TYPES.get(props.get('@type'), '?') + str(props.get('@id'))
        # A closed way can come out both as a line and as an area - keep one.
        if osm_id in seen:
            continue
        seen.add(osm_id)
        geom = feature.get('geometry')
        if not geom:
            continue
        pts = list(points(geom))
        if not pts:
            continue
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        lon = (min(xs) + max(xs)) / 2
        lat = (min(ys) + max(ys)) / 2
        row = [osm_id, name, round(lat, 5), round(lon, 5), mask]
        hours = (props.get('opening_hours') or '').strip()
        diet = ''.join(flag(props.get(k)) for k in DIETS)
        if diet == '----':
            diet = ''
        if hours or diet:
            row.append(hours)
        if diet:
            row.append(diet)
        ty = math.floor((lat + 90) / DEG)
        tx = math.floor((lon + 180) / DEG) % COLUMNS
        out.write(f'{ty}/{tx}\t{json.dumps(row, ensure_ascii=False, separators=(",", ":"))}\n')
        kept += 1
    print(f'kept {kept} places', file=sys.stderr)


if __name__ == '__main__':
    main()
