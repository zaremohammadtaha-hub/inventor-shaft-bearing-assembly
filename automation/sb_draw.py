# -*- coding: utf-8 -*-
"""Shared drawing helpers for Shaft-Bearing Assembly (SBA) drawings."""
import os, sys, time, json, math, traceback
from xml.sax.saxutils import escape as _xml_escape

sys.path.insert(0, r"<WORKSPACE>\scripts\shaft_bearing")
from sb_common import *
import inv_fast_draw as fd
import inv_drawing_kit as kit
import pymupdf

OUT_DRAW = DRAW


def bind(a):
    fd.bind(a)


def make_sheet(title, partno, desc, author="Taha", size="A3", rev="A", checked="", approved=""):
    d, s = fd.new_sheet(title, partno, desc, rev=rev, author=author)
    try:
        ps = d.PropertySets.Item("Design Tracking Properties")
        for k, v in [("Designer", author), ("Company", "Shaft-Bearing Assembly SBA-100"), ("Project", "SBA-100"),
                     ("Checked By", checked), ("Approved By", approved), ("Keywords", "Shaft; Bearing; ISO GPS; First Angle")]:
            try:
                ps.Item(k).Value = v
            except Exception:
                pass
    except Exception:
        pass
    try:
        if size == "A2":
            s.Size = C.kA2DrawingSheetSize
        elif size == "A3":
            s.Size = C.kA3DrawingSheetSize
    except Exception as e:
        print("  sheet size warn", str(e)[:80])
    try:
        s.Name = title[:28]
    except Exception:
        pass
    return d, s


def gn(s, x, y, text, size=0.26):
    txt = f"<StyleOverride FontSize='{size}'>{_xml_escape(str(text))}</StyleOverride>"
    try:
        s.DrawingNotes.GeneralNotes.AddFitted(fd.p2(x, y), txt)
    except Exception as e:
        print("  gn warn", str(e)[:80], str(text)[:40])


def objcol(pts):
    col = fd.app.TransientObjects.CreateObjectCollection()
    for p in pts:
        col.Add(fd.p2(*p))
    return col


def leader(s, pts, text, size=0.25):
    """Leader note in Inventor point order: pts = [text_anchor(right end of text), elbow..., arrow_tip] (sheet cm).
    The text is right-aligned ending at pts[0]; the arrow head is drawn at the last point."""
    txt = f"<StyleOverride FontSize='{size}'>{_xml_escape(str(text))}</StyleOverride>"
    try:
        return s.DrawingNotes.LeaderNotes.Add(objcol(pts), txt)
    except Exception as e:
        print("  leader warn", str(e)[:120], str(text)[:50])
        return None


def leader_text(s, text_right, arrow, text, size=0.25, elbow=None):
    """Convenience: leader note whose text ends at text_right (x,y) and arrow points to arrow (x,y)."""
    pts = [tuple(text_right)]
    if elbow is not None:
        pts.append(tuple(elbow))
    pts.append(tuple(arrow))
    return leader(s, pts, text, size)


def fcf(s, anchor, arrow, rows, elbow=None):
    """Feature control frame. anchor (x,y) = right edge of frame (leader starts there); arrow = arrow tip.
    rows = list of (GeometricCharacteristicEnum, tolerance, lower, d1, d2, d3)."""
    pts = [tuple(anchor)]
    if elbow is not None:
        pts.append(tuple(elbow))
    pts.append(tuple(arrow))
    try:
        rws = s.FeatureControlFrames.CreateFeatureControlFrameRows()
        for r in rows:
            r = list(r) + [""] * (6 - len(r))
            rws.Add(r[0], str(r[1]), str(r[2]), str(r[3]), str(r[4]), str(r[5]))
        fr = s.FeatureControlFrames.Add(objcol(pts), rws)
        return fr
    except Exception as e:
        print("  fcf warn", str(e)[:160])
        return None


def surftex(s, pts, value):
    """Surface texture symbol (ISO finish). pts = [symbol anchor (on surface), leader elbow..., tail end]."""
    try:
        return s.SurfaceTextureSymbols.Add(objcol(pts), 76801, False, False, False, value)
    except Exception as e:
        print("  surftex warn", str(e)[:160])
        return None


def sheet_lines(s, segs, weight=None):
    """Draw plain sketch lines on the sheet (for custom datum tags / boxes). segs = [((x0,y0),(x1,y1)), ...]."""
    try:
        sk = s.Sketches.Add()
        sk.Edit()
        for (a, b) in segs:
            p1 = fd.app.TransientGeometry.CreatePoint2d(float(a[0]), float(a[1]))
            p2 = fd.app.TransientGeometry.CreatePoint2d(float(b[0]), float(b[1]))
            sk.SketchLines.AddByTwoPoints(p1, p2)
        sk.ExitEdit()
        return sk
    except Exception as e:
        print("  sheet_lines warn", str(e)[:120])
        try:
            sk.ExitEdit()
        except Exception:
            pass
        return None


def datum_tag_xy(s, ax, ay, tag_xy, letter, box=0.42):
    """Datum feature indicator at sheet point (ax, ay) -> leader to a boxed letter centred at tag_xy."""
    try:
        tx, ty = tag_xy
        dx, dy = tx - ax, ty - ay
        L = math.hypot(dx, dy) or 1.0
        ux, uy = dx / L, dy / L
        px, py = -uy, ux
        h = 0.30
        w = 0.09
        tip = (ax, ay)
        b1 = (ax + ux * h + px * w, ay + uy * h + py * w)
        b2 = (ax + ux * h - px * w, ay + uy * h - py * w)
        segs = [((ax, ay), b1), (b1, b2), (b2, (ax, ay)), (b1, b2)]
        bx0, by0 = tx - box / 2.0, ty - box / 2.0
        # leader from triangle base toward box edge (stop at box boundary)
        ex = tx - ux * (box * 0.72 if abs(ux) > abs(uy) else box * 0.55)
        ey = ty - uy * (box * 0.55 if abs(uy) >= abs(ux) else box * 0.72)
        segs.append(((ax + ux * h, ay + uy * h), (ex, ey)))
        segs += [((bx0, by0), (bx0 + box, by0)), ((bx0 + box, by0), (bx0 + box, by0 + box)),
                 ((bx0 + box, by0 + box), (bx0, by0 + box)), ((bx0, by0 + box), (bx0, by0))]
        sheet_lines(s, segs)
        gn(s, tx - 0.13, ty + 0.125, letter, 0.32)
        return True
    except Exception as e:
        print("  datum warn", str(e)[:120])
        return False


def datum_tag(s, V, model_pt, tag_xy, letter, box=0.42):
    """Datum feature indicator on a model point of view V -> boxed letter at tag_xy."""
    ax, ay = fd.mp(V, *model_pt)
    return datum_tag_xy(s, ax, ay, tag_xy, letter, box)


def table(s, x, y, title, headers, rows, widths=None, size=0.21, lh=0.36):
    if widths is None:
        widths = [max(len(str(h)), *(len(str(r[i])) for r in rows)) for i, h in enumerate(headers)]

    def fmt(vals):
        out = []
        for i, v in enumerate(vals):
            t = str(v)
            out.append(t.ljust(widths[i]) if i == len(vals) - 1 else t[:widths[i]].ljust(widths[i]))
        return " | ".join(out)
    yy = y
    if title:
        gn(s, x, yy, title, size + 0.03); yy -= lh * 1.05
    gn(s, x, yy, fmt(headers), size); yy -= lh * 0.55
    gn(s, x, yy, "-" * 110, size * 0.9); yy -= lh * 0.55
    for r in rows:
        gn(s, x, yy, fmt(r), size); yy -= lh
    return yy


def grid_table(s, x, y, title, headers, rows, col_w, size=0.18, lh=0.4, title_size=None, rule_chars=150):
    yy = y
    if title:
        gn(s, x, yy, title, title_size or (size + 0.05)); yy -= lh * 1.1
    xx = x
    for h, w in zip(headers, col_w):
        gn(s, xx, yy, str(h)[:max(4, int(w / 0.16))], size + 0.005); xx += w
    yy -= lh * 0.55
    gn(s, x, yy, "-" * rule_chars, size * 0.95); yy -= lh * 0.55
    for r in rows:
        xx = x
        for val, w in zip(r, col_w):
            txt = str(val)
            lim = max(4, int(w / 0.155))
            if len(txt) > lim:
                txt = txt[:lim - 1] + "."
            gn(s, xx, yy, txt, size); xx += w
        yy -= lh
    return yy


def add_section(s, parent, pos, sheet_line, scale, style=None, name="A"):
    """Part views: section line in sheet coords."""
    style = fd.HLR if style is None else style
    sk = parent.Sketches.Add()
    sk.SketchLines.AddByTwoPoints(fd.p2(*sheet_line[0]), fd.p2(*sheet_line[1]))
    v = s.DrawingViews.AddSectionView(parent, sk, fd.p2(*pos), style, scale, True, name, False, True, None)
    time.sleep(0.8)
    return v


def add_section_edit(s, parent, pos, local_line, scale, style=None, name="A"):
    """Assembly views: section line sketch in edit mode with local coords relative to view centre."""
    style = fd.HLR if style is None else style
    tg = fd.app.TransientGeometry
    sk = parent.Sketches.Add()
    sk.Edit()
    sk.SketchLines.AddByTwoPoints(tg.CreatePoint2d(*local_line[0]), tg.CreatePoint2d(*local_line[1]))
    sk.ExitEdit()
    v = s.DrawingViews.AddSectionView(parent, sk, fd.p2(*pos), style, scale, True, name, False, True, None)
    try:
        v.ShowLabel = False
    except Exception:
        pass
    try:
        v.Position = fd.p2(*pos)
    except Exception:
        pass
    time.sleep(0.8)
    return v


def export_one(d, name, subdir=None):
    out_dir = os.path.join(OUT_DRAW, subdir) if subdir else OUT_DRAW
    os.makedirs(out_dir, exist_ok=True)
    files = fd.export_sheet(d, out_dir, name, manifest=False)
    try:
        if fd._MANIFEST["dims"]:
            fd.save_manifest(os.path.join(out_dir, name + ".dims.json"))
    except Exception as e:
        print("  manifest warn", str(e)[:80])
    return files


def try_dim(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except Exception as e:
        print("  DIM SKIP", args[1] if len(args) > 1 else "", str(e)[:110])
        return None
