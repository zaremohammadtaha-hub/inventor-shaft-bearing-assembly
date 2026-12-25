# -*- coding: utf-8 -*-
"""SBA-002 Stepped Shaft manufacturing drawing (A3, ISO GPS, first angle)."""
import sys, os, traceback, time, math
sys.path.insert(0, r"<WORKSPACE>\scripts\shaft_bearing")
from sb_common import *
import sb_draw as sd
from sb_draw import fd, gn, leader, leader_text, fcf, surftex, datum_tag, datum_tag_xy, grid_table, try_dim

sd.bind(app)
close_all(app, skip_save=True)
NAME = "SBA-002_Shaft_A3"
VIEWS = {}
fd.reset_manifest(NAME, "Shaft")

try:
    doc = open_doc(app, P_SHAFT, True)
    doc.Activate()
    iso_view(app, (0.9, -1.0, 0.7), up=(0, 0, 1)); doc.Save()
    d, s = sd.make_sheet("Stepped Shaft SBA-002", "SBA-002", "Stepped shaft D20 x 280 - keyway 6x6x25 - DIN 471 groove - C45E+QT", author="Taha", rev="A")
    gn(s, 2.2, 28.2, "STEPPED SHAFT  -  SBA-002", 0.46)
    gn(s, 2.2, 27.68, "MATERIAL: C45E +QT (1.0503, EN 10083-2)  |  MASS 0.690 kg  |  ISO GPS / ISO 128 / ISO 5457  |  FIRST ANGLE PROJECTION  |  UNITS: mm", 0.235)

    # ---- views
    VF = fd.add_view(s, doc, 15.6, 24.9, 1.0, C.kFrontViewOrientation, fd.HLR)   # keyway side (+Z): X right, Y up, keyway visible
    VB = fd.add_view(s, doc, 15.6, 20.3, 1.0, C.kBottomViewOrientation, fd.HLR)  # side elevation XZ: X right, Z up
    fence_c = fd.mp(VB, -120.2, 0.0, 0.0)
    DV = s.DrawingViews.AddDetailView(VB, fd.p2(8.6, 14.3), fd.HLR, True, fd.p2(*fence_c), 2.40, None, 2.0, False, "A", True)
    try:
        DV.ShowLabel = False
        DV.ShowName = False
        DV.ShowScale = False
    except Exception as e:
        print("ShowLabel warn", str(e)[:80])
    time.sleep(1.0)
    VIEWS = {"VF": VF, "VB": VB, "DV": DV}
    print("views: VF %.2fx%.2f  VB %.2fx%.2f  DV pos=(%.2f,%.2f) %.2fx%.2f fence=%s" % (
        VF.Width, VF.Height, VB.Width, VB.Height, DV.Position.X, DV.Position.Y, DV.Width, DV.Height, fence_c))
    gn(s, 1.6, 26.55, "PLAN VIEW (ON +Z - KEYWAY SIDE)  1:1", 0.24)
    gn(s, 20.3, 18.78, "SIDE ELEVATION (XZ)  1:1", 0.24)

    # ============================ PLAN VIEW (VF) ============================
    def PP(x, y):
        return fd.mp(VF, x, y, 0.0)

    kw_bot = fd.hline(VF, PP(0, -3)[1], x=PP(-119, -3)[0])
    kw_top = fd.hline(VF, PP(0, 3)[1], x=PP(-119, 3)[0])
    # 6 N9 : keyway width (between the two straight keyway side lines)
    try_dim(fd.dim_lin, s, "6_keyway_width", (PP(-119, 0)[0] - 0.02, PP(0, 0)[1]), fd.gi(s, kw_top), fd.gi(s, kw_bot),
            C.kVerticalDimensionType, expect=6.0, override="6 N9")

    # ============================ SIDE ELEVATION (VB) ============================
    def P(x, z):
        return fd.mp(VB, x, 0.0, z)

    top_h = fd.hline(VB, P(60, 10)[1], x=P(60, 0)[0])
    bot_h = fd.hline(VB, P(60, -10)[1], x=P(60, 0)[0])
    pc_left_v = fd.pseudo(VB, P(-140, 0)[0], P(-140, 0)[1])
    pc_right_v = fd.pseudo(VB, P(140, 0)[0], P(140, 0)[1])
    # 280 overall
    try_dim(fd.dim_lin, s, "280_overall", (P(0, 0)[0] - 2.5, 18.20), fd.center(s, pc_left_v), fd.center(s, pc_right_v),
            C.kHorizontalDimensionType, expect=280.0)
    # D20 h6 (between top/bottom silhouette lines, text override with fit)
    try_dim(fd.dim_lin, s, "20_h6", (30.35, P(0, 0)[1]), fd.gi(s, top_h), fd.gi(s, bot_h),
            C.kVerticalDimensionType, expect=20.0, override="Ø20 h6")

    # ============================ DETAIL A (DV) ============================
    def D(x, z):
        return fd.mp(DV, x, 0.0, z)

    pc_left = fd.pseudo(DV, D(-140, 0)[0], D(-140, 0)[1])
    pc_gleft = fd.pseudo(DV, D(-135.3, 0)[0], D(-135.3, 0)[1])
    pc_gright = fd.pseudo(DV, D(-134.0, 0)[0], D(-134.0, 0)[1])
    pc_cface = fd.pseudo(DV, D(-104.0, 0)[0], D(-104.0, 0)[1])
    pc_cright = fd.pseudo(DV, D(-100.5, 0)[0], D(-100.5, 0)[1])
    kw_v0 = fd.vline(DV, D(-131.5, 0)[0], y=D(-131.5, 8.0)[1])
    kw_v1 = fd.vline(DV, D(-106.5, 0)[0], y=D(-106.5, 8.0)[1])
    d_gb_top = fd.hline(DV, D(-134.65, 9.5)[1], x=D(-134.65, 0)[0])
    d_gb_bot = fd.hline(DV, D(-134.65, -9.5)[1], x=D(-134.65, 0)[0])
    d_top10 = fd.hline(DV, D(-137, 10)[1], x=D(-137, 0)[0])
    d_floor = fd.hline(DV, D(-119, 6.5)[1], x=D(-119, 0)[0])
    y_dbot = D(0, -12)[1] - 0.52
    y_dbot2 = y_dbot - 0.62
    # Row D1: 4.7 (left end -> groove left edge) ; 1.3 (groove width)
    try_dim(fd.dim_lin, s, "4.7_end_to_groove", ((D(-140, 0)[0] + D(-135.3, 0)[0]) / 2.0 - 0.55, y_dbot),
            fd.center(s, pc_left), fd.center(s, pc_gleft), C.kHorizontalDimensionType, expect=4.7)
    try_dim(fd.dim_lin, s, "1.3_groove_width", ((D(-135.3, 0)[0] + D(-134.0, 0)[0]) / 2.0 + 0.45, y_dbot),
            fd.center(s, pc_gleft), fd.center(s, pc_gright), C.kHorizontalDimensionType, expect=1.3, override="1.3 +0.1/0")
    # Row D2: 36 (left end -> collar shoulder face / datum B) ; 3.5 (collar width)
    try_dim(fd.dim_lin, s, "36_end_to_collar_face", ((D(-140, 0)[0] + D(-104, 0)[0]) / 2.0, y_dbot2),
            fd.center(s, pc_left), fd.center(s, pc_cface), C.kHorizontalDimensionType, expect=36.0)
    try_dim(fd.dim_lin, s, "3.5_collar_width", ((D(-104, 0)[0] + D(-100.5, 0)[0]) / 2.0 + 0.45, y_dbot2),
            fd.center(s, pc_cface), fd.center(s, pc_cright), C.kHorizontalDimensionType, expect=3.5)
    # Row D3 (above detail): 8.5 (left end -> keyway start) ; 25 (keyway length)
    y_dtop = D(0, 12)[1] + 0.52
    try_dim(fd.dim_lin, s, "8.5_end_to_keyway", ((D(-140, 0)[0] + D(-131.5, 0)[0]) / 2.0 - 0.6, y_dtop),
            fd.center(s, pc_left), fd.gi(s, kw_v0), C.kHorizontalDimensionType, expect=8.5)
    try_dim(fd.dim_lin, s, "25_keyway_len", ((D(-131.5, 0)[0] + D(-106.5, 0)[0]) / 2.0, y_dtop),
            fd.gi(s, kw_v0), fd.gi(s, kw_v1), C.kHorizontalDimensionType, expect=25.0)
    # Ø19 groove diameter (vertical between groove bottom lines)
    try_dim(fd.dim_lin, s, "19_groove_dia", (D(-126.5, 0)[0], D(0, 0)[1]), fd.gi(s, d_gb_top), fd.gi(s, d_gb_bot),
            C.kVerticalDimensionType, expect=19.0, override="Ø19")
    # 3.5 keyway depth : floor line (Z=6.5) to shaft OD top line (Z=10)
    try_dim(fd.dim_lin, s, "3.5_keyway_depth", (D(-112.0, 0)[0], (D(0, 10)[1] + D(0, 6.5)[1]) / 2.0),
            fd.gi(s, d_floor), fd.gi(s, d_top10), C.kVerticalDimensionType, expect=3.5, override="3.5 +0.1/0")
    # R1 fillet at collar right shoulder
    try:
        arc_r1 = fd.arc(DV, D(-99.5, 11.0)[0], D(-99.5, 11.0)[1], r=0.2, mid=D(-99.784, 11.216))
        try_dim(fd.dim_rad, s, "R1_fillet", D(-95.0, 13.2), arc_r1, expect=1.0)
    except Exception as e:
        print("R1 fillet ERR", str(e)[:140])
    # surface texture on shaft seat (in detail, top line just left of groove)
    surftex(s, [D(-137.6, 10.0)], "Ra 1.6")
    gn(s, D(-140, 0)[0] - 0.05, D(0, 12)[1] + 1.62, "DETAIL A (2:1) - LEFT END, GROOVE, KEYWAY, COLLAR, R1 FILLET", 0.24) if False else None
    # label the fence on main view
    gn(s, fence_c[0] - 0.15, fence_c[1] + 2.58, "A", 0.28)

    # ---- geometric tolerances + datums on main view
    a_pt = P(100, 10)
    fcf(s, (30.45, 21.95), a_pt, [(C.kCircularRunout, "0.02", "", "A")], elbow=(29.35, 21.95))
    datum_tag_xy(s, 30.35, P(0, 0)[1] + 0.25, (31.55, 19.95), "A")
    datum_tag(s, VB, (-104.0, 0.0, 11.0), (6.65, 21.95), "B")
    fcf(s, (7.45, 22.62), (P(-104, 0)[0] + 0.05, P(-104, 0)[1] + 0.12), [(C.kPerpendicularity, "0.02", "", "A")])

    # ---- fit & interface basis table (right upper column)
    rows = [
        ["Bearing seats 2x", "Ø20 h6", "UCP204 set-screw inserts; at X=±80"],
        ["Pulley seat", "Ø20 h6", "Bore H7, keyed; hand assembly H7/h6"],
        ["Keyway (shaft)", "6 N9 x 25", "DIN 6885-1 A; key h9; hub JS9"],
        ["Keyway depth", "3.5 +0.1/0", "Shaft t1=3.5; hub t2=2.8; top gap 0.3"],
        ["Circlip groove", "Ø19 x 1.3", "DIN 471 20x1.2 ring (verify with ring)"],
        ["Collar / stop", "Ø24 x 3.5", "Datum B = pulley axial stop at 36"],
        ["Shaft ends", "2x C1", "ISO 13715; break sharp edges"],
    ]
    yy = grid_table(s, 30.15, 26.95, "FIT & INTERFACE BASIS", ["FEATURE", "SIZE / TOL.", "FIT BASIS / STANDARD"], rows,
                    [2.65, 2.05, 5.65], size=0.175, lh=0.42, title_size=0.24, rule_chars=95)
    gn(s, 30.15, yy - 0.05, "TOLERANCES: ISO 286 (h6 = 0/-0.013; H7 = +0.021/0; N9 = -0.030/0; JS9 = +/-0.015).", 0.165)
    gn(s, 30.15, yy - 0.40, "BEARING SEAT SPAN (SBA-100): X = -99..-61 AND +61..+99 (UCP204 WIDTH 38).", 0.165)

    # ---- notes (bottom-left, two columns)
    col1 = [
        "1. MATERIAL: C45E +QT (1.0503, EN 10083-2); Re >= 430 MPa, Rm 650-800 MPa (16 < d <= 40 mm); E = 210 GPa, nu = 0.30. MASS 0.690 kg (MODEL).",
        "2. GENERAL TOLERANCES ISO 2768-mK; DATUM SYSTEM ISO 5459; INDEPENDENCY PRINCIPLE ISO 8015; EDGES ISO 13715.",
        "3. SURFACE TEXTURE ISO 1302: Ra 1.6 µm ON ALL Ø20 SEATS AND ON DATUM B FACE (COLLAR SHOULDER); Ra 3.2 µm ELSEWHERE.",
        "4. Ø20 h6 (0/-0.013) ON ALL Ø20 SECTIONS: TWO BEARING SEATS FOR UCP204 UC204 INSERTS (SET-SCREW LOCKED) AND PULLEY SEAT",
        "   (PULLEY BORE Ø20 H7 -> H7/h6 SLIDING FIT FOR HAND ASSEMBLY, KEYED).",
        "5. KEYWAY 6 N9 x 3.5 (+0.1/0) DEEP x 25 LONG, FORM A (DIN 6885-1), ON +Z SIDE, CENTRED 21 mm FROM LEFT END (X = -119).",
        "6. RETAINING RING GROOVE DIN 471 20x1.2: Ø19 x 1.3 (+0.1/0) WIDE, 4.7 mm FROM LEFT END (X = -135.3..-134.0). VERIFY WITH RING.",
        "11. MODEL FEATURES: SHAFT_REVOLVE_PROFILE (D20 x 280, COLLAR D24 x 3.5, GROOVE D19 x 1.3, R1 FILLET, C1 CHAMFERS);",
        "    KEYWAY_6N9_x_3.5_x_25_FORMA (POCKET FROM FLOOR PLANE Z = +6.5). ALL SKETCHES FULLY CONSTRAINED (STATUS 51713).",
    ]
    col2 = [
        "7. COLLAR Ø24 x 3.5 WIDE; LEFT FACE = DATUM B = PULLEY AXIAL STOP (36 mm FROM LEFT END); R1 FILLET AT COLLAR RIGHT SHOULDER.",
        "8. CHAMFERS 2x C1 AT SHAFT ENDS. BREAK SHARP EDGES. NO COATING; NO FURTHER HEAT TREATMENT AFTER MACHINING (STOCK QT).",
        "9. DATUM A = COMMON AXIS OF Ø20 h6 BEARING SEATS; B = COLLAR SHOULDER FACE AT 36 mm FROM LEFT END (X = -104).",
        "10. CIRCULAR RUNOUT 0.02 TO A ON ALL Ø20 SEATS AND COLLAR Ø24; PERPENDICULARITY 0.02 TO A ON DATUM B FACE.",
        "12. KEYWAY / KEY ENGAGEMENT CHECK (DIN 6885-1): KEY 6x6x25 FORM A; SHAFT DEPTH t1 = 3.5; HUB DEPTH t2 = 2.8;",
        "    CLEARANCE 0.3 mm AT KEY TOP (KEY TOP Z = +12.5, HUB KEYWAY TOP Z = +12.8). KEY EFFECTIVE LENGTH 25 mm = PULLEY WIDTH 30 - 5.",
    ]
    nx = 2.2; ny = 9.75
    for t in col1:
        gn(s, nx, ny, t, 0.178); ny -= 0.40
    nx2 = 20.6; ny2 = 9.75
    for t in col2:
        gn(s, nx2, ny2, t, 0.178); ny2 -= 0.40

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
print("SHAFT DRAWING DONE")
