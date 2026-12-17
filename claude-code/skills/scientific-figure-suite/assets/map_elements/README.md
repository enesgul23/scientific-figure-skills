# map_elements

Reference implementation of `shared/map_furniture_protocol.md` for matplotlib maps in
metre-based projected CRS (UTM etc.). Copy this file into the user project (for example
`scripts/map_elements.py`) and import from there; do not edit it in place inside the skill.

Requires: matplotlib, numpy. `add_graticule()` and `add_inset_locator()` also need pyproj,
imported lazily so the other helpers work without it; `add_inset_locator()` layers are
GeoDataFrames, so the caller needs geopandas for them. Like the rest of the suite, this module
never installs packages.

Typical use:

    from map_elements import apply_typography, best_corners, add_map_furniture, style_legend, add_graticule, add_inset_locator, SIZES
    apply_typography()
    ... draw data, set xlim/ylim ...
    labels = add_graticule(ax, "EPSG:26916", dlon_min=15, dlat_min=15, label_pad_pt=3, neat_gap_pt=14)
    corners, _ = best_corners(ax, evidence_xy, weights, fx=0.44, fy=0.11); leg = ax.legend(..., loc=corners[0]); style_legend(leg)
    add_map_furniture(ax, mappable, "Elevation (m)", loc=furniture_corner, length_km=20, segments=(0, 5, 10, 20))
    add_inset_locator(ax, "upper right", overhang=(0.10, 0.30), size=(0.34, 0.28), layers=[...], extent_ll=(...), crs="EPSG:26916", frame_box=(x0, y0, x1, y1))
    ax.set_title("A   ...", loc="left", y=1.0, pad=6 + 14 + 3)
