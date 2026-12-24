#!/usr/bin/env python3
"""Find layout faults in a diagram by arithmetic: no browser, no network, standard library only.

Usage:
  python3 check_layout.py DRAFT_OR_BUILT.html

Reads the coordinates of the groups, nodes, edges and edge labels and prints
  - CONNECTIONS: every edge as "number from -> to" with its path, to compare with what the user asked for
  - FIX:   faults to repair (an edge through text or through a group it has nothing to do with,
           two edges of one node crossing, a label on a line or border, overlaps, clipping...),
           each with the coordinates it happens at
  - LOOK:  things that are often right; no need to repair them
Exit code 1 when there is anything to FIX. Text widths are estimates, so keep a few pixels spare.
"""
import html.parser, pathlib, re, sys, unicodedata

NODE_W, TILE, REACH = 132, 60, 16
VOID = {"img", "br", "meta", "link", "input", "hr"}
NUM = r"-?\d*\.?\d+"


# Advance widths of Geist 600 in 1/100 em; JetBrains Mono is 0.6 em throughout
GEIST = {c: w / 100 for w, chars in (
    (19, "'"), (22, ",."), (24, " !"), (27, "`i"), (28, "|"), (29, "I"), (30, "l"), (31, "():;j"), (37, "[]"),
    (38, '"'), (40, "{}"), (41, "r"), (42, "*-"), (43, "1ft"), (45, "^"), (48, "\\"), (51, "/"), (52, "~"),
    (54, "7"), (55, "#<=>s"), (56, "_"), (57, "+yz"), (58, "?TZacv"), (59, "Le"), (60, "Fhnou"), (61, "6EY"),
    (62, "9Jbdgpq"), (63, "kx"), (64, "2348"), (66, "$5PX"), (67, "KS"), (68, "&0"), (69, "BR"), (70, "U"),
    (71, "ADV"), (72, "CH"), (73, "G"), (75, "N"), (76, "OQ"), (82, "%"), (84, "w"), (89, "m"), (90, "M"),
    (94, "@"), (99, "W")) for c in chars}
MONO = {}


def width(text, size, font):
    return sum(size * (1 if unicodedata.east_asian_width(c) in "WF" else font.get(c, 0.6)) for c in text)


def wrap(text, size, font, room):
    """Estimated line widths of text wrapped at spaces."""
    lines = [""]
    for word in text.split():
        trial = (lines[-1] + " " + word).strip()
        if lines[-1] and width(trial, size, font) > room:
            lines.append(word)
        else:
            lines[-1] = trial
    return [width(x, size, font) for x in lines]


class Reader(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.groups, self.nodes, self.edges, self.labels = [], [], [], [], []
        self.canvas = None

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        cls = a.get("class", "").split()
        kind = item = None
        style = {k: float(v) for k, v in re.findall(rf"(left|top|width|height)\s*:\s*({NUM})px", a.get("style", ""))}
        inside = {k for _, k, _ in self.stack}
        if tag == "svg" and "edges" in cls:
            kind = "svg"
            box = [float(n) for n in re.findall(NUM, a.get("viewbox", ""))]
            if len(box) == 4:
                self.canvas = box[2], box[3]
        elif tag == "div" and "group" in cls and {"left", "top", "width", "height"} <= style.keys():
            kind, item = "group", {"text": "", "cls": cls, "icon": False,
                                   "parent": next((o for _, k, o in reversed(self.stack) if k == "group"), None),
                                   "box": (style["left"], style["top"], style["left"] + style["width"],
                                           style["top"] + style["height"])}
            self.groups.append(item)
        elif tag == "div" and "node" in cls and {"left", "top"} <= style.keys():
            kind, item = "node", {"name": "", "role": "", "x": style["left"], "y": style["top"],
                                  "w": style.get("width", NODE_W),
                                  "parent": next((o for _, k, o in reversed(self.stack) if k == "group"), None)}
            self.nodes.append(item)
        elif "g-label" in cls or "name" in cls or "role" in cls:
            kind = "g-label" if "g-label" in cls else "name" if "name" in cls else "role"
        elif tag == "img" and "g-label" in inside and self.groups:
            self.groups[-1]["icon"] = True
        elif tag == "path" and "svg" in inside and "defs" not in inside and a.get("d"):
            self.edges.append({"d": a["d"], "cls": cls})
        elif tag == "text" and "svg" in inside:
            kind, item = "text", {"text": "", "x": float(a.get("x") or 0), "y": float(a.get("y") or 0),
                                  "anchor": a.get("text-anchor", "start")}
            self.labels.append(item)
        elif tag == "defs":
            kind = "defs"
        if tag not in VOID:
            self.stack.append((tag, kind, item))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        kinds = [k for _, k, _ in self.stack if k]
        if not kinds:
            return
        text = re.sub(r"\s+", " ", data)
        if kinds[-1] == "g-label" and self.groups:
            self.groups[-1]["text"] += text
        elif kinds[-1] in ("name", "role") and self.nodes:
            self.nodes[-1][kinds[-1]] += text
        elif kinds[-1] == "text":
            self.labels[-1]["text"] += text


def points(d):
    """Corner points of a path. Curves are taken as the straight line to their end."""
    out, x, y = [], 0.0, 0.0
    size = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7}
    for cmd, rest in re.findall(r"([A-Za-z])([^A-Za-z]*)", d):
        up, n = cmd.upper(), [float(v) for v in re.findall(NUM, rest)]
        if up not in size:
            continue
        for i in range(0, len(n) - size[up] + 1, size[up]):
            v, rel = n[i:i + size[up]], cmd.islower()
            if up == "H":
                x = v[0] + (x if rel else 0)
            elif up == "V":
                y = v[0] + (y if rel else 0)
            else:
                x, y = v[-2] + (x if rel else 0), v[-1] + (y if rel else 0)
            out.append((x, y))
    return out


def hits(seg, box, pad=0.0):
    """Does the segment enter the box (grown by pad)?"""
    (x1, y1), (x2, y2) = seg
    l, t, r, b = box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad
    lo, hi = 0.0, 1.0
    for p, d, a, z in ((x1, x2 - x1, l, r), (y1, y2 - y1, t, b)):
        if abs(d) < 1e-9:
            if not a < p < z:
                return False
        else:
            u, v = sorted(((a - p) / d, (z - p) / d))
            lo, hi = max(lo, u), min(hi, v)
    return hi - lo > 1e-9


def cross(s, t):
    """('cross', point), ('overlap', point) along a stretch, or None."""
    (ax, ay), (bx, by) = s
    (cx, cy), (dx, dy) = t
    rx, ry, qx, qy = bx - ax, by - ay, dx - cx, dy - cy
    den = rx * qy - ry * qx
    if abs(den) < 1e-6:
        if abs((cx - ax) * ry - (cy - ay) * rx) > 1.5 * max(abs(rx) + abs(ry), 1):
            return None
        i = 0 if abs(rx) >= abs(ry) else 1
        start = max(min(s[0][i], s[1][i]), min(t[0][i], t[1][i]))
        if min(max(s[0][i], s[1][i]), max(t[0][i], t[1][i])) - start <= 6:
            return None
        return "overlap", ((start, ay) if i == 0 else (ax, start))
    u = ((cx - ax) * qy - (cy - ay) * qx) / den
    v = ((cx - ax) * ry - (cy - ay) * rx) / den
    if -1e-6 <= u <= 1 + 1e-6 and -1e-6 <= v <= 1 + 1e-6:
        return "cross", (ax + u * rx, ay + u * ry)
    return None


def beside(s, t):
    """Gap between two parallel straight segments that run side by side for more than 40px, or None."""
    for i in (0, 1):
        j = 1 - i
        if abs(s[0][j] - s[1][j]) < 1 and abs(t[0][j] - t[1][j]) < 1:
            run = min(max(s[0][i], s[1][i]), max(t[0][i], t[1][i])) - max(min(s[0][i], s[1][i]), min(t[0][i], t[1][i]))
            if run > 40:
                return abs(s[0][j] - t[0][j])
    return None


def at(box):
    return f"(x {box[0]:.0f}-{box[2]:.0f}, y {box[1]:.0f}-{box[3]:.0f})"


def meet(a, b, gap=0.0):
    return a[0] < b[2] + gap and b[0] < a[2] + gap and a[1] < b[3] + gap and b[1] < a[3] + gap


def within(p, box):
    return box[0] <= p[0] <= box[2] and box[1] <= p[1] <= box[3]


def holds(outer, inner):
    return outer[0] <= inner[0] and outer[1] <= inner[1] and outer[2] >= inner[2] and outer[3] >= inner[3]


def dist(p, box):
    return max(box[0] - p[0], p[0] - box[2], 0) + max(box[1] - p[1], p[1] - box[3], 0)


def rim(p, box):
    """Distance from a point to the border of a box."""
    return min(p[0] - box[0], box[2] - p[0], p[1] - box[1], box[3] - p[1]) if within(p, box) else dist(p, box)


def check(source):
    r = Reader()
    r.feed(re.sub(r"(;base64,)[A-Za-z0-9+/=]+", r"\1", source))
    fix, look = [], []
    if not r.nodes:
        return [], ["no .node elements with left/top found: is this a diagram made from assets/template.html?"], []

    # every left/top is measured from the canvas; inside another group the browser adds the two up
    for o in r.groups + r.nodes:
        if o["parent"]:
            what = f"group {o['text'].strip()!r}" if "box" in o else f"node {o['name'].strip()}"
            fix.append(f"{what}: its <div> is written inside the <div> of group {o['parent']['text'].strip()!r}, so the "
                       "browser shifts it. Close every group's </div> right after its g-label and keep the coordinates")

    for n in r.nodes:
        n["name"], n["role"] = n["name"].strip(), n["role"].strip()
        cx, y = n["x"] + n["w"] / 2, n["y"]
        lines = wrap(n["name"], 13, GEIST, n["w"] - 8)
        wide = max(lines + [width(n["role"], 9.5, MONO)]) + 8
        n["tile"] = (cx - TILE / 2, y, cx + TILE / 2, y + TILE)
        n["words"] = (cx - wide / 2, y + 66, cx + wide / 2, y + 66 + 18 * len(lines) + (15 if n["role"] else 0))
        n["box"] = (min(n["tile"][0], n["words"][0]), y, max(n["tile"][2], n["words"][2]), n["words"][3])
        n["id"] = n["name"] + (f" ({n['role']})" if [m["name"].strip() for m in r.nodes].count(n["name"]) > 1 else "")
    for g in r.groups:
        g["id"] = g["text"].strip() or "unnamed group"
        x, y = g["box"][0] + 12, g["box"][1] + 12
        g["label"] = (x, y, x + ((29 if {"azure", "gcp"} & set(g["cls"]) else 22) if g["icon"] else 1) + width(g["id"], 12, GEIST), y + 18)
    for t in r.labels:
        t["id"] = t["text"].strip()
        w = width(t["id"], 10.5, MONO)
        x = t["x"] - (w / 2 if t["anchor"] == "middle" else w if t["anchor"] == "end" else 0)
        t["box"] = (x, t["y"] - 9, x + w, t["y"] + 2)
    r.labels = [t for t in r.labels if t["id"]]

    def owner(p):
        def away(n):
            foot = max(n["words"][3], n["y"] + 100) + 6     # where geometry.md lets a downward edge start
            return min(dist(p, n["tile"]), dist(p, (*n["words"][:3], foot)))
        near = min(r.nodes, key=away)
        if away(near) <= REACH:
            return near
        near = min(r.groups, key=lambda g: rim(p, g["box"]), default=None)
        return near if near and rim(p, near["box"]) <= REACH else None

    edges = []
    for e in r.edges:
        e["pts"] = points(e["d"])
        e["segs"] = [s for s in zip(e["pts"], e["pts"][1:]) if s[0] != s[1]]
        if not e["segs"]:
            continue
        e["a"], e["b"] = owner(e["pts"][0]), owner(e["pts"][-1])
        e["id"] = f"e{len(edges) + 1} {e['a']['id'] if e['a'] else '?'} -> {e['b']['id'] if e['b'] else '?'}"
        for end, p in (("start", e["pts"][0]), ("end", e["pts"][-1])):
            if not owner(p):
                fix.append(f"edge {e['id']}: its {end} ({p[0]:g}, {p[1]:g}) touches no node or group")
        for end, o, (tip, back) in (("start", e["a"], e["segs"][0]), ("end", e["b"], e["segs"][-1][::-1])):
            if o and "tile" in o:
                size = max(abs(tip[0] - back[0]), abs(tip[1] - back[1]))
                ahead = tip[0] + (tip[0] - back[0]) / size * 30, tip[1] + (tip[1] - back[1]) / size * 30
                if not (hits((tip, ahead), o["tile"]) or hits((tip, ahead), o["words"])):
                    fix.append(f"edge {e['id']}: its {end} ({tip[0]:g}, {tip[1]:g}) runs past {o['id']} instead of pointing "
                               f"at it; make the {'first' if end == 'start' else 'last'} stretch vertical at x {o['tile'][0]:.0f}-{o['tile'][2]:.0f}, or "
                               f"horizontal at y {o['tile'][1]:.0f}-{o['tile'][3]:.0f}")
        edges.append(e)

    # a label belongs to the closest edge
    for t in r.labels:
        c = (t["box"][0] + t["box"][2]) / 2, (t["box"][1] + t["box"][3]) / 2
        def gap(e):
            return min(dist(c, (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])))
                       for a, b in e["segs"])
        t["edge"] = min(edges, key=gap, default=None)
        if t["edge"] and min(dist((min(max(c[0], t["box"][0]), t["box"][2]), c[1]),
                                  (min(a[0], b[0]) - (c[0] - t["box"][0]), min(a[1], b[1]),
                                   max(a[0], b[0]) + (c[0] - t["box"][0]), max(a[1], b[1])))
                             for a, b in t["edge"]["segs"]) > 24:
            fix.append(f"label {t['id']!r} {at(t['box'])}: is far from every edge; put it right beside the line it names")

    for e in edges:
        (x1, y1), (x2, y2) = e["pts"][0], e["pts"][-1]
        direct = abs(x2 - x1) + abs(y2 - y1)
        extra = sum(abs(b[0] - a[0]) + abs(b[1] - a[1]) for a, b in e["segs"]) - direct
        if extra > 300 and extra > 0.3 * direct:
            look.append(f"edge {e['id']}: takes a detour of {extra:.0f}px; another side of either node may be shorter")
        for n in r.nodes:
            if any(hits(s, n["tile"], -1) for s in e["segs"]):
                fix.append(f"edge {e['id']}: runs through the icon of {n['id']} {at(n['tile'])}")
            elif any(hits(s, n["words"], -2) for s in e["segs"]):
                fix.append(f"edge {e['id']}: runs through the text under {n['id']} {at(n['words'])}")
            elif any(abs(a[1] - b[1]) < 1 and -2 <= a[1] - n["words"][3] < 12 and
                     min(max(a[0], b[0]), n["words"][2]) - max(min(a[0], b[0]), n["words"][0]) > 16 for a, b in e["segs"]):
                fix.append(f"edge {e['id']}: runs just under the text of {n['id']} and looks like an underline; "
                           "leave the node vertically, or use a side of its tile")
        for g in r.groups:
            if any(hits(s, g["label"], 2) for s in e["segs"]):
                fix.append(f"edge {e['id']}: runs through the group label {g['id']!r} {at(g['label'])}")
            ends = [e["pts"][0], e["pts"][-1]]
            if e["a"] is g or e["b"] is g or any(within(p, g["box"]) for p in ends):
                continue
            if any(o and "box" in o and holds(g["box"], o["box"]) for o in (e["a"], e["b"])):
                continue
            if any(hits(s, g["box"], -1) for s in e["segs"]):
                fix.append(f"edge {e['id']}: passes through group {g['id']!r} {at(g['box'])}, where it neither starts nor ends; "
                           "route it around")
        for a, b in e["segs"]:
            for g in r.groups:
                x1, y1, x2, y2 = g["box"]
                along = (abs(a[0] - b[0]) < 1 and min(abs(a[0] - x1), abs(a[0] - x2)) < 10 and
                         min(max(a[1], b[1]), y2) - max(min(a[1], b[1]), y1) > 40) or \
                        (abs(a[1] - b[1]) < 1 and min(abs(a[1] - y1), abs(a[1] - y2)) < 10 and
                         min(max(a[0], b[0]), x2) - max(min(a[0], b[0]), x1) > 40)
                if along:
                    fix.append(f"edge {e['id']}: runs along the border of group {g['id']!r}, under 10px away")
    for i, e in enumerate(edges):
        for f in edges[i + 1:]:
            kinds = dict(filter(None, (cross(s, t) for s in e["segs"] for t in f["segs"])))
            spot = {k: f"at ({p[0]:.0f}, {p[1]:.0f})" for k, p in kinds.items()}
            shared = [o for o in (e["a"], e["b"]) if o and (o is f["a"] or o is f["b"])]
            if "overlap" in kinds:
                fix.append(f"edges {e['id']} and {f['id']}: lie on top of each other {spot['overlap']}")
            elif any(0 < (beside(s, t) or 0) < 10 for s in e["segs"] for t in f["segs"]):
                fix.append(f"edges {e['id']} and {f['id']}: run side by side under 10px apart; keep 16px")
            if "cross" in kinds and shared and "overlap" not in kinds:
                fix.append(f"edges {e['id']} and {f['id']}: cross {spot['cross']} although both touch {shared[0]['id']}; "
                           "swap their ports or the order in which they turn")
            elif "cross" in kinds and "overlap" not in kinds:
                look.append(f"edges {e['id']} and {f['id']}: cross {spot['cross']}")
    for i, t in enumerate(r.labels):
        for e in edges:
            if any(hits(s, t["box"], -1) for s in e["segs"]):
                fix.append(f"label {t['id']!r} {at(t['box'])}: sits on the edge {e['id']}")
        for g in r.groups:
            if meet(t["box"], g["box"]) and not holds(g["box"], t["box"]):
                fix.append(f"label {t['id']!r} {at(t['box'])}: sits on the border of group {g['id']!r} {at(g['box'])}")
            if meet(t["box"], g["label"]):
                fix.append(f"label {t['id']!r}: overlaps the group label {g['id']!r}")
        for n in r.nodes:
            if meet(t["box"], n["tile"]) or meet(t["box"], n["words"]):
                fix.append(f"label {t['id']!r}: overlaps {n['id']}")
        for u in r.labels[i + 1:]:
            if meet(t["box"], u["box"]):
                fix.append(f"labels {t['id']!r} and {u['id']!r}: overlap")
    for i, n in enumerate(r.nodes):
        for m in r.nodes[i + 1:]:
            if meet(n["box"], m["box"]):
                fix.append(f"nodes {n['id']} {at(n['box'])} and {m['id']} {at(m['box'])}: overlap")
        for g in r.groups:
            inner = (g["box"][0] + 4, g["box"][1] + 4, g["box"][2] - 4, g["box"][3] - 4)
            if meet(n["box"], g["box"], 4) and not holds(inner, n["box"]):
                fix.append(f"node {n['id']} {at(n['box'])}: touches the border of group {g['id']!r} {at(g['box'])}")
            if meet(n["box"], g["label"]):
                fix.append(f"node {n['id']}: overlaps the group label {g['id']!r}")
        if not any(n is o for e in edges for o in (e["a"], e["b"])):
            look.append(f"node {n['id']}: no edge reaches it")
    for i, g in enumerate(r.groups):
        for h in r.groups[i + 1:]:
            if meet(g["box"], h["box"]) and not holds(g["box"], h["box"]) and not holds(h["box"], g["box"]):
                fix.append(f"groups {g['id']!r} and {h['id']!r}: overlap without one holding the other")
        if g["label"][2] > g["box"][2] - 8:
            fix.append(f"group {g['id']!r}: its label reaches the right border; widen the group by "
                       f"{g['label'][2] - g['box'][2] + 12:.0f}px")
        if not any(holds(g["box"], o["box"]) for o in r.nodes + r.groups if o is not g):
            fix.append(f"group {g['id']!r}: is empty; put in it what runs there, or remove it")
    if r.canvas:
        full = (0, 0, *r.canvas)
        for what, o in [("node", n) for n in r.nodes] + [("group", g) for g in r.groups] + [("label", t) for t in r.labels]:
            if not holds(full, o["box"]):
                fix.append(f"{what} {o['id']}: is cut off at the canvas edge")
        for e in edges:
            if not all(within(p, full) for p in e["pts"]):
                fix.append(f"edge {e['id']}: leaves the canvas")

    names = []
    for e in edges:
        text = ", ".join(t["id"] for t in r.labels if t["edge"] is e)
        names.append(e["id"] + (f"  [{text}]" if text else "") + ("  (dashed)" if "dash" in e["cls"] else "") + f"  d=\"{e['d']}\"")
    return list(dict.fromkeys(fix)), list(dict.fromkeys(look)), names


def main():
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        print(__doc__); sys.exit(1)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")   # Windows consoles and pipes default to a legacy code page
    fix, look, names = check(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    print(f"CONNECTIONS ({len(names)}): is every one the user asked for here, and nothing else?")
    print("\n".join("  " + x for x in names))
    for title, items in (("FIX", fix), ("LOOK, no repair needed", look)):
        if items:
            print(f"{title} ({len(items)}):")
            print("\n".join("  " + x for x in items))
    if not fix:
        print("OK: no layout faults found")
    sys.exit(1 if fix else 0)


if __name__ == "__main__":
    main()
