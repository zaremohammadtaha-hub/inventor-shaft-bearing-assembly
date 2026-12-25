# -*- coding: utf-8 -*-
"""SBA-001 Base Plate manufacturing drawing (A3, 1:1, ISO GPS, first angle)."""
import sys, os, traceback, time
sys.path.insert(0, r"<WORKSPACE>\scripts\shaft_bearing")
from sb_common import *
import sb_draw as sd
from sb_draw import fd, gn, leader, leader_text, fcf, surftex, datum_tag, grid_table, try_dim

sd.bind(app)
close_all(app, skip_save=True)
NAME = "SBA-001_Base_Plate_A3"
VIEWS = {}
fd.reset_manifest(NAME, "Base Plate")

try:
    doc = open_doc(app, P_PLATE, True)
    doc.Activate()
    iso_view(app, (1.0, -1.0, 0.7), up=(0, 0, 1)); doc.Save()
    d, s = sd.make_sheet("Base Plate SBA-001", "SBA-001", "Base Plate 220x160x12 - S235JR - ISO GPS", author="Taha", rev="A")
    gn(s, 2.2, 28.2, "BASE PLATE  -  SBA-001", 0.46)
    gn(s, 2.2, 27.68, "MATERIAL: S235JR (EN 10025-2)  |  MASS 3.175 kg  |  ISO GPS / ISO 128 / ISO 5457  |  FIRST ANGLE PROJECTION  |  UNITS: mm", 0.235)

    VF = fd.add_view(s, doc, 14.0, 18.0, 1.0, C.kDefaultViewOrientation, fd.HLR)      # plan XY: X right, Y up
    VB = fd.add_view(s, doc, 14.0, 6.4, 1.0, C.kBottomViewOrientation, fd.HLR)       # side XZ: X right, Z up
    ISO = fd.add_iso(s, doc, 35.3, 24.4, 0.40, cam=(1.0, -1.0, 0.7), style=fd.SH, set_camera=False)
    VIEWS = {"VF": VF, "VB": VB, "ISO": ISO}
    print("views: VF %.2fx%.2f VB %.2fx%.2f ISO %.2fx%.2f" % (VF.Width, VF.Height, VB.Width, VB.Height, ISO.Width, ISO.Height))

    def P(x, y):
        return fd.mp(VF, x, y, 0.0)

    def Q(y, z):
        return fd.mp(VB, 0.0, y, z)

    # ---------------- curves
    x_left = P(-110, -60)[0]; x_right = P(110, 0)[0]; x_back = P(-102, 0)[0]
    y_bot = P(0, -80)[1]; y_top = P(0, 80)[1]
    l_left = fd.vline(VF, x_left, y=P(-110, -55)[1])
    l_right = fd.vline(VF, x_right, y=P(110, -55)[1])
    l_bot = fd.hline(VF, y_bot, x=P(-55, -80)[0])
    l_top = fd.hline(VF, y_top, x=P(-55, 80)[0])
    l_back = fd.vline(VF, x_back, y=P(-102, 0)[1])

    holes = {}
    for (hx, hy, dia, tag) in [(-80, -47.5, 11, "A1"), (-80, 47.5, 11, "A2"), (80, -47.5, 11, "A3"), (80, 47.5, 11, "A4"),
                               (-35, -68, 9, "B1"), (-35, 68, 9, "B2"), (35, -68, 9, "B3"), (35, 68, 9, "B4")]:
        holes[tag] = fd.circle(VF, P(hx, hy)[0], P(hx, hy)[1], r=dia / 20.0)
    for tag, c in holes.items():
        fd.crmark(s, c)

    # ---------------- horizontal dimensions (below plan)
    y_row1 = 9.30; y_row2 = 8.70; y_row3 = 8.05
    try_dim(fd.dim_lin, s, "30_L_to_M10A", ((P(-110, 0)[0] + P(-80, 0)[0]) / 2.0 - 0.6, y_row1),
            fd.gi(s, l_left), fd.center(s, holes["A1"]), C.kHorizontalDimensionType, expect=30.0)
    try_dim(fd.dim_lin, s, "160_M10_pitchX", (14.0, y_row1),
            fd.center(s, holes["A1"]), fd.center(s, holes["A3"]), C.kHorizontalDimensionType, expect=160.0)
    try_dim(fd.dim_lin, s, "220_overall", (14.0 - 3.2, y_row2),
            fd.gi(s, l_left), fd.gi(s, l_right), C.kHorizontalDimensionType, expect=220.0)
    try_dim(fd.dim_lin, s, "75_L_to_M8", ((P(-110, 0)[0] + P(-35, 0)[0]) / 2.0 - 0.6, y_row3),
            fd.gi(s, l_left), fd.center(s, holes["B1"]), C.kHorizontalDimensionType, expect=75.0)
    try_dim(fd.dim_lin, s, "70_M8_pitchX", (14.0, y_row3),
            fd.center(s, holes["B1"]), fd.center(s, holes["B3"]), C.kHorizontalDimensionType, expect=70.0)

    # ---------------- vertical dimensions (left of plan)
    x_col1 = 1.50; x_col2 = 2.25
    try_dim(fd.dim_lin, s, "32.5_bot_to_M10", (x_col1, (y_bot + P(0, -47.5)[1]) / 2.0),
            fd.gi(s, l_bot), fd.center(s, holes["A1"]), C.kVerticalDimensionType, expect=32.5)
    try_dim(fd.dim_lin, s, "95_M10_pitchY", (x_col1, P(0, 0)[1]),
            fd.center(s, holes["A1"]), fd.center(s, holes["A2"]), C.kVerticalDimensionType, expect=95.0)
    try_dim(fd.dim_lin, s, "12_bot_to_M8", (x_col2, (y_bot + P(0, -68)[1]) / 2.0),
            fd.gi(s, l_bot), fd.center(s, holes["B1"]), C.kVerticalDimensionType, expect=12.0)
    try_dim(fd.dim_lin, s, "136_M8_pitchY", (x_col2, P(0, 0)[1]),
            fd.center(s, holes["B1"]), fd.center(s, holes["B2"]), C.kVerticalDimensionType, expect=136.0)

    # ---------------- overall width 160 (right of plan)
    try_dim(fd.dim_lin, s, "160_overall", (25.75, P(0, 0)[1]),
            fd.gi(s, l_bot), fd.gi(s, l_top), C.kVerticalDimensionType, expect=160.0)

    # ---------------- notch: 8 deep, 64 wide, R8 corners
    notch_top_y = P(0, 32)[1]; notch_bot_y = P(0, -32)[1]
    try_dim(fd.dim_lin, s, "8_notch_depth", ((x_left + x_back) / 2.0 - 0.35, 26.55),
            fd.gi(s, l_left), fd.gi(s, l_back), C.kHorizontalDimensionType, expect=8.0)
    arc_t = fd.arc(VF, P(-110, 24)[0], P(-110, 24)[1], r=0.8, angle=45.0)
    arc_b = fd.arc(VF, P(-110, -24)[0], P(-110, -24)[1], r=0.8, angle=-45.0)
    try:
        i_top = fd.endpoint(s, arc_t, P(-110, 32)); i_bot = fd.endpoint(s, arc_b, P(-110, -32))
        try_dim(fd.dim_lin, s, "64_notch_width", (x_left + 0.42, (notch_top_y + notch_bot_y) / 2.0),
                i_top, i_bot, C.kVerticalDimensionType, expect=64.0)
    except Exception as e:
        print("notch 64 ERR", str(e)[:140])
    try_dim(fd.dim_rad, s, "R8", (x_left + 1.55, notch_top_y - 1.15), arc_t, expect=8.0)

    # ---------------- thickness 12 on side elevation VB
    o = Q(0, 0); zt = Q(0, 12)
    lb = fd.hline(VB, o[1], x=o[0] + 2.0)
    lt = fd.hline(VB, zt[1], x=o[0] + 2.0)
    try_dim(fd.dim_lin, s, "12_thickness", (25.75, (o[1] + zt[1]) / 2.0),
            fd.gi(s, lt), fd.gi(s, lb), C.kVerticalDimensionType, expect=12.0)
    gn(s, 3.0, 5.35, "SIDE ELEVATION (XZ)  1:1", 0.24)

    # ---------------- hole callouts (text right-anchored, arrow at hole)
    a2 = P(-80, 47.5); b2 = P(35, 68); a4 = P(80, 47.5)
    leader_text(s, (13.9, 27.12), (a2[0] + 0.39, a2[1] + 0.39),
                "4x Ø11 THRU, CBORE Ø18 x 7 DEEP FROM UNDERSIDE (DATUM A)", 0.215, elbow=(9.0, 27.12))
    leader_text(s, (17.55, 26.62), (b2[0] - 0.18, b2[1] + 0.24), "4x Ø9 THRU", 0.215, elbow=(18.25, 26.62))
    # surface texture on datum A face
    surftex(s, [(4.2, o[1]), (3.75, 5.25), (6.2, 5.25)], "Ra 3.2")
    # datum feature tags
    datum_tag(s, VB, (o[0], 0.0, 0.0), (14.0, 5.42), "A")
    datum_tag(s, VF, (60.0, -80.0, 0.0), (21.35, 11.0), "B")
    datum_tag(s, VF, (-110.0, 50.0, 0.0), (4.2, 23.82), "C")
    # geometric tolerances
    fcf(s, (18.2, 5.50), (17.5, o[1]), [(C.kFlatness, "0.10")])
    fcf(s, (21.3, 7.25), (17.1, zt[1]), [(C.kParallelism, "0.10", "", "A")], elbow=(20.5, 7.25))
    fcf(s, (25.55, 24.2), (a4[0] + 0.39, a4[1] + 0.39), [(C.kPosition, "Ø0.3", "", "A", "B", "C")], elbow=(24.25, 24.2))

    # ---------------- notes (right column)
    nx = 27.6; ny = 20.05
    gn(s, nx, ny, "NOTES", 0.30); ny -= 0.5
    notes = [
        "1. MATERIAL: S235JR (EN 10025-2). MASS 3.175 kg (INVENTOR MODEL).",
        "2. GENERAL TOLERANCES ISO 2768-mK; DATUM SYSTEM ISO 5459;",
        "   INDEPENDENCY PRINCIPLE ISO 8015; EDGES ISO 13715.",
        "3. SURFACE TEXTURE ISO 1302: Ra 3.2 µm GENERAL.",
        "4. BREAK SHARP EDGES 0.5 mm; DEBURR ALL HOLES. NO COATING.",
        "5. 4x Ø11 THRU WITH COUNTERBORE Ø18 x 7 DEEP FROM UNDERSIDE",
        "   (DATUM A SIDE) FOR ISO 4017 M10 BOLT HEAD; HEAD RECESSED",
        "   AND PLATE SITS FLAT ON DATUM A. COUNTERBORES ARE MACHINED",
        "   AFTER CUTTING (NOT IN CUT-PROFILE DXF).",
        "6. 4x Ø9 THRU FOR M8 HOLD-DOWN BOLTS (SUPPLIED SEPARATELY).",
        "7. NOTCH 64 x 8, R8 INNER CORNERS: PULLEY CLEARANCE CUT-OUT",
        "   AT PLATE LEFT END (SEE ASSEMBLY SBA-100).",
        "8. HOLE PATTERNS SYMMETRIC ABOUT PLATE CENTRE PLANES.",
        "9. DATUM A = UNDERSIDE (MOUNTING FACE); B = LONG SIDE FACE",
        "   Y=-80; C = SHORT SIDE FACE X=-110.",
    ]
    for t in notes:
        gn(s, nx, ny, t, 0.185); ny -= 0.405
    gn(s, 31.7, 21.25, "ISOMETRIC VIEW (SHADED)", 0.23)

    files = sd.export_one(d, NAME)
    print("EXPORTED", files)
except Exception:
    err = traceback.format_exc(); print(err)
    fd.fail_dump(DRAW, NAME, VIEWS, err)
finally:
    try:
        close_all(app, skip_save=True)
    except Exception:
        pass
print("PLATE DRAWING DONE")
