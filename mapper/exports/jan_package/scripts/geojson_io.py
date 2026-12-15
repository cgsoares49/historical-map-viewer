"""
geojson_io.py -- shared helper used by the other scripts in this folder.

The dataset comes in two shapes, and every script here accepts either:

  * .geojson   a normal GeoJSON FeatureCollection (one big JSON object).
               Opens in QGIS, geojson.io, etc. Python must load it whole, so a
               very large file needs plenty of memory.
  * .geojsonl  "GeoJSON Lines": one complete Feature per line. Python can read
               it one row at a time, so it works on any laptop.
  Either can also be gzip-compressed (.gz); that is handled automatically.
"""
import glob
import gzip
import json
import os


def _open(path):
    if path.lower().endswith('.gz'):
        return gzip.open(path, 'rt', encoding='utf-8')
    return open(path, encoding='utf-8')


def iter_features(path):
    """Yield every Feature (a dict with 'properties' and 'geometry') in the file."""
    with _open(path) as f:
        head = f.read(200).lstrip()
    is_collection = head.startswith('{"type": "FeatureCollection"') or head.startswith('{"type":"FeatureCollection"')
    if is_collection:
        with _open(path) as f:
            for feat in json.load(f)['features']:
                yield feat
    else:
        with _open(path) as f:
            for line in f:
                line = line.strip()
                if line:
                    yield json.loads(line)


def active_in(props, year):
    """True if the row's date range [FromYear, ToYear] contains `year`."""
    return props.get('FromYear', float('inf')) <= year <= props.get('ToYear', float('-inf'))


def find_data(explicit=None):
    """Return the data file to use: the one given with --file, else the first one found
    in this package's data/ folder, else the small 235 BC sample."""
    if explicit:
        return explicit
    pkg = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for pattern in ('data/*.geojsonl.gz', 'data/*.geojsonl', 'data/*.geojson',
                    os.path.join('..', 'cliopatria_master.geojsonl'), 'samples/world_235BC.geojson'):
        hits = sorted(glob.glob(os.path.join(pkg, pattern)))
        if hits:
            print('Using data file:', os.path.normpath(hits[0]))
            return hits[0]
    raise SystemExit('No data file found. Put the big .geojsonl.gz in the data/ folder, or use --file PATH.')
