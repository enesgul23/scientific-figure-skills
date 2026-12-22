# Map Furniture and GIS Layout Protocol

Applies to every map or spatial panel produced with this suite (study-area maps, station
networks, DEM/hillshade backdrops, choropleths, raster overlays, insets). "Furniture" means
every informative element that is not data: legend, colorbar, north arrow, scale bar,
graticule, neat-line, inset locator, CRS note, source note, panel letter.

Priority inside this protocol: evidence visibility > geometric consistency > legibility >
decoration. Nothing below may be traded for visual appeal.

## A. Placement

1. **Furniture never covers evidence.** No station marker, label, boundary vertex of interest,
   or annotated feature may sit under a legend, colorbar, scale bar, north arrow or inset. If
   the map has no empty corner, enlarge the map margin (extend the extent by a blank strip)
   rather than shrinking or hiding data. Verify in code (count overlaps; assert clearance).
2. **Automatic corner choice.** Score each corner by the evidence it contains, using the real
   footprint of the element to be placed (markers weight 1, sampled boundary vertices weight
   0.01 so a corner holding only a boundary ranks below an empty one but above one with a
   marker). Legend goes to the emptiest corner, the furniture block to the emptiest remaining
   corner, the inset to the upper-right (rule A4). Record the chosen corners in the figure
   passport or decision log.
3. **One furniture block, one corner.** North arrow, scale bar and colorbar are stacked
   vertically, centred on one vertical axis, in one corner. Order from top to bottom: north
   arrow, scale bar, colorbar. Block width = scale-bar length + small margin; the colorbar is
   the same width as the bar.
4. **Inset locator map** anchored to the upper-right corner of the main frame, hanging outside
   the frame as a layout callout: about 10 % of its own width to the right and 10-30 % of its
   own height above the frame (raise it until it clears the study-area boundary). Its lower
   edge must clear every boundary and marker by >= 2.5 km; assert this in code and remove the
   graticule labels that would sit under it. Content: state or national context in light grey,
   the parent basin in light blue, the study unit filled in the accent colour, the main frame as
   a black rectangle, sparse place labels, opaque white background, black 0.9 pt border.

## B. Style

5. **No backing box or translucent panel behind the furniture block.** The north arrow, scale
   bar and colorbar sit directly on the map; a semi-transparent plate under them is rejected as
   unaesthetic. Legibility on a busy backdrop comes from a thin white halo (path effect,
   ~2 pt) on numbers and labels, never from a box. The colorbar axes background is transparent.
6. **Legend** has an opaque white frame (0.6 pt grey edge, rounded corners, same font family
   and size as the rest); no translucency anywhere. Entries are ordered data-first (marker
   classes), lines and boundaries last.
7. **Scale bar is the alternating black/white type** with tick labels below and the unit once
   at the right end (0-5-10-20 km or a decade-friendly set); never a single black line with
   "20 km" above it.
8. **North arrow is a half-filled triangle with "N" above**, sized to the bar length; never
   taller than four legend line heights.
9. **Colorbar label states quantity and unit** (for example "Elevation (m)"), ticks rounded and
   sparse (4-6), outline 0.6 pt.
10. **Consistent geometry across a figure set.** Same corners, same bar segments, same font
    sizes, same frame gaps in every map of a manuscript, poster or report.

## C. GIS frame

11. **GIS layout, not a plot.** No "Easting (m)" / "Northing (m)" axis titles and no raw
    projected-metre tick labels. Use a geographic graticule (dashed thin grey lines, 15' or a
    decade-friendly spacing) labelled in degrees-minutes on the frame: longitude along top and
    bottom, latitude rotated along left and right; a double neat-line around the frame; the
    projection and datum stated once in the panel title, subtitle or caption (for example
    "NAD83 / UTM zone 16N, EPSG:26916; graticule NAD83").
12. **Frame geometry in points, not axes fractions.** The gap between the inner map frame and
    the outer neat-line and the offset of the graticule labels are set in points and converted
    per axis so that all four sides are visually identical regardless of the panel's aspect
    ratio (defaults: 14 pt neat-line gap, 3 pt label offset).
13. **Panel titles at equal distance from their frames.** Titles are pinned (`y=1.0`) with a
    fixed pad so that every panel's title sits the same distance above its outermost frame
    line: map panels 6 pt above the neat-line (pad = 6 + neat-line gap + 3), plain panels 6 pt
    above the axes. Keep map panel titles short; move projection text to the subtitle.
14. **Panel letter, CRS and source are text**, not furniture inside the map: panel letter in
    the panel title, CRS in title/subtitle/caption, sources in a footnote line.

## D. Typography

15. **One family, one modular scale.** Sans-serif (Arial/Helvetica when available, DejaVu Sans
    fallback), monospace only for codes and identifiers. Suptitle 14-15 bold, panel titles 11
    bold with the panel letter, axis labels 9, tick and graticule labels 7.5-8, legend and key
    text 7-8, source note 6.5. Never mix more than two font sizes inside one element.

## Reference implementation

`assets/map_elements/map_elements.py` (copied into the user project as
`scripts/map_elements.py`) implements this protocol for matplotlib maps in metre-based
projections:

| Function | Rule(s) |
|---|---|
| `apply_typography()` | 15 |
| `best_corners(ax, xy, weights, fx, fy)` | 1, 2 |
| `add_map_furniture(ax, mappable, label, loc, length_km, segments, box=False)` | 3, 5, 7, 8, 9 |
| `style_legend(leg)` | 6 |
| `add_graticule(ax, crs, dlon_min, dlat_min, label_pad_pt, neat_gap_pt)` | 11, 12 |
| `add_inset_locator(ax, loc, layers, extent_ll, crs, frame_box, size, overhang)` | 4 |
| `HALO`, `SIZES` | 5, 15 |

Re-use it rather than writing ad-hoc scale bars, colorbars or graticules.

## Quality gates (geospatial-maps)

- furniture block present, stacked, single corner, no backing box: PASS/FAIL
- legend, furniture block and inset cover zero evidence markers/labels/boundary: PASS/FAIL
  (count overlaps; inset clearance >= 2.5 km)
- graticule present and labelled in degrees-minutes on all free frame sides; no metre axis
  titles: PASS/FAIL
- neat-line gap and label offsets identical on all four sides (points-based): PASS/FAIL
- panel titles at equal distance from their frames: PASS/WARN
- font family and size scale consistent with the figure set: PASS/WARN
- corner decision recorded: PASS/WARN
