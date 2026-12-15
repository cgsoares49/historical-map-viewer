"""
summary.py -- a quick look at what is in the dataset.

  python summary.py 
  python summary.py --year -235     # who exists in 235 BC?
  python summary.py --year -235 --region Europe
"""
import argparse
import collections

from geojson_io import iter_features, find_data, active_in


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--file', help='data file (default: found automatically, see README)')
    ap.add_argument('--year', type=float, default=None, help='List the top-level polities active in this year (negative = BCE)')
    ap.add_argument('--region', default=None, help='With --year: only this Region (e.g. Europe)')
    args = ap.parse_args()

    types, regions, geoms = collections.Counter(), collections.Counter(), collections.Counter()
    lo, hi, n, listing = 1e9, -1e9, 0, []
    for ft in iter_features(find_data(args.file)):
        p = ft['properties']
        n += 1
        types[p.get('Type')] += 1
        regions[p.get('Region')] += 1
        geoms[ft['geometry']['type']] += 1
        if isinstance(p.get('FromYear'), (int, float)) and p['FromYear'] > -9000:
            lo = min(lo, p['FromYear'])
        if isinstance(p.get('ToYear'), (int, float)) and p['ToYear'] < 9000:
            hi = max(hi, p['ToYear'])
        if args.year is not None and p.get('Type') in ('POLITY', 'TRIBAL_AREA') and not p.get('MemberOf') \
                and active_in(p, args.year) and (not args.region or p.get('Region') == args.region):
            listing.append((p.get('Region') or '', p['Name'], p['FromYear'], p['ToYear']))

    print(f'{n} rows | earliest start {lo} | latest end (ignoring "still exists" = 9999) {hi}')
    print('By Type:   ', dict(types))
    print('By geometry:', dict(geoms))
    print('By Region: ', dict(regions))
    if args.year is not None:
        print(f'\nTop-level polities and tribal areas active in {args.year:g}: {len(listing)}')
        for region, name, a, b in sorted(listing):
            print(f'  {region:32s} {name}   ({a:g} to {b:g})')


if __name__ == '__main__':
    main()
