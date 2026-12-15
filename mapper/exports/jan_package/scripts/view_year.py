"""
view_year.py -- draw the map for ONE year as a web page you can open in a browser.

  python view_year.py -235
  python view_year.py -235 --all --out nested_235.html
  python view_year.py 100 --type POLITY --type CITY

The result is a single .html file (zoom, pan, click a shape for its name and
dates). It needs an internet connection to load the background map.
Years: negative = BCE, e.g. -235 = 235 BC. Decimals work (-235.5 = mid-year).

  --type   which kinds of rows to draw (default POLITY and TRIBAL_AREA;
           also TRANSIENT = armies, fleets, borders-in-motion; CITY)
  --all    also draw nested sub-areas (provinces, member states), not just
           the top-level polities; armies, fleets and cities are always drawn. Nested rows lie ON TOP of their parent.
Needs:  pip install folium
"""
import argparse
import io

import folium

from geojson_io import iter_features, find_data, active_in

GREY = '#999999'   # used when a row has no single color (parent made of many colored parts)


def hex_color(p):
    r, g, b = p.get('ColorR'), p.get('ColorG'), p.get('ColorB')
    try:
        return '#{:02x}{:02x}{:02x}'.format(int(r), int(g), int(b))
    except (TypeError, ValueError):
        return GREY


def add(m, ft, color):
    p, g = ft['properties'], ft['geometry']
    label = f"{p.get('Name')} [{p.get('Type')}] ({p.get('FromYear')} to {p.get('ToYear')})"
    if g['type'] == 'Point':
        pts = [g['coordinates']]
    elif g['type'] == 'MultiPoint':
        pts = g['coordinates']
    else:
        gj = folium.GeoJson(g, style_function=lambda _f, c=color: {'fillColor': c, 'color': c, 'weight': 2, 'fillOpacity': 0.5})
        folium.Popup(label).add_to(gj)
        gj.add_to(m)
        return
    for lon, lat in pts:
        folium.CircleMarker([lat, lon], radius=5, color=color, fill=True, fill_color=color,
                            fill_opacity=0.8, popup=label).add_to(m)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--file', help='data file (default: found automatically, see README)')
    ap.add_argument('year', type=float)
    ap.add_argument('--type', action='append')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--out')
    a = ap.parse_args()
    types = set(a.type or ['POLITY', 'TRIBAL_AREA'])
    out = a.out or f'map_{a.year:g}.html'

    areas, points = [], []
    for ft in iter_features(find_data(a.file)):
        p = ft['properties']
        if p.get('Type') not in types or not active_in(p, a.year):
            continue
        if p.get('MemberOf') and not a.all and p.get('Type') in ('POLITY', 'TRIBAL_AREA'):
            continue   # nested provinces/members are hidden unless --all (movements and cities are always kept)
        (points if ft['geometry']['type'] in ('Point', 'MultiPoint') else areas).append((ft, hex_color(p)))

    m = folium.Map(location=[35, 25], zoom_start=4,
                   tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Physical_Map/MapServer/tile/{z}/{y}/{x}',
                   attr='Esri')
    for ft, c in areas:      # shapes first, then dots/cities on top, so nothing gets buried
        add(m, ft, c)
    for ft, c in points:
        add(m, ft, c)
    m.save(out)
    with io.open(out, encoding='utf-8') as f:
        html = f.read().replace('<html>', '<html lang="en">', 1)   # stops browsers offering to "translate" place names
    with io.open(out, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f'{len(areas)} areas and {len(points)} points active in {a.year:g}. Wrote {out}')


if __name__ == '__main__':
    main()
