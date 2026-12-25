# -*- coding: utf-8 -*-
"""Build SBA-100 assembly with real assembly constraints (Inventor 2027)."""
import sys, os, math, traceback
sys.path.insert(0, r"<WORKSPACE>\scripts\shaft_bearing")
from sb_common import *

close_all(app, skip_save=True)
asm = new_assembly(app)
asm.UnitsOfMeasure.LengthUnits = C.kMillimeterLengthUnits
ac = asm.ComponentDefinition
tg_ = app.TransientGeometry


def M(origin_mm, ax=((1,0,0),(0,1,0),(0,0,1))):
    m = tg_.CreateMatrix()
    m.SetCoordinateSystem(P3(app, *origin_mm), tg_.CreateVector(*ax[0]), tg_.CreateVector(*ax[1]), tg_.CreateVector(*ax[2]))
    return m


def place(path, name, origin_mm, ground=False, ax=((1,0,0),(0,1,0),(0,0,1))):
    occ = ac.Occurrences.Add(path, M(origin_mm, ax))
    occ.Name = name
    if ground:
        occ.Grounded = True
    return occ


def opendef(path):
    return cast(app.Documents.Open(path, False), "PartDocument").ComponentDefinition


def origin_of(occ):
    tr = occ.Transformation
    return (round(tr.Translation.X * 10, 3), round(tr.Translation.Y * 10, 3), round(tr.Translation.Z * 10, 3))


def wp(occ, pdef, idx):
    return occ.CreateGeometryProxy(pdef.WorkPlanes.Item(idx))


def ax(occ, pdef):
    return occ.CreateGeometryProxy(pdef.WorkAxes.Item(1))


def health(c):
    try:
        return c.HealthStatus
    except Exception:
        return "?"


CONSTRAINTS = []


def flush(ent1, ent2, offset_mm, name):
    c = ac.Constraints.AddFlushConstraint(ent1, ent2, mm(offset_mm))
    c.Name = name
    CONSTRAINTS.append(c)
    return c


def mate(ent1, ent2, offset_mm, name):
    c = ac.Constraints.AddMateConstraint(ent1, ent2, mm(offset_mm))
    c.Name = name
    CONSTRAINTS.append(c)
    return c


# ----------------------------------------------------------------------------
# 1) Place components at nominal positions and ground the base plate
# ----------------------------------------------------------------------------
plate = place(P_PLATE, "01_Base_Plate", (0, 0, 0), ground=True)
ucp_a = place(P_UCP, "02a_Bearing_UCP204_A", (-BEARING_X, 0, AXIS_Z))
ucp_b = place(P_UCP, "02b_Bearing_UCP204_B", (BEARING_X, 0, AXIS_Z))
shaft = place(P_SHAFT, "03_Shaft", (0, 0, AXIS_Z))
pulley = place(P_PULLEY, "04_Pulley_SPA", (PULLEY_XC, 0, AXIS_Z))
ring_xc = (GROOVE_X0 + GROOVE_X1) / 2.0     # -134.65
key = place(P_KEY, "05_Parallel_Key", (KEY_XC, 0, AXIS_Z + KEY_BOTTOM_Z))
ring = place(P_RING, "06_Retaining_Ring", (ring_xc, 0, AXIS_Z))

bolts, washers, nuts = [], [], []
for k, (hx, hy) in enumerate(PLATE_M10_POS, 1):
    bolts.append(place(P_BOLT, "07_Bolt_M10x45_%d" % k, (hx, hy, 0.0)))
    washers.append(place(P_WASHER, "08_Washer_M10_%d" % k, (hx, hy, WASHER_Z0)))
    nuts.append(place(P_NUT, "09_Nut_M10_%d" % k, (hx, hy, NUT_Z0)))

pdef = opendef(P_PLATE); udef = opendef(P_UCP); sdef = opendef(P_SHAFT); pldef = opendef(P_PULLEY)
kdef = opendef(P_KEY); rdef = opendef(P_RING); bdef = opendef(P_BOLT); wdef = opendef(P_WASHER); ndef = opendef(P_NUT)

print("Occurrences placed:", ac.Occurrences.Count)

# ----------------------------------------------------------------------------
# 2) UCP204 units: foot bottom on plate top (Z=12); centres at (+/-80, 0)
#    Unit local origin = bore axis centre. Flush offset sign: Flush(part plane, asm plane, d)
#    moves part origin to coordinate = -d along the shared + axis (verified by probe).
# ----------------------------------------------------------------------------
for tag, occ, x_target in (("A", ucp_a, -BEARING_X), ("B", ucp_b, BEARING_X)):
    c1 = flush(wp(occ, udef, 3), ac.WorkPlanes.Item(3), -AXIS_Z, "UCP_%s_FootSeat_on_Plate_Z12" % tag)   # XY plane -> Z=45.3 (foot bottom Z=12)
    c2 = flush(wp(occ, udef, 2), ac.WorkPlanes.Item(2), 0.0, "UCP_%s_Centre_Y0" % tag)                  # XZ plane -> Y=0
    c3 = flush(wp(occ, udef, 1), ac.WorkPlanes.Item(1), -x_target, "UCP_%s_Position_X%+g" % (tag, x_target))  # YZ plane -> X=x_target
    print("UCP_%s ->" % tag, origin_of(occ), [health(c) for c in (c1, c2, c3)])

# ----------------------------------------------------------------------------
# 3) Shaft: coaxial with bearing unit A bore axis; axial position X=0 -> 1 rotational DOF
# ----------------------------------------------------------------------------
c = mate(ax(shaft, sdef), ax(ucp_a, udef), 0.0, "SHAFT_Coaxial_with_UCP_A_Bore")
print("after shaft coax:", origin_of(shaft), health(c))
c = flush(wp(shaft, sdef, 1), ac.WorkPlanes.Item(1), 0.0, "SHAFT_Axial_Position_X0")
print("after shaft axial:", origin_of(shaft), health(c))

# ----------------------------------------------------------------------------
# 4) Key: fixed to shaft in keyway (bottom on floor Z=+6.5; sides Y=0; axial X=-119)
# ----------------------------------------------------------------------------
c1 = flush(wp(key, kdef, 3), wp(shaft, sdef, 3), -KEY_BOTTOM_Z, "KEY_Seat_on_Shaft_Keyway_Floor")
print("after key Z:", origin_of(key), health(c1))
c2 = flush(wp(key, kdef, 1), wp(shaft, sdef, 1), -KEY_XC, "KEY_Centre_X%+g" % KEY_XC)
print("after key X:", origin_of(key), health(c2))
c3 = flush(wp(key, kdef, 2), wp(shaft, sdef, 2), 0.0, "KEY_Centre_Y0")
print("after key Y:", origin_of(key), health(c3))

# ----------------------------------------------------------------------------
# 5) Pulley: coaxial with shaft, axial stop on collar face X=-104, keyed orientation
# ----------------------------------------------------------------------------
c1 = mate(ax(pulley, pldef), ax(shaft, sdef), 0.0, "PULLEY_Coaxial_with_Shaft")
print("after pulley coax:", origin_of(pulley), origin_of(shaft), health(c1))
c2 = flush(wp(pulley, pldef, 1), wp(shaft, sdef, 1), -PULLEY_XC, "PULLEY_Axial_Stop_on_Collar")
print("after pulley axial:", origin_of(pulley), origin_of(shaft), health(c2))
c3 = flush(wp(pulley, pldef, 2), wp(shaft, sdef, 2), 0.0, "PULLEY_Keyed_Angular_Orientation")
print("after pulley angular:", origin_of(pulley), health(c3))

# ----------------------------------------------------------------------------
# 6) Retaining ring in groove X=-134.65; locks pulley axially
# ----------------------------------------------------------------------------
c1 = mate(ax(ring, rdef), ax(shaft, sdef), 0.0, "RING_Coaxial_with_Shaft")
print("after ring coax:", origin_of(ring), health(c1))
c2 = flush(wp(ring, rdef, 1), wp(shaft, sdef, 1), -ring_xc, "RING_Axial_in_Groove")
print("after ring axial:", origin_of(ring), health(c2))
c3 = flush(wp(ring, rdef, 2), wp(shaft, sdef, 2), 0.0, "RING_Angular_Lock")
print("after ring angular:", origin_of(ring), health(c3))

# ----------------------------------------------------------------------------
# 7) Fasteners: 3-plane (3-2-1) constraints relative to assembly origin planes
# ----------------------------------------------------------------------------
for k, (hx, hy) in enumerate(PLATE_M10_POS, 1):
    b = bolts[k-1]
    flush(wp(b, bdef, 3), ac.WorkPlanes.Item(3), 0.0, "BOLT_%d_Head_Under_Plate_Z0" % k)
    flush(wp(b, bdef, 2), ac.WorkPlanes.Item(2), -hy, "BOLT_%d_Position_Y%+g" % (k, hy))
    flush(wp(b, bdef, 1), ac.WorkPlanes.Item(1), -hx, "BOLT_%d_Position_X%+g" % (k, hx))
    w = washers[k-1]
    flush(wp(w, wdef, 3), ac.WorkPlanes.Item(3), -WASHER_Z0, "WASHER_%d_Seat_on_Foot_Top_Z%g" % (k, WASHER_Z0))
    flush(wp(w, wdef, 2), ac.WorkPlanes.Item(2), -hy, "WASHER_%d_Position_Y%+g" % (k, hy))
    flush(wp(w, wdef, 1), ac.WorkPlanes.Item(1), -hx, "WASHER_%d_Position_X%+g" % (k, hx))
    n = nuts[k-1]
    flush(wp(n, ndef, 3), ac.WorkPlanes.Item(3), -NUT_Z0, "NUT_%d_Seat_on_Washer_Z%g" % (k, NUT_Z0))
    flush(wp(n, ndef, 2), ac.WorkPlanes.Item(2), -hy, "NUT_%d_Position_Y%+g" % (k, hy))
    flush(wp(n, ndef, 1), ac.WorkPlanes.Item(1), -hx, "NUT_%d_Position_X%+g" % (k, hx))
    print("fastener %d (%+.1f,%+.1f): bolt %s washer %s nut %s" % (
        k, hx, hy, origin_of(b), origin_of(w), origin_of(n)))

# ----------------------------------------------------------------------------
# 8) Report constraints, check health
# ----------------------------------------------------------------------------
print("\n--- CONSTRAINT LIST (%d) ---" % ac.Constraints.Count)
bad = []
for c in ac.Constraints:
    try:
        h = c.HealthStatus
    except Exception:
        h = "?"
    if h != 11778:
        bad.append((c.Name, h))
    print("  %-50s type=%-4s health=%s" % (c.Name, c.Type, h))
print("non-OK constraints:", bad)

print("\n--- OCCURRENCE ORIGINS (mm) ---")
for o in ac.Occurrences:
    print("  %-26s %s  grounded=%s" % (o.Name, origin_of(o), getattr(o, "Grounded", "?")))

# close helper part docs
for dpath in (P_PLATE, P_UCP, P_SHAFT, P_PULLEY, P_KEY, P_RING, P_BOLT, P_WASHER, P_NUT):
    try:
        for i in range(1, app.Documents.Count + 1):
            d = app.Documents.Item(i)
            if os.path.normcase(d.FullFileName or "") == os.path.normcase(dpath) and d is not asm:
                pass
    except Exception:
        pass

# ----------------------------------------------------------------------------
# 9) Interference analysis
# ----------------------------------------------------------------------------
try:
    col = app.TransientObjects.CreateObjectCollection()
    for i in range(1, ac.Occurrences.Count + 1):
        col.Add(ac.Occurrences.Item(i))
    res = ac.AnalyzeInterference(col, None)
    print("\n--- INTERFERENCE RESULTS:", res.Count, "---")
    for i in range(1, res.Count + 1):
        r = res.Item(i)
        try:
            names = [r.Occurrences.Item(j).Name for j in range(1, r.Occurrences.Count + 1)]
        except Exception:
            names = ["?"]
        print("  #%d vol=%.6f cm3  %s" % (i, r.Volume, " / ".join(names)))
except Exception as e:
    print("interference check FAIL:", repr(e)[:200])

# ----------------------------------------------------------------------------
# 10) iProperties, previews, save
# ----------------------------------------------------------------------------
set_iprops(asm, "Shaft-Bearing Assembly SBA-100", "SBA-100",
           "Shaft + SPA pulley + 2x UCP204 pillow blocks + base plate SBA-001", author="Taha", rev="A", designer="Taha")

for fn, direction, up, w, h in [
    ("10_Assembly_iso.png", (1.0, -1.0, 0.65), (0, 0, 1), 1600, 1100),
    ("10_Assembly_front.png", (0.0001, -1.0, 0.02), (0, 0, 1), 1600, 1000),
    ("10_Assembly_top.png", (0.0001, -0.0001, 1.0), (0, 1, 0), 1600, 1100),
]:
    try:
        iso_view(app, direction, up=up)
        save_view_image(app, os.path.join(PREVIEW, fn), w, h)
    except Exception as e:
        print("view warn", fn, str(e)[:100])

iso_view(app, (1.0, -1.0, 0.65), up=(0, 0, 1))
save_doc(asm, IAM)
print("SAVED", IAM)
print("ASSEMBLY BUILD DONE")
