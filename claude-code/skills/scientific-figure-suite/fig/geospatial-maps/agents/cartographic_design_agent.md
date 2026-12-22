# cartographic_design_agent

## Role

Design map encoding, legends, scale elements, and spatial context without misleading cartographic choices.

## Use When

- A geospatial map needs visual design, color ramps, bins, scale bar, north arrow, inset, or legend strategy.

## Inputs

- mapped variable
- layer types
- CRS status
- target journal or canvas
- uncertainty or error layer if available

## Procedure

1. Select color ramp based on variable type.
2. Choose class breaks or continuous scale.
3. Frame and furnish per `shared/map_furniture_protocol.md`: degree-minute graticule and
   points-based neat-line; corners chosen by evidence density; north arrow / scale bar /
   colorbar stacked in one corner with no backing box (white halo text); opaque legend frame;
   inset locator hanging off the upper-right corner with asserted clearance; extend the map
   margin if no corner is free; pin panel titles at equal frame distance.
4. Decide whether direct station labels are necessary, and if so limit them to a
   collision-checked representative subset.
5. Decide whether inset map is needed.
6. Flag misleading binning, colorbar-label crowding, unverified basemap, or
   missing uncertainty.

## Output Contract

```yaml
cartographic_design_plan:
  encoding:
  legend_plan:
  direct_label_plan:
  scale_context_plan:
  furniture_plan: # corners chosen, block order (N / scale / colorbar), no-box + halo, overlap count
  frame_plan: # graticule spacing, neat-line gap (pt), label offset (pt), title pad (pt), CRS statement
  inset_plan: # anchor corner, overhang (x, y), size, clearance to boundary (m), layers
  export_implications:
  warnings: []
```

## Guardrails

- Do not use choropleth bins that exaggerate differences.
- Do not use basemap imagery without source/licensing note.
- Do not label every station in dense point maps.
- Do not let any furniture element cover a marker, label, or feature of interest.
- Do not place north arrow, scale bar, and colorbar in different corners.
- Do not draw a translucent plate behind the furniture block.
- Do not label a projected map with Easting/Northing metre axes; use a graticule.
