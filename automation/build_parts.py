# -*- coding: utf-8 -*-
"""Build all SBA parts (Inventor 2027, mm). Run through inventor_bridge.py run.
Usage: python inventor_bridge.py run scripts\\shaft_bearing\\build_parts.py --only=PLATE,SHAFT
"""
import sys, os, math, traceback
sys.path.insert(0, r"<WORKSPACE>\scripts\shaft_bearing")
from sb_common import *
from inv_primitives import hex_prism, cylinder, cut_circle, washer_solid, hex_nut_solid, chamfer_edges, status

ARGS = [a.lower() for a in sys.argv[1:]]
ONLY = None
for a in ARGS:
    if a.startswith("--only="):
        ONLY = set(a.split("=", 1)[1].upper().split(","))

def want(tag):
    return ONLY is None or tag in ONLY


def _finish(doc, comp, path, png, title, partno, desc, cam=(1.0, -1.0, 0.8)):
    set_iprops(doc, title, partno, desc, author="Taha", rev="A", designer="Taha")
    hide_work(comp)
    save_doc(doc, path)
    info = status(comp, os.path.basename(path))
    try:
        doc.Activate()
        iso_view(app, cam)
        save_view_image(app, png, 1400, 900)
    except Exception as e:
        print("  preview warn:", str(e)[:100])
    try:
        doc.Close(True)
    except Exception as e:
        print("  close warn:", str(e)[:80])
    return info


# ============================================================================
def build_plate():
    print("=== SBA-001 Base Plate ===")
    doc = new_part(app); set_units(doc); comp = doc.ComponentDefinition
    # user parameters
    for nm, ex in [("Plate_Length", "220 mm"), ("Plate_Width", "160 mm"), ("Plate_Thickness", "12 mm"),
                   ("Bearing_Center_Distance", "160 mm"), ("MountingHoleDia", "11 mm"), ("HoldDownHoleDia", "9 mm"),
                   ("CounterboreDia", "18 mm"), ("CounterboreDepth", "7 mm")]:
        sb_param(doc, nm, ex)
    # outline
    sk = add_sketch(comp, "XY", "Plate_Outline")
    rect_mm(app, sk, 0, 0, PLATE_L, PLATE_W)
    lines = sketch_lines(sk)
    fully_constrain(sk, [l.StartSketchPoint for l in lines])
    ext = extrude_mm(comp, sk, PLATE_T, "join", "positive")
    ext.Name = "Plate_220x160x12"
    # mounting holes M10 clearance (4x D11)
    sk = add_sketch(comp, "XY", "Mounting_Holes_Sketch")
    cs = []
    for i, (x, y) in enumerate(PLATE_M10_POS, 1):
        cs.append(circle_mm(app, sk, x, y, PLATE_M10_D))
    fully_constrain(sk, cs)
    ext = extrude_mm(comp, sk, 0, "cut", "positive", through_all=True)
    ext.Name = "Mounting_Holes_4xD11_M10"
    # counterbores on underside (sketch on XY at Z=0, cut +Z 7 mm): houses ISO 4017 M10 bolt head
    # so the base plate sits flat on its mounting face (A-026, correction during QA)
    sk = add_sketch(comp, "XY", "Counterbore_4xD18x7_Sketch")
    cs = []
    for (x, y) in PLATE_M10_POS:
        cs.append(circle_mm(app, sk, x, y, PLATE_CBORE_D))
    fully_constrain(sk, cs)
    ext = extrude_mm(comp, sk, PLATE_CBORE_DEPTH, "cut", "positive")
    ext.Name = "Counterbores_4xD18x7_Underside"
    # hold-down holes 4x D9
    sk = add_sketch(comp, "XY", "HoldDown_Holes_Sketch")
    cs = []
    for (x, y) in PLATE_M8_POS:
        cs.append(circle_mm(app, sk, x, y, PLATE_M8_D))
    fully_constrain(sk, cs)
    ext = extrude_mm(comp, sk, 0, "cut", "positive", through_all=True)
    ext.Name = "HoldDown_Holes_4xD9_M8"
    # pulley clearance notch at left end (open slot 64 wide x 8 deep, R8 inner corners)
    sk = add_sketch(comp, "XY", "Pulley_Clearance_Notch_Sketch")
    xe, xb, hw, r = NOTCH_X_EDGE, NOTCH_X_BACK, NOTCH_HALF_W, NOTCH_R
    pieces = [
        ("L", (xb, -(hw - r)), (xb, hw - r)),
        ("A", (xe, hw - r), r, 0.0, 90.0),
        ("L", (xe, hw), (xe - 4.0, hw)),
        ("L", (xe - 4.0, hw), (xe - 4.0, -hw)),
        ("L", (xe - 4.0, -hw), (xe, -hw)),
        ("A", (xe, -(hw - r)), r, 270.0, 90.0),
    ]
    nents = sketch_pieces(app, sk, pieces)
    fully_constrain(sk, nents)
    ext = extrude_mm(comp, sk, 0, "cut", "positive", through_all=True)
    ext.Name = "Pulley_Clearance_Notch_64x8_R8"
    # work axes through M10 holes (for bolt constraints)
    for i, (x, y) in enumerate(PLATE_M10_POS, 1):
        try:
            ax = comp.WorkAxes.AddByTwoPoints(P3(app, x, y, -5), P3(app, x, y, PLATE_T + 20))
            ax.Name = "HoleAxis_M10_%d" % i
            ax.Visible = False
        except Exception as e:
            print("  workaxis warn", e)
    # material
    ensure_custom_material(doc, comp, "Steel, Mild", "S235JR (EN 10025-2)", density=7.85, E=210.0, nu=0.30,
                           yield_s=235.0, uts=360.0, expansion=0.000012)
    return _finish(doc, comp, P_PLATE, os.path.join(PREVIEW, "01_Base_Plate.png"),
                   "Base Plate SBA-001", "SBA-001", "Base Plate 220x160x12 - S235JR", cam=(1.0, -1.0, 0.8))


# ============================================================================
def build_shaft():
    print("=== SBA-002 Shaft ===")
    doc = new_part(app); set_units(doc); comp = doc.ComponentDefinition
    for nm, ex in [("Shaft_Length", "280 mm"), ("Shaft_Dia", "20 mm"), ("Bearing_Center_Distance", "160 mm"),
                   ("Collar_Dia", "24 mm"), ("Collar_Width", "3.5 mm"), ("Keyway_Width", "6 mm"),
                   ("Keyway_Depth", "3.5 mm"), ("Keyway_Length", "25 mm")]:
        sb_param(doc, nm, ex)
    L = SHAFT_L / 2.0
    R = SHAFT_D / 2.0
    Rc = COLLAR_D / 2.0
    Rg = GROOVE_D / 2.0
    xl, xr = -L, L
    pieces = [
        ("L", (xl, R - SHAFT_END_CHAMFER), (xl + SHAFT_END_CHAMFER, R)),
        ("L", (xl + SHAFT_END_CHAMFER, R), (GROOVE_X0, R)),
        ("L", (GROOVE_X0, R), (GROOVE_X0, Rg)),
        ("L", (GROOVE_X0, Rg), (GROOVE_X1, Rg)),
        ("L", (GROOVE_X1, Rg), (GROOVE_X1, R)),
        ("L", (GROOVE_X1, R), (COLLAR_X0, R)),
        ("L", (COLLAR_X0, R), (COLLAR_X0, Rc)),
        ("L", (COLLAR_X0, Rc), (COLLAR_X1, Rc)),
        ("L", (COLLAR_X1, Rc), (COLLAR_X1, Rc - COLLAR_FILLET)),
        ("A", (COLLAR_X1 + COLLAR_FILLET, Rc - COLLAR_FILLET), COLLAR_FILLET, 180.0, 90.0),
        ("L", (COLLAR_X1 + COLLAR_FILLET, R), (xr - SHAFT_END_CHAMFER, R)),
        ("L", (xr - SHAFT_END_CHAMFER, R), (xr, R - SHAFT_END_CHAMFER)),
        ("L", (xr, R - SHAFT_END_CHAMFER), (xr, 0.0)),
        ("L", (xr, 0.0), (xl, 0.0)),
        ("L", (xl, 0.0), (xl, R - SHAFT_END_CHAMFER)),
    ]
    sk = add_sketch(comp, "XY", "Shaft_Profile_Revolve")
    ents = sketch_pieces(app, sk, pieces)
    # construction revolve axis = X axis
    axline = line_mm(app, sk, -160, 0, 160, 0)
    axline.Construction = True
    fully_constrain(sk, [axline] + ents)
    prof = sk.Profiles.AddForSolid()
    rev = comp.Features.RevolveFeatures.AddFull(prof, axline, C.kJoinOperation)
    rev.Name = "Shaft_Revolve_Profile"
    # keyway: pocket from floor plane Z=6.5 upward through all, Form A obround 25x6
    wp = offset_workplane(comp, "XY", KEY_BOTTOM_Z, name="Keyway_Floor_Plane")
    sk = add_sketch_on_plane(comp, wp, "Keyway_6x6x25_FormA_Sketch")
    kents = slot_loop(app, sk, KEY_XC, 0.0, KEY_L, KEY_B, horizontal=True)
    fully_constrain(sk, kents)
    ext = extrude_mm(comp, sk, 0, "cut", "positive", through_all=True)
    ext.Name = "Keyway_6N9_x_3.5_x_25_FormA"
    # record groove diameter as a driven? just user params already
    ensure_custom_material(doc, comp, "Steel, Carbon", "C45E +QT (EN 10083-2)", density=7.85, E=210.0, nu=0.30,
                           yield_s=430.0, uts=650.0, expansion=0.0000115)
    return _finish(doc, comp, P_SHAFT, os.path.join(PREVIEW, "02_Shaft.png"),
                   "Stepped Shaft SBA-002", "SBA-002", "Shaft D20 x 280, keyway 6x6x25, DIN 471 groove - C45E+QT",
                   cam=(0.9, -1.0, 0.7))


# ============================================================================
def build_pulley():
    print("=== SBA-003 Pulley ===")
    print("  SPA top width=%.3f bottom width=%.3f bottom radius=%.2f" % (SPA_TOP_WIDTH, SPA_BOTTOM_WIDTH, SPA_BOTTOM_R))
    doc = new_part(app); set_units(doc); comp = doc.ComponentDefinition
    for nm, ex in [("Pulley_OD", "80 mm"), ("Pulley_Width", "30 mm"), ("Pulley_Bore", "20 mm"),
                   ("Keyway_Width", "6 mm"), ("Keyway_Depth_hub", "2.8 mm"), ("SPA_Angle", "34 deg"),
                   ("SPA_DatumWidth", "11 mm"), ("SPA_GrooveDepth", "13.8 mm")]:
        sb_param(doc, nm, ex)
    half_w = PULLEY_W / 2.0
    R = PULLEY_OD / 2.0
    top_h = SPA_TOP_WIDTH / 2.0
    bot_h = SPA_BOTTOM_WIDTH / 2.0
    Rb = SPA_BOTTOM_R
    C1 = 1.0
    pieces = [
        ("L", (-half_w, 0.0), (-half_w, R - C1)),
        ("L", (-half_w, R - C1), (-half_w + C1, R)),
        ("L", (-half_w + C1, R), (-top_h, R)),
        ("L", (-top_h, R), (-bot_h, Rb)),
        ("L", (-bot_h, Rb), (bot_h, Rb)),
        ("L", (bot_h, Rb), (top_h, R)),
        ("L", (top_h, R), (half_w - C1, R)),
        ("L", (half_w - C1, R), (half_w, R - C1)),
        ("L", (half_w, R - C1), (half_w, 0.0)),
        ("L", (half_w, 0.0), (-half_w, 0.0)),
    ]
    sk = add_sketch(comp, "XY", "Pulley_Profile_Revolve")
    ents = sketch_pieces(app, sk, pieces)
    axline = line_mm(app, sk, -25, 0, 25, 0)
    axline.Construction = True
    fully_constrain(sk, [axline] + ents)
    prof = sk.Profiles.AddForSolid()
    rev = comp.Features.RevolveFeatures.AddFull(prof, axline, C.kJoinOperation)
    rev.Name = "Pulley_Revolve_SPA_Groove"
    # bore D20 through along X (sketch on YZ-offset plane at X=-20; cut +X through all)
    wp = offset_workplane(comp, "YZ", -20.0, name="Pulley_Cut_Start_Plane")
    sk = add_sketch_on_plane(comp, wp, "Bore_D20_Sketch")
    c = circle_mm(app, sk, 0, 0, PULLEY_BORE)
    fully_constrain(sk, [c])
    ext = extrude_mm(comp, sk, 0, "cut", "positive", through_all=True)
    ext.Name = "Bore_D20H7"
    # keyway in hub: through slot along X, width 6 along Y, from below bore top to Z=12.8
    sk = add_sketch_on_plane(comp, wp, "Keyway_Hub_Sketch")
    z_floor = PULLEY_BORE / 2.0 + KEY_T2      # 12.8
    z_lo = 8.0
    rect_corners_mm(app, sk, -KEY_B / 2.0, z_lo, KEY_B / 2.0, z_floor)
    klines = sketch_lines(sk)
    fully_constrain(sk, klines)
    ext = extrude_mm(comp, sk, 0, "cut", "positive", through_all=True)
    ext.Name = "Keyway_Hub_6JS9_Depth2.8"
    assign_lib_material(doc, comp, "Steel, Carbon")
    return _finish(doc, comp, P_PULLEY, os.path.join(PREVIEW, "03_Pulley.png"),
                   "SPA Pulley SBA-003", "SBA-003", "Pulley OD80 x 30, bore D20, keyway 6, single SPA groove - C45",
                   cam=(1.0, -0.85, 0.45))


# ============================================================================
def build_key():
    print("=== SBA-004 Parallel Key 6x6x25 ===")
    doc = new_part(app); set_units(doc); comp = doc.ComponentDefinition
    for nm, ex in [("Key_Width", "6 mm"), ("Key_Height", "6 mm"), ("Key_Length", "25 mm")]:
        sb_param(doc, nm, ex)
    sk = add_sketch(comp, "XY", "Key_FormA_Sketch")
    ents = slot_loop(app, sk, 0, 0, KEY_L, KEY_B, horizontal=True)
    fully_constrain(sk, ents)
    ext = extrude_mm(comp, sk, KEY_H, "join", "positive")
    ext.Name = "Key_Body_6x6x25"
    assign_lib_material(doc, comp, "Steel, Carbon")
    return _finish(doc, comp, P_KEY, os.path.join(PREVIEW, "04_Key.png"),
                   "Parallel Key DIN 6885-1 A 6x6x25", "SBA-004", "Parallel key DIN 6885-1 Form A 6x6x25 - C45+C (purchased)")


# ============================================================================
def build_ring():
    print("=== SBA-005 Retaining Ring DIN 471 20x1.2 ===")
    doc = new_part(app); set_units(doc); comp = doc.ComponentDefinition
    sb_param(doc, "Ring_Thickness", "1.2 mm"); sb_param(doc, "Ring_OD", "34 mm"); sb_param(doc, "Ring_ID", "19 mm")
    wp = offset_workplane(comp, "YZ", -0.6, name="Ring_Mid_Start_Plane")
    sk = add_sketch_on_plane(comp, wp, "Ring_Sketch")
    co = circle_mm(app, sk, 0, 0, 34.0)
    ci = circle_mm(app, sk, 0, 0, 19.0)
    fully_constrain(sk, [co, ci])
    ext = extrude_mm(comp, sk, 1.2, "join", "positive")
    ext.Name = "Ring_1.2_THK"
    assign_lib_material(doc, comp, "Steel")
    return _finish(doc, comp, P_RING, os.path.join(PREVIEW, "05_Retaining_Ring.png"),
                   "Retaining Ring DIN 471 20x1.2", "SBA-005", "External retaining ring DIN 471 20x1.2 (simplified envelope) - spring steel",
                   cam=(1.0, -0.8, 0.6))


# ============================================================================
def build_ucp():
    print("=== SBA-006 UCP204 envelope ===")
    doc = new_part(app); set_units(doc); comp = doc.ComponentDefinition
    for nm, ex in [("UCP_BaseLength", "127 mm"), ("UCP_BaseWidth", "38 mm"), ("UCP_CentreHeight", "33.3 mm"),
                   ("UCP_OverallHeight", "65 mm"), ("UCP_BoltSpacing", "95 mm"), ("UCP_Bore", "20 mm")]:
        sb_param(doc, nm, ex)
    # LOCAL FRAME: origin at bore-axis centre (X mid-length, Y=0, Z=shaft axis)
    # foot: obround 38 (X) x 127 (Y), thick 14, from Z=-33.3 to Z=-19.3
    wp_foot = offset_workplane(comp, "XY", -UCP_H, name="Foot_Bottom_Plane")
    sk = add_sketch_on_plane(comp, wp_foot, "Foot_Obround_127x38")
    ents = slot_loop(app, sk, 0, 0, UCP_A, UCP_B, horizontal=False)
    fully_constrain(sk, ents)
    ext = extrude_mm(comp, sk, UCP_FOOT_T, "join", "positive")
    ext.Name = "Foot_127x38x14"
    # barrel: cylinder along X at bore axis, OD 63.4, length 38 (sketch at X=-19, extrude +38)
    wp = offset_workplane(comp, "YZ", -UCP_B / 2.0, name="Barrel_Start_Plane")
    sk = add_sketch_on_plane(comp, wp, "Barrel_Sketch")
    c = circle_mm(app, sk, 0.0, 0.0, UCP_BARREL_OD)
    fully_constrain(sk, [c])
    ext = extrude_mm(comp, sk, UCP_B, "join", "positive")
    ext.Name = "Housing_Barrel_D63.4_x38"
    # bore D20 through along X (sketch at X=-25, cut through all +X)
    wp2 = offset_workplane(comp, "YZ", -25.0, name="Bore_Start_Plane")
    sk = add_sketch_on_plane(comp, wp2, "Bore_Sketch")
    c = circle_mm(app, sk, 0.0, 0.0, UCP_D)
    fully_constrain(sk, [c])
    ext = extrude_mm(comp, sk, 0, "cut", "positive", through_all=True)
    ext.Name = "Bore_D20"
    # mounting slots 13 x 19 long along Y at Y=+/-47.5, cut through foot from bottom plane
    sk = add_sketch_on_plane(comp, wp_foot, "Mounting_Slots_Sketch")
    ents = slot_loop(app, sk, 0.0, UCP_E / 2.0, UCP_SLOT_L, UCP_SLOT_W, horizontal=False)
    ents += slot_loop(app, sk, 0.0, -UCP_E / 2.0, UCP_SLOT_L, UCP_SLOT_W, horizontal=False)
    fully_constrain(sk, ents)
    ext = extrude_mm(comp, sk, 0, "cut", "positive", through_all=True)
    ext.Name = "Mounting_Slots_2x_13x19"
    assign_lib_material(doc, comp, "Iron, Cast")
    return _finish(doc, comp, P_UCP, os.path.join(PREVIEW, "06_UCP204_Envelope.png"),
                   "Bearing Unit UCP204 (Envelope)", "SBA-006",
                   "UCP204 pillow block - SIMPLIFIED ENVELOPE (purchased, not for manufacture) - cast iron",
                   cam=(1.0, -1.0, 0.75))


# ============================================================================
def build_bolt():
    print("=== SBA-007 Hex Bolt ISO 4017 M10x45 ===")
    doc = new_part(app); set_units(doc); comp = doc.ComponentDefinition
    for nm, ex in [("Bolt_Dia", "10 mm"), ("Bolt_Length", "45 mm"), ("Bolt_AF", "16 mm"), ("Bolt_Head_K", "6.4 mm")]:
        sb_param(doc, nm, ex)
    # head: Z -6.4..0 ; shank: 0..45
    hex_prism(app, comp, 16.0, 6.4, z0=-6.4, chamfer=1.0, name="Bolt_Head_HEX16")
    cylinder(app, comp, 10.0, 0.0, 45.0, name="Bolt_Shank_D10")
    # tip chamfer
    def tip_edge(e):
        if e.CurveType != 5124:
            return False
        g = e.Geometry
        return abs(g.Radius * 10 - 5.0) < 0.2 and abs(g.Center.Z * 10 - 45.0) < 0.2
    chamfer_edges(comp, tip_edge, 1.0, "Bolt_Tip_Chamfer")
    assign_lib_material(doc, comp, "Steel, Galvanized")
    return _finish(doc, comp, P_BOLT, os.path.join(PREVIEW, "07_Bolt_M10x45.png"),
                   "Hex Bolt ISO 4017 M10x45 8.8", "SBA-007", "Hex head bolt ISO 4017 M10x45 - class 8.8 zinc plated (thread simplified) - purchased",
                   cam=(1.0, -1.0, 0.75))


def build_nut():
    print("=== SBA-008 Hex Nut ISO 4032 M10 ===")
    doc = new_part(app); set_units(doc); comp = doc.ComponentDefinition
    for nm, ex in [("Nut_Bore", "10 mm"), ("Nut_AF", "16 mm"), ("Nut_Height", "8.4 mm")]:
        sb_param(doc, nm, ex)
    hex_nut_solid(app, comp, 16.0, 8.4, 10.0, chamfer=1.0, name="Nut_M10")
    assign_lib_material(doc, comp, "Steel, Galvanized")
    return _finish(doc, comp, P_NUT, os.path.join(PREVIEW, "08_Nut_M10.png"),
                   "Hex Nut ISO 4032 M10", "SBA-008", "Hex nut ISO 4032 M10 - class 8 zinc plated (thread simplified) - purchased",
                   cam=(1.0, -1.0, 0.75))


def build_washer():
    print("=== SBA-009 Washer ISO 7089 10 ===")
    doc = new_part(app); set_units(doc); comp = doc.ComponentDefinition
    for nm, ex in [("Washer_OD", "20 mm"), ("Washer_ID", "10.5 mm"), ("Washer_T", "2 mm")]:
        sb_param(doc, nm, ex)
    washer_solid(app, comp, 20.0, 10.5, 2.0, z0=0.0, name="Washer_10")
    assign_lib_material(doc, comp, "Steel, Galvanized")
    return _finish(doc, comp, P_WASHER, os.path.join(PREVIEW, "09_Washer_M10.png"),
                   "Plain Washer ISO 7089 10", "SBA-009", "Plain washer ISO 7089 - 10 - steel (purchased)",
                   cam=(1.0, -1.0, 0.75))


# ============================================================================
TASKS = [("PLATE", build_plate), ("SHAFT", build_shaft), ("PULLEY", build_pulley), ("KEY", build_key),
         ("RING", build_ring), ("UCP", build_ucp), ("BOLT", build_bolt), ("NUT", build_nut), ("WASHER", build_washer)]

if __name__ == "__main__":
    # close all open docs without saving (safe: this script owns the session docs)
    close_all(app, skip_save=True)
    for tag, fn in TASKS:
        if not want(tag):
            continue
        try:
            fn()
        except Exception:
            print("!!! FAILED", tag)
            traceback.print_exc()
    print("BUILD PARTS DONE")
