"""Shared map furniture, GIS frame and typography for matplotlib maps in projected metre CRS.

Implements shared/map_furniture_protocol.md of the scientific-figure-suite:
  apply_typography()      one sans-serif family, one modular size scale
  best_corners(ax, xy)    rank corners from emptiest to busiest for legend and furniture block
  add_map_furniture(...)  north arrow above scale bar above colorbar, one corner, no backing box
  add_north_scale_block() same block without a colorbar
  style_legend(leg)       opaque legend frame
  add_graticule(...)      degree-minute graticule labels on the frame and a points-based neat-line
  add_inset_locator(...)  inset locator map anchored to (and optionally hanging off) a frame corner

pyproj is imported lazily: only add_graticule() and add_inset_locator() need it.
"""
from __future__ import annotations

import matplotlib
import matplotlib.patches as mpatches
import numpy as np
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch
import matplotlib.patheffects as pe

HALO = [pe.withStroke(linewidth=2.2, foreground="white")]  # white halo keeps unboxed text legible on the map

BOX_FC, BOX_EC, BOX_ALPHA, BOX_LW = "white", "#555555", 0.88, 0.6
SIZES = dict(suptitle=14.5, subtitle=9.5, panel=11, axis=9, tick=7.8, legend=7.4, key=7.2, note=6.6, code=6.8)


def apply_typography(prefer=("Arial", "Helvetica", "Liberation Sans", "DejaVu Sans")):
    """Set one sans-serif family (first available) and the modular size scale."""
    available = {f.name for f in font_manager.fontManager.ttflist}
    family = next((f for f in prefer if f in available), "DejaVu Sans")
    matplotlib.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": [family, "DejaVu Sans"],
        "font.size": SIZES["tick"], "axes.titlesize": SIZES["panel"], "axes.titleweight": "bold",
        "axes.labelsize": SIZES["axis"], "xtick.labelsize": SIZES["tick"], "ytick.labelsize": SIZES["tick"],
        "legend.fontsize": SIZES["legend"], "axes.linewidth": 0.7, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
        "mathtext.fontset": "dejavusans", "pdf.fonttype": 42, "ps.fonttype": 42,
    })
    return family


def _corner_boxes(ax, fx=0.30, fy=0.25):
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    w, h = x1 - x0, y1 - y0
    return {
        "upper left": (x0, y1 - fy * h, x0 + fx * w, y1),
        "upper right": (x1 - fx * w, y1 - fy * h, x1, y1),
        "lower left": (x0, y0, x0 + fx * w, y0 + fy * h),
        "lower right": (x1 - fx * w, y0, x1, y0 + fy * h),
    }


def best_corners(ax, xy, weights=None, fx=0.30, fy=0.25):
    """Return corners sorted from emptiest to busiest given evidence coordinates (N x 2 array)."""
    xy = np.asarray(xy, dtype=float).reshape(-1, 2)
    weights = np.ones(len(xy)) if weights is None else np.asarray(weights, dtype=float)
    scores = {}
    for name, (a, b, c, d) in _corner_boxes(ax, fx, fy).items():
        m = (xy[:, 0] >= a) & (xy[:, 0] <= c) & (xy[:, 1] >= b) & (xy[:, 1] <= d)
        scores[name] = float(weights[m].sum())
    return sorted(scores, key=lambda k: (scores[k], k)), scores


def style_legend(leg, fontsize=None):
    fr = leg.get_frame()
    fr.set_facecolor(BOX_FC); fr.set_edgecolor(BOX_EC); fr.set_alpha(1.0); fr.set_linewidth(BOX_LW)
    fr.set_boxstyle("round,pad=0.3,rounding_size=0.6")
    if fontsize:
        for t in leg.get_texts():
            t.set_fontsize(fontsize)
    return leg


def _north_arrow(ax, cx, y_base, arrow_h, aw, fontsize, zorder):
    y_top = y_base + arrow_h
    notch = y_base + 0.25 * arrow_h
    ax.add_patch(mpatches.Polygon([[cx, y_top], [cx - aw / 2, y_base], [cx, notch]], closed=True,
                                  fc="black", ec="black", lw=0.6, zorder=zorder))
    ax.add_patch(mpatches.Polygon([[cx, y_top], [cx + aw / 2, y_base], [cx, notch]], closed=True,
                                  fc="white", ec="black", lw=0.6, zorder=zorder))
    ax.text(cx, y_top + 0.15 * arrow_h, "N", ha="center", va="bottom", fontsize=fontsize + 1.5, fontweight="bold", zorder=zorder, path_effects=HALO)
    return y_top + 0.15 * arrow_h + 1.4 * arrow_h * 0.35


def _scale_bar(ax, cx, y_bar, L, segments, bar_h, fontsize, h, w, zorder):
    xs = cx - L / 2
    for i in range(len(segments) - 1):
        a, b = segments[i] * 1000.0, segments[i + 1] * 1000.0
        ax.add_patch(mpatches.Rectangle((xs + a, y_bar), b - a, bar_h, fc="black" if i % 2 == 0 else "white",
                                        ec="black", lw=0.6, zorder=zorder))
    for s in segments:
        ax.text(xs + s * 1000.0, y_bar - 0.004 * h, f"{s:g}", ha="center", va="top", fontsize=fontsize, zorder=zorder, path_effects=HALO)
    ax.text(xs + L + 0.010 * w, y_bar + bar_h / 2, "km", ha="left", va="center", fontsize=fontsize, zorder=zorder, path_effects=HALO)


def add_map_furniture(ax, mappable=None, cbar_label="", loc="lower left", length_km=20.0,
                      segments=(0, 5, 10, 20), fontsize=None, pad_frac=0.018, zorder=30, fig=None, box=False):
    """North arrow above scale bar above (optional) colorbar, stacked on one axis.
    No backing box by default (box=False): the elements sit directly on the map and their text
    carries a white halo for legibility.

    Returns the bounding box (x0, y0, x1, y1) of the block in data units.
    """
    fontsize = fontsize or SIZES["legend"]
    fig = fig or ax.figure
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    w, h = x1 - x0, y1 - y0
    L = length_km * 1000.0
    bar_h = 0.0055 * h
    text_h = 0.017 * h
    arrow_h = 0.030 * h
    aw = 0.014 * w
    cb_h = 0.012 * h if mappable is not None else 0.0
    cb_gap = 0.030 * h if mappable is not None else 0.0   # room for ticks + label under the bar
    inner_pad = 0.010 * h
    block_w = L + 0.11 * w
    block_h = inner_pad + cb_h + cb_gap + text_h + bar_h + 0.012 * h + arrow_h + 0.04 * h + inner_pad
    px, py = pad_frac * w, pad_frac * h
    cx = (x1 - px - block_w / 2) if "right" in loc else (x0 + px + block_w / 2)
    by = (y0 + py) if "lower" in loc else (y1 - py - block_h)
    if box:
        ax.add_patch(FancyBboxPatch((cx - block_w / 2, by), block_w, block_h, boxstyle="round,pad=0,rounding_size=%f" % (0.01 * w),
                                    fc=BOX_FC, ec=BOX_EC, lw=BOX_LW, alpha=BOX_ALPHA, zorder=zorder - 1))
    y = by + inner_pad
    if mappable is not None:
        # colorbar as an inset axes located in data coordinates
        xa, ya = ax.transData.transform((cx - L / 2, y + cb_gap))
        xb, yb = ax.transData.transform((cx + L / 2, y + cb_gap + cb_h))
        bb = ax.get_position(); fw, fh = fig.get_size_inches() * fig.dpi
        cax = fig.add_axes([xa / fw, ya / fh, (xb - xa) / fw, (yb - ya) / fh])
        cb = fig.colorbar(mappable, cax=cax, orientation="horizontal")
        cb.set_label(cbar_label, fontsize=fontsize, labelpad=2)
        cb.ax.tick_params(labelsize=fontsize - 0.6, length=2, width=0.5, pad=1.5)
        cb.locator = matplotlib.ticker.MaxNLocator(5); cb.update_ticks()
        cb.outline.set_linewidth(0.6)
        cax.set_zorder(zorder); cax.patch.set_alpha(0.0)
        for t in cax.get_xticklabels():
            t.set_path_effects(HALO)
        cax.xaxis.label.set_path_effects(HALO)
        y += cb_gap + cb_h + 0.012 * h
    y_bar = y + text_h
    _scale_bar(ax, cx, y_bar, L, segments, bar_h, fontsize, h, w, zorder)
    _north_arrow(ax, cx, y_bar + bar_h + 0.012 * h, arrow_h, aw, fontsize, zorder)
    return (cx - block_w / 2, by, cx + block_w / 2, by + block_h)


def add_north_scale_block(ax, loc="lower right", length_km=20.0, segments=(0, 5, 10, 20), fontsize=None, **kw):
    return add_map_furniture(ax, None, "", loc=loc, length_km=length_km, segments=segments, fontsize=fontsize, **kw)


# ----------------------------------------------------------------------------------------------
# GIS-layout elements: graticule with degree-minute frame labels, neat-line, inset locator map
# ----------------------------------------------------------------------------------------------
def _transformer(src_crs, dst_crs):
    """pyproj Transformer (x/y order), imported lazily so the furniture helpers work without pyproj."""
    try:
        from pyproj import Transformer
    except ImportError as exc:
        raise ImportError("add_graticule() and add_inset_locator() need pyproj (pip install pyproj)") from exc
    return Transformer.from_crs(src_crs, dst_crs, always_xy=True)


def _dms(v, is_lon):
    hemi = ("E" if v >= 0 else "W") if is_lon else ("N" if v >= 0 else "S")
    v = abs(v)
    d = int(v + 1e-9); m = int(round((v - d) * 60))
    if m == 60:
        d += 1; m = 0
    return f"{d}°{m:02d}'{hemi}" if m else f"{d}°{hemi}"


def add_graticule(ax, crs, dlon_min=15, dlat_min=15, color="#6b6b6b", lw=0.45, alpha=0.7, fontsize=None,
                  label_pad_pt=3.0, neatline=True, neat_gap_pt=14.0, zorder=12, **_ignored):
    """Draw geographic graticule lines across a projected map and label them on the frame
    (longitude on top/bottom, latitude rotated on left/right), ArcGIS/QGIS layout style.

    dlon_min, dlat_min : graticule spacing in arc-minutes.
    Returns list of label artists.
    """
    fontsize = fontsize or SIZES["tick"]
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    w, h = x1 - x0, y1 - y0
    fig = ax.figure
    bb = ax.get_position(); fw_in, fh_in = fig.get_size_inches()
    ax_w_pt, ax_h_pt = bb.width * fw_in * 72.0, bb.height * fh_in * 72.0
    # identical gaps on all four sides, expressed in points and converted per axis
    lp_x, lp_y = label_pad_pt / ax_w_pt * w, label_pad_pt / ax_h_pt * h
    gx, gy = neat_gap_pt / ax_w_pt, neat_gap_pt / ax_h_pt
    to_ll = _transformer(crs, "EPSG:4326")
    to_xy = _transformer("EPSG:4326", crs)
    # geographic bounds of the frame
    cx = np.linspace(x0, x1, 60); cy = np.linspace(y0, y1, 60)
    edge_x = np.concatenate([cx, cx, np.full(60, x0), np.full(60, x1)])
    edge_y = np.concatenate([np.full(60, y0), np.full(60, y1), cy, cy])
    lons, lats = to_ll.transform(edge_x, edge_y)
    dlon, dlat = dlon_min / 60.0, dlat_min / 60.0
    lon_ticks = np.arange(np.floor(lons.min() / dlon) * dlon, lons.max() + dlon, dlon)
    lat_ticks = np.arange(np.floor(lats.min() / dlat) * dlat, lats.max() + dlat, dlat)
    artists = []
    ax.set_xticks([]); ax.set_yticks([]); ax.set_xlabel(""); ax.set_ylabel("")
    for sp in ax.spines.values():
        sp.set_linewidth(1.1); sp.set_zorder(zorder + 2)

    def frame_cross(xs, ys):
        """Return (x, y) where the polyline crosses each of the four frame edges."""
        out = {}
        for k in range(len(xs) - 1):
            xa, ya, xb, yb = xs[k], ys[k], xs[k + 1], ys[k + 1]
            for name, val, isx in (("bottom", y0, False), ("top", y1, False), ("left", x0, True), ("right", x1, True)):
                a, b = (xa, xb) if isx else (ya, yb)
                if (a - val) * (b - val) <= 0 and a != b:
                    t = (val - a) / (b - a)
                    px, py = xa + t * (xb - xa), ya + t * (yb - ya)
                    if x0 - 1 <= px <= x1 + 1 and y0 - 1 <= py <= y1 + 1:
                        out.setdefault(name, (px, py))
        return out

    for lon in lon_ticks:
        la = np.linspace(lats.min() - 0.2, lats.max() + 0.2, 200)
        xs, ys = to_xy.transform(np.full_like(la, lon), la)
        ax.plot(xs, ys, color=color, lw=lw, alpha=alpha, ls=(0, (4, 3)), zorder=zorder, clip_on=True)
        c = frame_cross(xs, ys)
        if "bottom" in c:
            artists.append(ax.text(c["bottom"][0], y0 - lp_y, _dms(lon, True), ha="center", va="top", fontsize=fontsize, clip_on=False, zorder=zorder + 3))
        if "top" in c:
            artists.append(ax.text(c["top"][0], y1 + lp_y, _dms(lon, True), ha="center", va="bottom", fontsize=fontsize, clip_on=False, zorder=zorder + 3))
    for lat in lat_ticks:
        lo = np.linspace(lons.min() - 0.2, lons.max() + 0.2, 200)
        xs, ys = to_xy.transform(lo, np.full_like(lo, lat))
        ax.plot(xs, ys, color=color, lw=lw, alpha=alpha, ls=(0, (4, 3)), zorder=zorder, clip_on=True)
        c = frame_cross(xs, ys)
        if "left" in c:
            artists.append(ax.text(x0 - lp_x, c["left"][1], _dms(lat, False), ha="right", va="center", rotation=90, fontsize=fontsize, clip_on=False, zorder=zorder + 3))
        if "right" in c:
            artists.append(ax.text(x1 + lp_x, c["right"][1], _dms(lat, False), ha="left", va="center", rotation=270, fontsize=fontsize, clip_on=False, zorder=zorder + 3))
    if neatline:
        ax.add_patch(mpatches.Rectangle((-gx, -gy), 1 + 2 * gx, 1 + 2 * gy, transform=ax.transAxes, fill=False,
                                        ec="black", lw=0.6, clip_on=False, zorder=zorder + 2))
    return artists


def add_inset_locator(ax, loc, layers, extent_ll, crs, frame_box=None, size=(0.27, 0.24), pad=0.02,
                      labels=(), title=None, fontsize=None, zorder=30, pos=None, overhang=0.0):
    """Inset locator map inside `ax` (axes-fraction corner `loc`).

    layers : list of (GeoDataFrame in `crs`, dict(plot kwargs)) drawn in order.
    extent_ll : (lon_min, lat_min, lon_max, lat_max) of the inset in degrees.
    frame_box : (x0, y0, x1, y1) in `crs` metres drawn as the main-map extent rectangle.
    labels : list of (lon, lat, text, kwargs).
    pos : explicit [x, y, w, h] in axes fraction (overrides loc/size/pad).
    overhang : fraction of the inset's own size that hangs outside the map frame at the
        corner given by `loc` (e.g. 0.10 -> 10 % out at top and right for 'upper right');
        a scalar or an (x, y) pair.
    """
    fontsize = fontsize or SIZES["note"]
    wf, hf = size
    xa = 1 - pad - wf if "right" in loc else pad
    ya = 1 - pad - hf if "upper" in loc else pad
    if overhang:
        ox, oy = (overhang, overhang) if np.isscalar(overhang) else overhang
        xa = (1 - (1 - ox) * wf) if "right" in loc else (-ox * wf)
        ya = (1 - (1 - oy) * hf) if "upper" in loc else (-oy * hf)
    if pos is not None:
        xa, ya, wf, hf = pos
    ins = ax.inset_axes([xa, ya, wf, hf], zorder=zorder)
    ins.set_in_layout(False)
    for gdf, kw in layers:
        gdf.plot(ax=ins, **kw)
    to_xy = _transformer("EPSG:4326", crs)
    ex0, ey0 = to_xy.transform(extent_ll[0], extent_ll[1]); ex1, ey1 = to_xy.transform(extent_ll[2], extent_ll[3])
    if frame_box is not None:
        fx0, fy0, fx1, fy1 = frame_box
        ins.add_patch(mpatches.Rectangle((fx0, fy0), fx1 - fx0, fy1 - fy0, fill=False, ec="black", lw=0.9, zorder=10))
    for lon, lat, text, kw in labels:
        px, py = to_xy.transform(lon, lat)
        ins.text(px, py, text, fontsize=fontsize, ha="center", va="center", zorder=11, **kw)
    ins.set_xlim(ex0, ex1); ins.set_ylim(ey0, ey1); ins.set_aspect("equal")
    ins.set_xticks([]); ins.set_yticks([])
    ins.set_facecolor("white")
    for sp in ins.spines.values():
        sp.set_linewidth(0.9); sp.set_edgecolor("black")
    ins.patch.set_alpha(1.0)
    if title:
        ins.set_title(title, fontsize=fontsize, pad=2)
    return ins
