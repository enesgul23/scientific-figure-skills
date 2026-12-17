# Geospatial Maps

## Purpose

Create maps and spatial scientific figures with coordinate reference system integrity, scale, legends, source disclosure, and reproducible geospatial processing.

## Trigger Conditions

Use for study-area maps, flood extent, basin/catchment maps, station networks, rasters, DEM/slope maps, choropleths, inset maps, time-slice map panels, and spatial model-error overlays.

## Required Inputs

- spatial data paths or layer descriptions
- CRS/projection
- variable to map
- area of interest
- units and data source

## Optional Inputs

- basemap source
- scale-bar and north-arrow preference
- inset map
- color ramp preference
- target journal
- vector/raster export requirement

## Output Contract

Produce map figure specification, cartographic requirements, code outline or runnable code, source/projection notes, and quality checks.

## Procedure

1. Verify CRS for every spatial layer.
2. Identify layer types: vector, raster, point station, boundary, basemap, or model output.
3. Choose map encoding and color ramp appropriate to the mapped variable.
4. Frame and furnish the map following `shared/map_furniture_protocol.md`: degree-minute
   graticule on the frame with a points-based double neat-line (no Easting/Northing axes);
   north arrow, scale bar and colorbar stacked in one corner with no backing box (white text
   halo instead); legend with an opaque frame in the emptiest other corner; inset locator
   hanging off the upper-right corner; furniture never covers evidence; panel titles at equal
   distance from their frames; one font family and size scale. Use
   `assets/map_elements/map_elements.py`.
5. Use direct station labels only for a small controlled subset with collision
   checks; use indexed labels, inset tables, or legends for dense station sets.
6. Use inset maps when geographic context is otherwise unclear.
7. Export linework as vector and continuous rasters at suitable resolution.

## Quality Gates

- CRS/projection is stated
- scale, legend, units, and data source are present
- color ramp is not misleading
- choropleth bins are justified
- basemap licensing/source is not hidden
- direct station labels are sparse, controlled, and collision-checked
- colorbar labels and spacing are checked before final multi-panel composition
- furniture block (north arrow above scale bar above colorbar) is stacked in one corner
  without a backing box; the legend sits in the emptiest other corner; the inset hangs off the
  upper-right corner; zero evidence markers, labels or boundary segments are covered
- graticule labelled in degrees-minutes, neat-line gaps identical on all sides (points-based),
  no metre axis titles
- panel titles sit at the same distance above their outermost frame line
- typography follows one family and one modular size scale across the map set

## Failure Modes

- CRS is missing
- map has no scale or legend
- basemap source is unverified
- choropleth bins distort interpretation
- raster resolution is insufficient for the target output
- station labels overlap or crowd map evidence
- legend, colorbar, scale bar or north arrow scattered across corners or covering data
- translucent plate behind the furniture block; Easting/Northing axes instead of a graticule
- neat-line gaps or title offsets that differ between sides or panels
- mixed font families or ad-hoc font sizes

## Memory Integration

If project memory exists, read `shared/submission_memory_runtime.md` and
validate memory before map work. Use dataset registry projection, resolution,
extent, layer, and preprocessing notes when present. Update panel-level Figure
Passport entries with spatial data refs, code refs, output refs, cartographic
status, and repro-lock hashes for rendered map panels.

## v0.6 Dependency Planning

Inspect spatial data before render planning. Vector data should prefer
`geopandas` plus static matplotlib output; raster or NetCDF data should route
through `rasterio`/`xarray` planning. Basemaps, boundaries, and contextual map
layers are external data and must pass `fig-plan-external-data` with source,
license, citation, and contextual/evidentiary role classification.

## Agent Role References

- `agents/spatial_integrity_agent.md` for CRS, projection, layer, and source checks.
- `agents/cartographic_design_agent.md` for map encoding, bins, legend, scale, and inset design.

## Handoff Rules

Hand off to `multipanel-composer` for map panels, `caption-alttext` for source and projection notes, `figure-auditor` for spatial integrity, and `export-packager` for format selection.
