"""
filter_dataset.py -- cut a smaller file out of the big dataset.

All filters are optional and combine (AND). Writes a .geojson plus a .csv
beside it (the CSV holds every column except the full shape, which is cut off
after 60 characters -- handy for sorting/filtering in Excel).

  python filter_dataset.py --out roman.geojson --source-run "Roman Republic"
  python filter_dataset.py --out year235.geojson --from-year -235 --to-year -235 --type POLITY
  python filter_dataset.py --out italy.geojson --bbox 6 36 19 47 --from-year -300 --to-year -200
  python filter_dataset.py --out one.geojson --name "Lucanians"

  --name        exact Name of a row (repeatable)
  --type        POLITY | TRANSIENT | TRIBAL_AREA | CITY (repeatable)
  --source-run  top-level polity a row belongs to, including its nested parts (repeatable)
  --region      Region, e.g. Europe, "East Asia" (repeatable)
  --from-year / --to-year   keep rows whose date range overlaps this span (BCE negative)
  --bbox MINLON MINLAT MAXLON MAXLAT   keep rows whose shape touches this box
Needs:  pip install shapely   (only for --bbox and the CSV)
"""
import argparse
import csv
import json
import os

from shapely.geometry import shape

from geojson_io import iter_features, find_data

COLS = ['Index', 'Name', 'FromYear', 'ToYear', 'Area', 'Length', 'Type', 'References', 'MemberOf',
        'FullPath', 'Region', 'Subregion', 'ColorR', 'ColorG', 'ColorB', 'Generated',
        'SourceRun', 'OverlapNote']


def keep(ft, a):
    p = ft['properties']
    if a.name and p.get('Name') not in a.name: return False
    if a.type and p.get('Type') not in a.type: return False
    if a.source_run and p.get('SourceRun') not in a.source_run: return False
    if a.region and p.get('Region') not in a.region: return False
    if a.from_year is not None and p.get('ToYear', 1e9) < a.from_year: return False
    if a.to_year is not None and p.get('FromYear', -1e9) > a.to_year: return False
    if a.bbox:
        x0, y0, x1, y1 = shape(ft['geometry']).bounds
        if x1 < a.bbox[0] or x0 > a.bbox[2] or y1 < a.bbox[1] or y0 > a.bbox[3]: return False
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--file', help='data file (default: found automatically, see README)')
    ap.add_argument('--out', required=True)
    ap.add_argument('--name', action='append')
    ap.add_argument('--type', action='append')
    ap.add_argument('--source-run', action='append', dest='source_run')
    ap.add_argument('--region', action='append')
    ap.add_argument('--from-year', type=float, dest='from_year')
    ap.add_argument('--to-year', type=float, dest='to_year')
    ap.add_argument('--bbox', nargs=4, type=float, metavar=('MINLON', 'MINLAT', 'MAXLON', 'MAXLAT'))
    a = ap.parse_args()

    feats, seen = [], 0
    for ft in iter_features(find_data(a.file)):
        seen += 1
        if keep(ft, a):
            feats.append(ft)
    feats.sort(key=lambda f: f['properties']['FromYear'])
    for i, ft in enumerate(feats, 1):
        ft['properties']['Index'] = i      # renumbered 1..N within this subset
    print(f'Scanned {seen} rows, kept {len(feats)}.')

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, 'w', encoding='utf-8') as f:
        json.dump({'type': 'FeatureCollection', 'features': feats}, f, ensure_ascii=False)
    csv_path = os.path.splitext(a.out)[0] + '.csv'
    with open(csv_path, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(COLS + ['geometry'])
        for ft in feats:
            wkt = shape(ft['geometry']).wkt
            w.writerow([ft['properties'].get(c, '') for c in COLS] + [wkt[:60] + ('…' if len(wkt) > 60 else '')])
    print(f'Wrote {a.out} and {csv_path}')


if __name__ == '__main__':
    main()
