# -*- coding: utf-8 -*-
"""Inspect SBA native state: parts (material, mass, volume, range, feature health), assembly
(occurrences, constraints, BOM, interference, mass), and both presentation files."""
import sys, os, json, time
sys.path.insert(0, r"<WORKSPACE>\scripts\shaft_bearing")
from sb_common import *

close_all(app, skip_save=True)

out = {"parts": [], "assembly": {}, "presentations": []}

part_files = [P_PLATE, P_SHAFT, P_PULLEY, P_KEY, P_RING, P_UCP, P_BOLT, P_NUT, P_WASHER]
for pf in part_files:
    d = open_doc(app, pf, True)
    cd = d.ComponentDefinition
    rb = cd.RangeBox
    mp = cd.MassProperties
    feats = []
    bad = []
    try:
        for i in range(1, cd.Features.Count + 1):
            f = cd.Features.Item(i)
            hs = getattr(f, "HealthStatus", None)
            feats.append((f.Name, getattr(f, "Type", "?"), hs))
            if hs is not None and hs != 11778 and hs != 0:
                bad.append((f.Name, hs))
    except Exception as e:
        feats.append(("ERR", str(e)[:80], None))
    # sketches
    sks = []
    for i in range(1, cd.Sketches.Count + 1):
        sk = cd.Sketches.Item(i)
        sks.append((sk.Name, getattr(sk, "ConstraintStatus", None)))
    params = []
    try:
        for p in cd.Parameters.UserParameters:
            params.append((p.Name, p.Expression))
    except Exception as e:
        params.append(("ERR", str(e)[:60]))
    ir = d.PropertySets.Item("Design Tracking Properties")
    info = {
        "part": os.path.basename(pf), "partno": ir.Item("Part Number").Value, "desc": ir.Item("Description").Value,
        "material": cd.Material.Name, "density": getattr(cd.Material, "Density", None),
        "mass_kg": round(mp.Mass, 4), "vol_cm3": round(mp.Volume, 3),
        "range_mm": [round(rb.MinPoint.X * 10, 2), round(rb.MinPoint.Y * 10, 2), round(rb.MinPoint.Z * 10, 2),
                     round(rb.MaxPoint.X * 10, 2), round(rb.MaxPoint.Y * 10, 2), round(rb.MaxPoint.Z * 10, 2)],
        "n_features": len(feats), "features": [f[0] for f in feats], "bad_features": bad,
        "sketches": [(s[0], s[1]) for s in sks], "params": params,
        "dirty": d.Dirty,
    }
    out["parts"].append(info)
    print("\nPART", info["part"], "| mat:", info["material"], "d=", info["density"], "| mass", info["mass_kg"],
          "kg | vol", info["vol_cm3"], "cm3")
    print("  range:", info["range_mm"])
    print("  features:", info["features"], "bad:", bad)
    print("  sketches:", info["sketches"])
    print("  params:", params)
    d.Close(True)

# ---- assembly
d = open_doc(app, IAM, True)
cd = cast(d, "AssemblyDocument").ComponentDefinition
rb = cd.RangeBox
mp = cd.MassProperties
print("\nASSEMBLY mass %.4f kg vol %.2f cm3 range %s" % (
    mp.Mass, mp.Volume,
    [round(rb.MinPoint.X * 10, 2), round(rb.MinPoint.Y * 10, 2), round(rb.MinPoint.Z * 10, 2),
     round(rb.MaxPoint.X * 10, 2), round(rb.MaxPoint.Y * 10, 2), round(rb.MaxPoint.Z * 10, 2)]))
occs = []
for i in range(1, cd.Occurrences.Count + 1):
    o = cd.Occurrences.Item(i)
    tr = o.Transformation
    occs.append({"name": o.Name, "ref": os.path.basename(o.ReferencedDocumentDescriptor.FullDocumentName),
                 "grounded": o.Grounded, "suppressed": getattr(o, "Suppressed", None),
                 "origin_mm": [round(tr.Translation.X * 10, 3), round(tr.Translation.Y * 10, 3), round(tr.Translation.Z * 10, 3)]})
    print("  OCC %-24s %-45s grounded=%s origin=%s" % (o.Name, occs[-1]["ref"], o.Grounded, occs[-1]["origin_mm"]))
cons = []
for i in range(1, cd.Constraints.Count + 1):
    c = cd.Constraints.Item(i)
    cons.append({"name": c.Name, "type": c.Type, "health": c.HealthStatus,
                 "suppressed": getattr(c, "Suppressed", None)})
    print("  CON %-48s type=%-4s health=%s supp=%s" % (c.Name, c.Type, c.HealthStatus, getattr(c, "Suppressed", None)))
badc = [c for c in cons if c["health"] != 11778]
print("  constraints:", len(cons), "bad:", badc)
# interference
res_list = []
try:
    col = app.TransientObjects.CreateObjectCollection()
    for i in range(1, cd.Occurrences.Count + 1):
        col.Add(cd.Occurrences.Item(i))
    res = cd.AnalyzeInterference(col, None)
    for i in range(1, res.Count + 1):
        r = res.Item(i)
        names = [r.Occurrences.Item(j).Name for j in range(1, r.Occurrences.Count + 1)]
        res_list.append({"vol_cm3": r.Volume, "between": names})
    print("  interference:", res.Count, res_list)
except Exception as e:
    print("  interference ERR", repr(e)[:160])

# BOM
bom = []
try:
    b = cd.BOM
    for i in range(1, b.BOMViews.Count + 1):
        v = b.BOMViews.Item(i)
        print("  BOM view:", v.Name, "rows", v.BOMRows.Count)
    v = b.BOMViews.Item("Structured")
    for i in range(1, v.BOMRows.Count + 1):
        r = v.BOMRows.Item(i)
        cr = r.ComponentDefinition.Document
        pn = r.PartNumber; q = r.ItemQuantity; desc = r.Description
        bom.append({"row": i, "partno": pn, "qty": q, "desc": desc, "file": os.path.basename(cr.FullFileName) if cr else None,
                    "bomstruct": getattr(r, "BOMStructure", None), "item": getattr(r, "ItemNumber", None)})
        print("  BOMROW", i, pn, q, desc, os.path.basename(cr.FullFileName) if cr else None)
except Exception as e:
    print("  BOM ERR", repr(e)[:200])

out["assembly"] = {"occs": occs, "constraints": cons, "bad_constraints": badc, "interference": res_list, "bom": bom,
                   "mass_kg": round(mp.Mass, 4), "vol_cm3": round(mp.Volume, 2)}
d.Close(True)

# ---- presentations
for ipn in [os.path.join(PRES, "SBA-100_Exploded_View.ipn"), os.path.join(ANIM, "SBA-100_Shaft_Bearing_Assembly.ipn")]:
    try:
        pd = cast(app.Documents.Open(ipn, True), "PresentationDocument")
        pc = pd.ComponentDefinition
        info = {"file": os.path.basename(ipn), "sequences": pc.Sequences.Count}
        for si in range(1, pc.Sequences.Count + 1):
            sq = pc.Sequences.Item(si)
            print("\nPRES", os.path.basename(ipn), "seq", sq.Name, "tweaks", sq.Tweaks.Count, "dur?", getattr(sq, "Duration", None))
            tw = []
            for ti in range(1, sq.Tweaks.Count + 1):
                t = sq.Tweaks.Item(ti)
                tw.append((t.Name, getattr(t, "Time", None)))
            print("  tweaks:", tw[:40])
            info.setdefault("tweaks", []).append(tw)
        out["presentations"].append(info)
        pd.Close(True)
    except Exception as e:
        print("PRES ERR", ipn, repr(e)[:200])

with open(os.path.join(REPORT, "_inspect_state.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1, ensure_ascii=False, default=str)
print("\nWROTE", os.path.join(REPORT, "_inspect_state.json"))
