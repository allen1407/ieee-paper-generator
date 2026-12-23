#!/usr/bin/env python3
"""Draw an IEEE-sized figure from a JSON spec.  figure.py spec.json --out fig.png"""
import argparse
import json
import os
import sys

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
except ImportError:
    sys.exit("matplotlib is missing. In the work folder: python3 -m venv venv && venv/bin/pip install matplotlib, "
             "then run this script with venv/bin/python.")

# Distinguishable in greyscale and for colour-blind readers.
COLORS = ["#1b4f8a", "#d98324", "#4b9b7a", "#9c4f77", "#7a7a7a", "#c9b23c"]
HATCH = ["", "///", "...", "xx", "\\\\\\", "++"]
MARK = ["o", "s", "^", "D", "v", "x"]


def flow(ax, s, w):
    nodes = {n["id"]: n for n in s["nodes"]}
    edges = [(e[0], e[1], e[2] if len(e) > 2 else "") for e in s.get("edges", [])]
    for a, b, _ in edges:
        if a not in nodes or b not in nodes:
            sys.exit("Edge uses an unknown node: %s -> %s" % (a, b))
    row = {i: n.get("row", 0) for i, n in nodes.items()}
    order = list(nodes)
    for _ in nodes:  # longest path, ignoring edges that point back up the list
        for a, b, _l in edges:
            if order.index(a) < order.index(b) and "row" not in nodes[b]:
                row[b] = max(row[b], row[a] + 1)
    levels = {}
    for i in order:
        levels.setdefault(row[i], []).append(i)
    down = s.get("direction", "down") == "down"
    depth, breadth = max(levels) + 1, max(len(v) for v in levels.values())
    lines = max(n["label"].count("\n") + 1 for n in nodes.values())
    if down:
        h = s.get("height", depth * (0.24 + 0.15 * lines) + (depth - 1) * 0.24 + 0.1)
        bw, bh, gy = min(2.4, w / breadth - 0.12), 0.14 + 0.15 * lines, 0
    else:
        gap = 0.3
        bw = (w - 0.06 - gap * (depth - 1)) / depth
        bh = 0.16 + 0.15 * lines
        h = s.get("height", breadth * (bh + 0.16) + 0.04)
    ax.figure.set_size_inches(w, h)
    ax.set_position([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    pos = {}
    for lv, ids in levels.items():
        for j, i in enumerate(ids):
            if down:
                pos[i] = (w * (j + 0.5) / len(ids), h - 0.05 - bh / 2 - lv * ((h - 0.1 - bh) / max(1, depth - 1)))
            else:
                pos[i] = (0.03 + bw / 2 + lv * (bw + gap), h - h * (j + 0.5) / len(ids))
    for i, (x, y) in pos.items():
        ax.add_patch(FancyBboxPatch((x - bw / 2, y - bh / 2), bw, bh, boxstyle="round,pad=0,rounding_size=0.05",
                                    fc="#eef3f9", ec=COLORS[0], lw=0.9))
        t = ax.text(x, y, nodes[i]["label"], ha="center", va="center", fontsize=8)
        ax.figure.canvas.draw()
        bb = t.get_window_extent().transformed(ax.transData.inverted())
        if bb.width > bw - 0.06:
            print("WARN: label too wide for its box, add \\n or shorten: %r" % nodes[i]["label"])
    for a, b, lab in edges:
        (x1, y1), (x2, y2) = pos[a], pos[b]
        back = row[b] < row[a] or (down and row[b] - row[a] > 1) or (not down and row[b] - row[a] > 1)
        if down:
            if row[a] == row[b]:
                sg = 1 if x2 > x1 else -1
                p, q, c = (x1 + sg * bw / 2, y1), (x2 - sg * bw / 2, y2), "arc3"
            elif back:
                p, q, c = (x1 + bw / 2, y1), (x2 + bw / 2, y2), "arc3,rad=%s" % (0.35 if y2 > y1 else -0.35)
            else:
                p, q, c = (x1, y1 - bh / 2), (x2, y2 + bh / 2), "arc3"
        else:
            if row[a] == row[b]:
                sg = 1 if y2 > y1 else -1
                p, q, c = (x1, y1 + sg * bh / 2), (x2, y2 - sg * bh / 2), "arc3"
            else:
                sg = 1 if x2 > x1 else -1
                p, q, c = (x1 + sg * bw / 2, y1), (x2 - sg * bw / 2, y2), "arc3,rad=0.3" if back else "arc3"
        ax.add_patch(FancyArrowPatch(p, q, connectionstyle=c, arrowstyle="-|>", mutation_scale=8, lw=0.9,
                                     color="#333333", shrinkA=0, shrinkB=0))
        if lab:
            side = 0.06 if down else 0
            ax.text((p[0] + q[0]) / 2 + side, (p[1] + q[1]) / 2 + (0 if down else 0.05), lab, fontsize=7,
                    ha="left" if down else "center", va="center" if down else "bottom")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("spec")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(a.spec, encoding="utf-8") as f:
        s = json.load(f)
    plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Nimbus Roman", "Liberation Serif", "DejaVu Serif"],
                         "mathtext.fontset": "stix", "font.size": 8, "axes.labelsize": 8, "legend.fontsize": 7,
                         "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "axes.linewidth": 0.6, "pdf.fonttype": 42,
                         "hatch.linewidth": 0.4})
    w = s.get("width", 3.5)
    fig, ax = plt.subplots(figsize=(w, s.get("height", 2.3)))
    k = s["kind"]
    if k == "flow":
        flow(ax, s, w)
    elif k == "heatmap":
        im = ax.imshow(s["data"], cmap="Blues", aspect="auto")
        ax.set_xticks(range(len(s["cols"])), s["cols"])
        ax.set_yticks(range(len(s["rows"])), s["rows"])
        hi = max(max(r) for r in s["data"])
        lo = min(min(r) for r in s["data"])
        if s.get("values", True):
            for i, r in enumerate(s["data"]):
                for j, v in enumerate(r):
                    ax.text(j, i, "%g" % v, ha="center", va="center", fontsize=7,
                            color="white" if v > lo + 0.6 * (hi - lo) else "black")
        fig.colorbar(im, ax=ax, fraction=0.046)
    else:
        x, ser = s["x"], s["series"]
        for n, v in ser.items():
            if len(v) != len(x):
                sys.exit("Series %r has %d values for %d x positions" % (n, len(v), len(x)))
        for j, (name, v) in enumerate(ser.items()):
            c = COLORS[j % 6]
            if k in ("bar", "barh"):
                bw = 0.75 / len(ser)
                at = [i + (j - (len(ser) - 1) / 2) * bw for i in range(len(x))]
                f = ax.bar if k == "bar" else ax.barh
                b = f(at, v, bw * 0.94, label=name, color=c, edgecolor="white", hatch=HATCH[j % 6], linewidth=0.3)
                if s.get("values"):
                    ax.bar_label(b, fmt=s.get("value_format", "%g"), fontsize=6.5, padding=1.5)
            elif k == "line":
                ax.plot(x, v, label=name, color=c, lw=1.2, marker=MARK[j % 6] if len(x) <= 25 else None, ms=3,
                        ls=["-", "--", "-.", ":"][j % 4])
            elif k == "scatter":
                ax.scatter(x, v, label=name, color=c, s=10, marker=MARK[j % 6])
            else:
                sys.exit("Unknown figure kind: " + k)
        if k == "bar":
            ax.set_xticks(range(len(x)), x)
        if k == "barh":
            ax.set_yticks(range(len(x)), x)
            ax.invert_yaxis()
        if s.get("values") and k in ("bar", "barh") and "ylim" not in s and "xlim" not in s:
            ax.margins(**{"y" if k == "bar" else "x": 0.14})
        ax.grid(axis="x" if k == "barh" else "y", lw=0.3, color="#cccccc")
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
        if len(ser) > 1:
            ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=min(3, len(ser)))
    if k != "flow":
        ax.set_xlabel(s.get("xlabel", ""))
        ax.set_ylabel(s.get("ylabel", ""))
        if "ylim" in s:
            ax.set_ylim(s["ylim"])
        if "xlim" in s:
            ax.set_xlim(s["xlim"])
        for _ in range(2):  # the first pass changes the ticks, the second fits them
            fig.canvas.draw()
            fig.tight_layout(pad=0.6)
        fig.canvas.draw()
        box = fig.bbox
        (xa, xb), (ya, yb) = sorted(ax.get_xlim()), sorted(ax.get_ylim())
        shown = [t for v, t in zip(ax.get_xticks(), ax.get_xticklabels()) if xa <= v <= xb]
        shown += [t for v, t in zip(ax.get_yticks(), ax.get_yticklabels()) if ya <= v <= yb]
        for t in shown + [ax.xaxis.label, ax.yaxis.label]:
            b = t.get_window_extent()
            if t.get_text() and (b.x0 < 0 or b.y0 < 0 or b.x1 > box.x1 or b.y1 > box.y1):
                print("WARN: text runs off the figure, shorten it: %r" % t.get_text())
    base = os.path.splitext(a.out)[0]
    fig.savefig(base + ".png", dpi=300)
    fig.savefig(base + ".pdf")
    print("Wrote %s.png and .pdf" % base)


if __name__ == "__main__":
    main()
