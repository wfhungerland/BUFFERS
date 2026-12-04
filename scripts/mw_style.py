"""Figure style of the Makrowolf monitor (macrowolf.eu), for matplotlib.

Black and white (for print). Source Sans 3, thin lines, no frame, light horizontal grid with a dark zero line,
unit on the top tick label, few year labels, values written at the end of each line
(value bold, name small beneath), legend as coloured words above the plot.
Fonts: scripts/fonts (SIL Open Font License, see OFL.txt there).
"""
from pathlib import Path

import matplotlib as mpl
from matplotlib import font_manager

FONT_DIR = Path(__file__).resolve().parent / "fonts"
for f in FONT_DIR.glob("*.ttf"):
    font_manager.fontManager.addfont(str(f))

# black and white for print: black for the main series, greys for the rest, open vs. filled markers
INK = "#111111"      # main series, zero line, values
DARK = "#555555"     # second series
GREY = "#8c8c8c"     # third series, reference lines
TEXT = "#333333"     # labels
MUTE = "#8c8c8c"     # axis numbers, notes
GRID = "#e6e6e6"     # grid lines
BAND = "#efefef"     # shaded periods
W = 6.3              # text width of the manuscript, inches

mpl.rcParams.update({
    "font.family": "Source Sans 3",
    "font.size": 8.5,
    "text.color": TEXT,
    "axes.edgecolor": INK,
    "axes.labelcolor": MUTE,
    "axes.linewidth": 0.8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.spines.left": False,
    "axes.spines.bottom": False,  # the zero line takes its place
    "axes.grid": True,
    "axes.grid.axis": "y",
    "axes.axisbelow": True,
    "grid.color": GRID,
    "grid.linewidth": 0.7,
    "xtick.color": MUTE,
    "ytick.color": MUTE,
    "xtick.labelcolor": MUTE,
    "ytick.labelcolor": MUTE,
    "xtick.major.size": 0,
    "ytick.major.size": 0,
    "xtick.major.pad": 4,
    "ytick.major.pad": 3,
    "legend.frameon": False,
    "lines.linewidth": 1.4,
    "lines.solid_capstyle": "round",
    "pdf.fonttype": 42,
    "savefig.bbox": "tight",
})


def unit_ticks(ax, ticks, unit, fmt="{:g}", axis="y"):
    """Tick labels with the unit only on the top label, as in the monitor ("14 %", then 10, 5, 0)."""
    labs = [fmt.format(t) for t in ticks]
    labs[-1] = (labs[-1] + unit if unit == "%" else f"{labs[-1]} {unit}") if unit else labs[-1]
    if axis == "y":
        ax.set_yticks(ticks)
        ax.set_yticklabels(labs)
    else:
        ax.set_xticks(ticks)
        ax.set_xticklabels(labs)


def end_label(ax, x, y, value, name, color, dx=0.8, dy=0.0, fs=8.5):
    """Value bold in the line colour, name small beneath, left-aligned right of the last point."""
    ax.annotate(value, (x, y), xytext=(dx * 4, dy * 4 + 2), textcoords="offset points", fontsize=fs,
                fontweight="bold", color=color, ha="left", va="bottom", annotation_clip=False)
    ax.annotate(name, (x, y), xytext=(dx * 4, dy * 4 + 1), textcoords="offset points", fontsize=fs - 1,
                color=color, ha="left", va="top", annotation_clip=False)


def end_labels(ax, items, gap, dx=1.5, fs=8.5):
    """Several end labels, spread vertically so that they keep at least `gap` (data units) apart.

    items = [(x, y, value, name, colour), ...]
    """
    order = sorted(items, key=lambda it: it[1], reverse=True)
    ys = []
    for it in order:
        y = it[1] if not ys else min(it[1], ys[-1] - gap)
        ys.append(y)
    for it, y in zip(order, ys):
        x, y0, value, name, c = it
        ax.annotate(value, (x, y), xytext=(dx * 4, 2), textcoords="offset points", fontsize=fs, fontweight="bold",
                    color=c, ha="left", va="bottom", annotation_clip=False)
        ax.annotate(name, (x, y), xytext=(dx * 4, 1), textcoords="offset points", fontsize=fs - 1, color=c,
                    ha="left", va="top", annotation_clip=False)


def halo(lw=2.5):
    """White outline for labels that sit on top of data."""
    from matplotlib import patheffects as pe
    return [pe.withStroke(linewidth=lw, foreground="white")]


def colour_legend(ax, items, y=1.04, x=0.0, fs=8.5):
    """Legend as coloured words in one line above the plot.

    items = [(kind, label, colour), ...]; kind is "dot", "line" or None.
    """
    from matplotlib.lines import Line2D
    from matplotlib.offsetbox import AnchoredOffsetbox, DrawingArea, HPacker, TextArea
    boxes = []
    for i, (kind, lab, col) in enumerate(items):
        if kind in ("dot", "open"):
            da = DrawingArea(9, 8, 0, 0)
            da.add_artist(Line2D([4.5], [3.2], marker="o", ms=5.5, ls="",
                                 color="white" if kind == "open" else col, mec=col, mew=1.1))
            boxes.append(da)
        elif kind in ("line", "dash"):
            da = DrawingArea(16, 8, 0, 0)
            da.add_artist(Line2D([0, 15], [3.2, 3.2], color=col, lw=1.5, ls="--" if kind == "dash" else "-"))
            boxes.append(da)
        elif kind == "bar":
            from matplotlib.patches import Rectangle
            da = DrawingArea(9, 8, 0, 0)
            da.add_artist(Rectangle((0.5, -0.3), 7, 7, color=col, lw=0))
            boxes.append(da)
        boxes.append(TextArea(lab + ("      " if i < len(items) - 1 else ""), textprops=dict(color=col, fontsize=fs)))
    box = HPacker(children=boxes, align="center", pad=0, sep=2)
    anc = AnchoredOffsetbox(loc="lower left", child=box, pad=0, frameon=False, bbox_to_anchor=(x, y),
                            bbox_transform=ax.transAxes, borderpad=0)
    ax.add_artist(anc)


def period_note(ax, x, text, y=1.0, ha="center"):
    """Small grey label at the top of a marked period (like "Rezession" in the monitor)."""
    from matplotlib.transforms import blended_transform_factory as btf
    ax.text(x, y, text, transform=btf(ax.transData, ax.transAxes), fontsize=7.5, color=MUTE, ha=ha, va="bottom")


def zero_line(ax, y=0):
    ax.axhline(y, color=INK, lw=0.8, zorder=1.5)


def save(fig, path):
    fig.savefig(f"{path}.pdf")
    fig.savefig(f"{path}.png", dpi=200, facecolor="white")
