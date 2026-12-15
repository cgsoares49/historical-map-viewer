# MAPPER historical-polity dataset: a starter package

This package is a first look at a large, hand-built dataset of historical
territories (empires, kingdoms, tribal areas, cities, and the armies and fleets
that moved between them), exported in a standard GIS format. It comes from the
data behind the MAPPER viewer at **mapper.historymaps.org**.

You do not need to install anything to start: open any `.html` file in
`maps/` in a web browser.

## What is in the folder

| Folder / file | What it is |
|---|---|
| `maps/` | Ready-made web maps: the world in 500, 300 and 235 BC, and the armies and fleets moving in mid-235 BC. Open in a browser; zoom, pan, click a shape for its name and dates. Needs internet for the background map. |
| `samples/` | Small data files to try in QGIS, geojson.io (drag the file onto the page) or Excel. |
| `samples/overview_all_rows.csv` | One line per row for the *whole* dataset, with every column except the full shape. Good for sorting and counting in Excel. |
| `scripts/` | Small Python scripts to explore, filter and map the data (see below). Optional. |
| `data/` | Where to save the big data file, if you are sent it. |
| The full dataset | Too large to email (about 450 MB); download link supplied separately. |

## What is GeoJSON?

GeoJSON is a plain-text file format for map shapes. Each shape is a *Feature*
with two parts: **properties** (name, dates, color, ...) and **geometry** (the
outline, as longitude/latitude coordinates). A file is just a list of Features.
Any GIS program can open it, and so can any text editor.

## What one row means

Every row is one territory, point, or movement **for one stretch of time**.
When a border changes, that is a new row, not an edit; so one polity usually has
many rows, one per period with a stable shape.

| Column | Meaning |
|---|---|
| `Name` | Name of the polity, area, city or movement. |
| `FromYear`, `ToYear` | Date range. **Negative = BCE.** Decimals divide the year into tenths; see "Dates" below. |
| `Type` | `POLITY` (a state or empire), `TRIBAL_AREA` (area of a people without a state), `TRANSIENT` (a short-lived movement: an army's march, a fleet's voyage, a revolt zone), `CITY` (a point). |
| `MemberOf` | Name of the parent polity if this row is a province or member of a larger one; blank for top-level rows. |
| `FullPath` | The complete chain of parents, e.g. `Persian Empire - Egypt - Lower Egypt Nome 6`. Use this rather than `MemberOf` when names repeat. |
| `SourceRun` | The top-level polity whose export produced this row (a bookkeeping column). |
| `Region`, `Subregion` | Broad geographic classification (Seshat's scheme), assigned from where the row's shape lies today; approximate. |
| `Area` | Area of the shape (approximately square kilometers); `Length` for movements (kilometers). |
| `ColorR`, `ColorG`, `ColorB` | The color used on the MAPPER map (0-255). Some rows have no single color. |
| `References` | Source links where recorded (often blank). |
| `Generated`, `Index`, `OverlapNote` | Export date; row number within this file; occasional note about overlaps. |

### Parents and children
A parent polity's shape **includes** its members' shapes (the same convention as
the Cliopatria dataset). A parent made up of differently colored members has
`ColorR` = "various component colors". Draw parents first and members after, as
`view_year.py --all` does, or draw top-level rows only (the default).

### Dates
Years are written as numbers that always **increase through time**, so a
BCE year runs from its larger-magnitude decimal (January) down to its smaller
one (December): within 235 BC, `-235.9` is January, `-235.6` about April, and
`-235.0` December. The next January is `-234.9`. So `-235.9` is earlier than
`-235.0`, and an ordinary "is this row active in year Y?" test
(`FromYear <= Y <= ToYear`) works with no special handling. A `ToYear` of
`-1` or `9999` means "no end recorded yet" in this build.

### How it is made
Territories are drawn by hand in a map editor, tile by tile, against historical
atlases and scholarly histories (New Cambridge Ancient History and others), and
dated to a tenth of a year where the sources allow. A script then merges the
tiles into whole polities, nests members under parents, and exports the result.
The hand-built year-by-year detail currently runs through **235 BC**; later
periods are coarser and still to be reworked. Coverage and detail vary by area:
the Mediterranean and Near East are the most developed.

### Known rough edges
- A few names carry stray quote or comma characters from the source files
  (for example `"Elamite Tributary`). These are left as they are in the source.
- `TRANSIENT` rows have no color (the map colors them by owner at draw time).
- Shapes are as drawn, not reconciled with other datasets.

## The scripts (optional)

You need Python 3 and, once: `pip install shapely folium`.
Open a command prompt **in this folder** and run any of these. You never have to
name the data file: the scripts use the big file if you have saved it in the
`data/` folder, and otherwise the small sample (which covers 235 BC only).

```
python scripts/view_year.py -235            # makes map_-235.html; open it in a browser
python scripts/view_year.py -300            # needs the big data file in data/
python scripts/view_year.py -235.5 --type TRANSIENT --out armies.html   # armies and fleets mid-235 BC
python scripts/summary.py --year -235       # prints who exists in 235 BC
python scripts/filter_dataset.py --out roman.geojson --source-run "Roman Republic"
python scripts/filter_dataset.py --out year235.geojson --from-year -235.9 --to-year -235.0   # all of 235 BC
```

`-235` is December of 235 BC; `-235.9` is January (see "Dates"). Add `-h` to any
command for the full list of options. To use a different file, add `--file PATH`.

**The big file:** if you were sent `MAPPER_full_dataset_....geojsonl.gz`, save it in the
`data/` folder without unzipping it. It is read one row at a time, so a normal laptop copes.

## About the project
Questions, corrections and ideas are very welcome: please reply to whoever sent
you this package.
