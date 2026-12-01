#!/usr/bin/env python3
"""Merge the per-region tile lines into one gzip file per tile.

usage: merge.py <parts dir with *.tsv.gz> <out dir> <regions...>

Writes <out>/t/<ty>/<tx>.json (gzip bytes, served with Content-Encoding: gzip),
<out>/manifest.json and <out>/LICENSE.txt. Neighbouring Geofabrik regions overlap a little
at the borders, so rows are de-duplicated by OSM id. Output is deterministic (sorted rows,
gzip mtime 0), so unchanged tiles keep the same checksum and are not uploaded again.
"""
import datetime
import glob
import gzip
import json
import os
import sys

DEG = 0.25

LICENSE = """Matradar tiles - food places from OpenStreetMap

Data (c) OpenStreetMap contributors, available under the Open Database License (ODbL) 1.0.
https://www.openstreetmap.org/copyright

This is a derived database: every named restaurant, cafe, fast food place, bar, pub,
bakery and food shop in OpenStreetMap, cut into 0.25 degree tiles. Built weekly by
https://github.com/Fidmankalia/matradar-data
"""


def main():
    parts, out, regions = sys.argv[1], sys.argv[2], sys.argv[3:]
    tiles = {}
    for path in sorted(glob.glob(os.path.join(parts, '*.tsv.gz'))):
        with gzip.open(path, 'rt', encoding='utf-8') as fh:
            for line in fh:
                key, row = line.rstrip('\n').split('\t', 1)
                osm_id = row[2:row.index('"', 2)]
                tiles.setdefault(key, {})[osm_id] = row

    places = 0
    for key, rows in tiles.items():
        ty, tx = key.split('/')
        folder = os.path.join(out, 't', ty)
        os.makedirs(folder, exist_ok=True)
        body = '{"v":1,"p":[' + ','.join(rows[k] for k in sorted(rows)) + ']}'
        with open(os.path.join(folder, f'{tx}.json'), 'wb') as fh:
            with gzip.GzipFile(filename='', mode='wb', fileobj=fh, compresslevel=9, mtime=0) as gz:
                gz.write(body.encode('utf-8'))
        places += len(rows)

    manifest = {
        'v': 1,
        'deg': DEG,
        'built': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'tiles': len(tiles),
        'places': places,
        'regions': regions,
    }
    with open(os.path.join(out, 'manifest.json'), 'w', encoding='utf-8') as fh:
        json.dump(manifest, fh)
    with open(os.path.join(out, 'LICENSE.txt'), 'w', encoding='utf-8') as fh:
        fh.write(LICENSE)
    print(json.dumps(manifest))


if __name__ == '__main__':
    main()
