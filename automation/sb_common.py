# -*- coding: utf-8 -*-
"""Shared constants and helpers for the Shaft-Bearing assembly project (SBA)."""
import os, sys, math, time
ROOT_PROJ = r"<WORKSPACE>"
if ROOT_PROJ not in sys.path:
    sys.path.insert(0, ROOT_PROJ)

from inv_helpers import *
from inv_primitives import status, hide_work, part_props, sketch_pieces

BASE = r"<REPO_ROOT>"
PARTS = os.path.join(BASE, "Parts")
ASSY = os.path.join(BASE, "Assembly")
PRES = os.path.join(BASE, "Presentation")
SIM = os.path.join(BASE, "Simulation")
DRAW = os.path.join(BASE, "Drawings")
DRAW_PDF = os.path.join(DRAW, "PDF")
EXP_STEP = os.path.join(BASE, "Exports", "STEP")
EXP_DXF = os.path.join(BASE, "Exports", "DXF")
ANIM = os.path.join(BASE, "Animation")
REPORT = os.path.join(BASE, "Engineering_Report")
PREVIEW = os.path.join(BASE, "Previews")
REF = os.path.join(BASE, "00_Reference")
for _d in (PARTS, ASSY, PRES, SIM, DRAW, DRAW_PDF, EXP_STEP, EXP_DXF, ANIM, REPORT, PREVIEW, REF):
    os.makedirs(_d, exist_ok=True)

# ----------------------------------------------------------------------------
# Design data (mm) - final approved values
# ----------------------------------------------------------------------------
PLATE_L = 220.0          # along shaft / global X
PLATE_W = 160.0          # transverse / global Y  (changed from 100, see A-001)
PLATE_T = 12.0
BEARING_SPAN = 160.0     # centre-to-centre of UCP204 units
BEARING_X = 80.0
SHAFT_L = 280.0          # changed from 260, see A-002
SHAFT_D = 20.0
COLLAR_D = 24.0
COLLAR_X0 = -104.0       # pulley-side face (pulley shoulder)
COLLAR_X1 = -100.5       # step back to D20
COLLAR_FILLET = 1.0
SHAFT_END_CHAMFER = 1.0
GROOVE_X0 = -135.3
GROOVE_X1 = -134.0
GROOVE_D = 19.0
PULLEY_OD = 80.0
PULLEY_W = 30.0
PULLEY_X0 = -134.0       # pulley hub from X=-134..-104
PULLEY_X1 = -104.0
PULLEY_XC = -119.0       # pulley mid-plane
PULLEY_BORE = 20.0
KEY_B = 6.0
KEY_H = 6.0
KEY_L = 25.0
KEY_T1 = 3.5             # shaft depth
KEY_T2 = 2.8             # hub depth
KEY_BOTTOM_Z = SHAFT_D / 2.0 - KEY_T1   # 6.5 above shaft axis
KEY_XC = PULLEY_XC
# SPA groove (DIN 2211 / DA table SPA-DIN2211-GRV, Diameter 80 row -> WedgeAng 34)
SPA_ANGLE_DEG = 34.0
SPA_DATUM_WIDTH = 11.0
SPA_DEPTH = 13.8
SPA_HEIGHT = 2.8
SPA_TOP_WIDTH = SPA_DATUM_WIDTH + 2 * SPA_HEIGHT * math.tan(math.radians(SPA_ANGLE_DEG / 2.0))
SPA_BOTTOM_WIDTH = SPA_DATUM_WIDTH - 2 * (SPA_DEPTH - SPA_HEIGHT) * math.tan(math.radians(SPA_ANGLE_DEG / 2.0))
SPA_BOTTOM_R = PULLEY_OD / 2.0 - SPA_DEPTH      # 26.2

# UCP204 boundary dims (catalogue values, to verify with datasheet; see A-003/A-004)
UCP_D = 20.0
UCP_A = 127.0            # base length (Y)
UCP_E = 95.0             # bolt spacing
UCP_B = 38.0             # base width (X)
UCP_H = 33.3             # shaft centre height above mounting surface
UCP_W = 65.0             # overall height
UCP_BI = 31.0
UCP_FOOT_T = 14.0        # foot thickness (H1 in NTN nomenclature)
UCP_SLOT_W = 13.0        # slot width (X)
UCP_SLOT_L = 19.0        # slot overall length along Y
UCP_BARREL_OD = 63.4     # envelope radius chosen so top = h + R = 65.0
AXIS_Z = PLATE_T + UCP_H # global shaft axis height = 45.3

# Pulley clearance notch in plate left end (A-026): pulley OD80 dips to Z=5.3 below plate top (12)
# because shaft centre height above plate top (33.3) < pulley radius (40).
NOTCH_DEPTH = 8.0           # from plate left end X=-110 to X=-102
NOTCH_HALF_W = 32.0         # Y +/-32
NOTCH_R = 8.0               # inner corner radii
NOTCH_X_EDGE = -PLATE_L / 2.0          # -110
NOTCH_X_BACK = NOTCH_X_EDGE + NOTCH_DEPTH  # -102

# Base plate hole positions
PLATE_M10_POS = [(-80.0, -47.5), (-80.0, 47.5), (80.0, -47.5), (80.0, 47.5)]   # X, Y
PLATE_M10_D = 11.0
PLATE_CBORE_D = 18.0     # counterbore on underside for M10 bolt head (AF16, k=6.4) - A-026
PLATE_CBORE_DEPTH = 7.0  # leaves 5 mm plate under bolt head; head top sits 0.6 mm below plate top
PLATE_M8_POS = [(-35.0, -68.0), (-35.0, 68.0), (35.0, -68.0), (35.0, 68.0)]
PLATE_M8_D = 9.0

# Fastener stack (global Z, base plate bottom = 0)
FOOT_TOP_Z = PLATE_T + UCP_FOOT_T      # 26.0
WASHER_T = 2.0                         # ISO 7089-10
WASHER_Z0 = FOOT_TOP_Z
WASHER_Z1 = FOOT_TOP_Z + WASHER_T      # 28.0
NUT_H = 8.4                            # ISO 4032 M10
NUT_Z0 = WASHER_Z1
NUT_Z1 = NUT_Z0 + NUT_H                # 36.4
BOLT_L = 45.0                          # ISO 4017 M10 x 45
BOLT_HEAD_K = 6.4
BOLT_AF = 16.0
NUT_AF = 16.0
WASHER_OD = 20.0
WASHER_ID = 10.5

# Part numbers / files
P_PLATE = os.path.join(PARTS, "SBA-001_Base_Plate.ipt")
P_SHAFT = os.path.join(PARTS, "SBA-002_Shaft.ipt")
P_PULLEY = os.path.join(PARTS, "SBA-003_Pulley.ipt")
P_KEY = os.path.join(PARTS, "SBA-004_Parallel_Key_6x6x25.ipt")
P_RING = os.path.join(PARTS, "SBA-005_Retaining_Ring_DIN471_20x1.2.ipt")
P_UCP = os.path.join(PARTS, "SBA-006_Bearing_Unit_UCP204_Envelope.ipt")
P_BOLT = os.path.join(PARTS, "SBA-007_Hex_Bolt_ISO4017_M10x45.ipt")
P_NUT = os.path.join(PARTS, "SBA-008_Hex_Nut_ISO4032_M10.ipt")
P_WASHER = os.path.join(PARTS, "SBA-009_Washer_ISO7089_10.ipt")

IAM = os.path.join(ASSY, "SBA-100_Shaft_Bearing_Assembly.iam")

# ----------------------------------------------------------------------------
def P2(app, x_mm, y_mm):
    return app.TransientGeometry.CreatePoint2d(mm(x_mm), mm(y_mm))


def P3(app, x_mm, y_mm, z_mm):
    return app.TransientGeometry.CreatePoint(mm(x_mm), mm(y_mm), mm(z_mm))


def sb_param(doc, name, expression, unit=None):
    """Create or update a user parameter (Inventor 2027 AddByExpression API)."""
    up = doc.ComponentDefinition.Parameters.UserParameters
    if unit is None:
        unit = "deg" if "deg" in expression else ("mm" if "mm" in expression else "")
    try:
        p = up.Item(name)
        p.Expression = expression
        return p
    except Exception:
        pass
    return up.AddByExpression(name, expression, unit)


def set_units(doc):
    try:
        doc.UnitsOfMeasure.LengthUnits = C.kMillimeterLengthUnits
    except Exception as e:
        print("units warn", str(e)[:80])


def ensure_custom_material(doc, comp, base_mat, new_name, density=7.85, E=210.0, nu=0.30,
                           yield_s=430.0, uts=650.0, expansion=None, note=None):
    """Assign a document-local copy of a library material with specified properties.
    Units follow Inventor API: density g/cm3, E GPa, strengths MPa, expansion 1/K."""
    ms = doc.Materials
    # remove old local copies with same name? find existing.
    found = None
    for i in range(1, ms.Count + 1):
        m = ms.Item(i)
        if m.Name == new_name:
            found = m
            break
    if found is None:
        comp.Material = ms.Item(base_mat)
        found = comp.Material.Copy(new_name)
        try:
            found.Density = density
            found.YoungsModulus = E
            found.PoissonsRatio = nu
            found.YieldStrength = yield_s
            found.UltimateTensileStrength = uts
            if expansion is not None:
                found.LinearExpansion = expansion
        except Exception as e:
            print("  custom material property warn:", str(e)[:120])
        try:
            found.Comment = note or ""
        except Exception:
            pass
    comp.Material = found
    return comp.Material


def assign_lib_material(doc, comp, name):
    comp.Material = doc.Materials.Item(name)
    return comp.Material


def set_iprops(doc, title, partno, desc, author="Taha", rev="A", designer="Taha", checked_by=""):
    sets = {}
    for nm in ("Inventor Summary Information", "Design Tracking Properties", "Inventor Document Summary Information"):
        try:
            sets[nm] = doc.PropertySets.Item(nm)
        except Exception:
            pass
    def put(setname, key, val):
        try:
            ps = sets.get(setname)
            if ps is None:
                return
            ps.Item(key).Value = val
        except Exception as e:
            print(f"  iProp warn {setname}/{key}: {str(e)[:60]}")
    put("Inventor Summary Information", "Title", title)
    put("Inventor Summary Information", "Author", author)
    put("Inventor Summary Information", "Revision Number", rev)
    put("Inventor Summary Information", "Comment", "Designer: %s" % designer)
    put("Design Tracking Properties", "Part Number", partno)
    put("Design Tracking Properties", "Description", desc)
    # try design tracking 'Designer' / 'Checked By' when present
    for key, val in (("Designer", designer), ("Checked By", checked_by), ("Created By", author)):
        try:
            ps = sets.get("Design Tracking Properties")
            if ps is not None:
                ps.Item(key).Value = val
        except Exception:
            pass


def fully_constrain(sk, entities=None):
    """Ground the given sketch entities (and if needed all sketch points) to remove DOF.
    Note: Inventor 2027 COM wrapper here lacks linear sketch dimensions and diameter dims + ground
    can over-constrain; ground constraints are used to reach a fully constrained sketch (status 51713)."""
    for e in (entities or []):
        try:
            sk.GeometricConstraints.AddGround(e)
        except Exception as ex:
            print("  ground warn", str(ex)[:60])
    try:
        sk.Solve()
    except Exception:
        pass
    st = sk.ConstraintStatus
    if st != 51713:
        # ground all sketch points / lines / arcs / circles as fallback
        try:
            for i in range(1, sk.SketchPoints.Count + 1):
                try:
                    sk.GeometricConstraints.AddGround(sk.SketchPoints.Item(i))
                except Exception:
                    pass
            sk.Solve()
            st = sk.ConstraintStatus
        except Exception:
            pass
    print("  sketch '%s' status=%s (51713=fully constrained) health=%s" % (
        sk.Name, st, getattr(sk, "HealthStatus", "?")))
    return st == 51713


def slot_loop(app, sk, cx, cy, overall_len, width, horizontal=True):
    """Closed obround slot loop built from 2 lines + 2 arcs with merged endpoints.
    overall_len includes the two end radii; width is the slot width."""
    r = width / 2.0
    h = overall_len / 2.0 - r      # half distance between arc centres
    if horizontal:
        pieces = [
            ("L", (cx - h, cy - r), (cx + h, cy - r)),
            ("A", (cx + h, cy), r, -90.0, 180.0),
            ("L", (cx + h, cy + r), (cx - h, cy + r)),
            ("A", (cx - h, cy), r, 90.0, 180.0),
        ]
    else:
        pieces = [
            ("L", (cx + r, cy - h), (cx + r, cy + h)),
            ("A", (cx, cy + h), r, 0.0, 180.0),
            ("L", (cx - r, cy + h), (cx - r, cy - h)),
            ("A", (cx, cy - h), r, 180.0, 180.0),
        ]
    return sketch_pieces(app, sk, pieces)


def cut_through_x_from_left(app, comp, x_start, sketch_name, draw_fn):
    """Create sketch on YZ-offset plane at x_start and cut through all in +X."""
    wp = offset_workplane(comp, "YZ", x_start, name=sketch_name + "_Plane")
    sk = add_sketch_on_plane(comp, wp, sketch_name)
    draw_fn(sk)
    return sk


def sketch_lines(sk):
    return [sk.SketchLines.Item(i) for i in range(1, sk.SketchLines.Count + 1)]


def add_obround_slot_closed(app, sk, cx, cy, length, width, horizontal=True):
    """Closed obround slot made of 2 lines + 2 semicircle arcs (center/start/end)."""
    r = width / 2.0
    half = length / 2.0
    if horizontal:
        xl, xr = cx - half + r, cx + half - r
        l_top = line_mm(app, sk, xl, cy + r, xr, cy + r)
        l_bot = line_mm(app, sk, xr, cy - r, xl, cy - r)
        a_r = arc_mm(app, sk, xr, cy, r, -90, 90)
        a_l = arc_mm(app, sk, xl, cy, r, 90, 270)
    else:
        yb, yt = cy - half + r, cy + half - r
        l_left = line_mm(app, sk, cx - r, yt, cx - r, yb)
        l_right = line_mm(app, sk, cx + r, yb, cx + r, yt)
        a_t = arc_mm(app, sk, cx, yt, r, 180, 360)
        a_b = arc_mm(app, sk, cx, yb, r, 0, 180)
    return [sk.SketchLines.Item(i) for i in range(1, sk.SketchLines.Count + 1)], \
           [sk.SketchArcs.Item(i) for i in range(1, sk.SketchArcs.Count + 1)]


def save_part(doc, comp, path, preview=None, cam=(1.0, -1.0, 0.8)):
    save_doc(doc, path)
    info = status(comp, os.path.basename(path))
    if preview:
        try:
            app = doc.Application
            doc.Activate()
            iso_view(app, cam)
            save_view_image(app, preview, 1400, 900)
        except Exception as e:
            print("  preview warn", str(e)[:100])
    return info


def euler_from_occ(occ):
    return occ.Transformation


def axes(occ):
    """Return origin (mm) and axis vectors of occurrence transformation."""
    tr = occ.Transformation
    o = (tr.Translation.X * 10, tr.Translation.Y * 10, tr.Translation.Z * 10)
    return o
