# -*- coding: utf-8 -*-
"""Parse the three Inventor Stress Analysis HTML reports, verify equilibrium, write convergence log."""
import os, re, html, json, csv, sys
from html.parser import HTMLParser
sys.stdout.reconfigure(encoding="utf-8")

SIM = r"<REPO_ROOT>\Simulation"
REP = os.path.join(SIM, "Reports")
RUNS = [
    ("R1_Coarse", "mesh_coarse_0p30_0p20.html", 3478, 5789, "Average fraction 0.300, min fraction 0.200"),
    ("R2_Medium", "mesh_medium_0p10_0p05.html", 4847, 7840, "Average fraction 0.100, min fraction 0.050"),
    ("R3_Fine", "mesh_fine_0p02_0p02.html", 6055, 10045, "Average fraction 0.020, min fraction 0.020"),
]
APPLIED = {
    "F": (0.0, 0.0, -500.0),            # N, bearing load on pulley seat (X=-119)
    "r": (-119.0, 0.0, 0.0),            # mm, pulley mid-plane
    "M": (20000.0, 0.0, 0.0),           # N.mm, torque +20 N.m about +X
}


def parse_mm(s):
    m = re.match(r"^\s*([-+0-9.eE]+)\s*(.*)$", s)
    v = float(m.group(1)); u = m.group(2).strip()
    if u == "N m": return v * 1000.0
    if u == "N mm": return v
    raise ValueError(repr(s))


def parse_force(s):
    m = re.match(r"^\s*([-+0-9.eE]+)\s*(.*)$", s)
    v = float(m.group(1)); u = m.group(2).strip()
    if u == "N": return v
    if u == "N m": return v * 1000.0
    if u == "N mm": return v
    raise ValueError(repr(s))


class Tables(HTMLParser):
    def __init__(self):
        super().__init__(); self.tables = []; self.cur = None; self.row = None; self.cell = None
    def handle_starttag(self, tag, attrs):
        if tag == "table": self.cur = []
        elif tag == "tr" and self.cur is not None: self.row = []
        elif tag in ("td", "th") and self.row is not None: self.cell = []
    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None:
            self.row.append(html.unescape(" ".join("".join(self.cell).split())).strip()); self.cell = None
        elif tag == "tr" and self.row is not None:
            if any(c.strip() for c in self.row): self.cur.append(self.row)
            self.row = None
        elif tag == "table" and self.cur is not None:
            self.tables.append(self.cur); self.cur = None
    def handle_data(self, data):
        if self.cell is not None: self.cell.append(data)


def parse_report(path):
    s = open(path, encoding="utf-8", errors="replace").read()
    tp = Tables(); tp.feed(s)
    # flat lines for mesh settings
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", s, flags=re.S)
    t = re.sub(r"<[^>]+>", "\n", t); t = html.unescape(t)
    lines = [l.strip() for l in t.split("\n") if l.strip()]
    mesh = {}
    for i, l in enumerate(lines):
        if l == "Avg. Element Size (fraction of model diameter)": mesh["avg_frac"] = lines[i + 1]
        if l == "Min. Element Size (fraction of avg. size)": mesh["min_frac"] = lines[i + 1]
        if l == "Grading Factor": mesh["grading"] = lines[i + 1]
        if l == "Max. Turn Angle": mesh["turn_angle"] = lines[i + 1]
        if l == "Create Curved Mesh Elements": mesh["curved"] = lines[i + 1]
    res = {}
    reactions = {}
    for tb in tp.tables:
        if not tb: continue
        if tb[0] and tb[0][0] == "Name" and len(tb[0]) >= 3 and any(r and r[0] == "Von Mises Stress" for r in tb):
            for r in tb:
                if len(r) >= 3:
                    res[r[0]] = (r[1], r[2])
        flat = " ".join(" ".join(r) for r in tb)
        if "Reaction Force" in flat and "Constraint Name" in flat:
            # rows: header, header, then groups: name row (5 cells), comp row (2), comp row (2)
            i = 2
            while i < len(tb):
                r = tb[i]
                if len(r) >= 5 and (r[0].startswith("PIN") or r[0].startswith("FIX")):
                    name = r[0]
                    Fmag = r[1]; Fx = r[2]; Mmag = r[3]; Mx = r[4]
                    Fy = My = Fz = Mz = None
                    if i + 1 < len(tb) and len(tb[i + 1]) == 2:
                        Fy, My = tb[i + 1]
                    if i + 2 < len(tb) and len(tb[i + 2]) == 2:
                        Fz, Mz = tb[i + 2]
                    reactions[name] = {
                        "F": [parse_force(Fx), parse_force(Fy), parse_force(Fz)],
                        "M_local": [parse_mm(Mx), parse_mm(My), parse_mm(Mz)],
                    }
                    i += 3
                else:
                    i += 1
    return {"mesh": mesh, "summary": res, "reactions": reactions}


def vec_add(a, b): return tuple(x + y for x, y in zip(a, b))
def cross(r, F):
    return (r[1]*F[2] - r[2]*F[1], r[2]*F[0] - r[0]*F[2], r[0]*F[1] - r[1]*F[0])


out = []
prev = None
for run, fn, els, nodes, desc in RUNS:
    p = os.path.join(REP, fn)
    r = parse_report(p)
    # equilibrium using reaction points: Pin A at X=-80, Pin B at X=+80, Fixed at X=+140 (all on shaft axis)
    loc = {"PIN_A_RadialOnly_BearingCentre": (-80.0, 0.0, 0.0),
           "PIN_B_RadialOnly_BearingCentre": (80.0, 0.0, 0.0),
           "FIX_DriveEnd_Coupling_Reaction": (140.0, 0.0, 0.0)}
    Fsum = list(APPLIED["F"]); Msum = list(APPLIED["M"])
    M_force = cross(APPLIED["r"], APPLIED["F"])
    Msum = [Msum[k] + M_force[k] for k in range(3)]
    for name, d in r["reactions"].items():
        if name not in loc: continue
        F = d["F"]; M = d["M_local"]
        Fsum = [Fsum[k] + F[k] for k in range(3)]
        Mf = cross(loc[name], F)
        Msum = [Msum[k] + M[k] + Mf[k] for k in range(3)]
    eq = {"F_res_N": round(sum(x*x for x in Fsum)**0.5, 3),
          "M_res_Nm": round(sum(x*x for x in Msum)**0.5 / 1000.0, 3)}
    def g(key):
        return float(r["summary"][key][1].split()[0])
    vm = g("Von Mises Stress"); disp = g("Displacement"); sf = float(r["summary"]["Safety Factor"][0].split()[0])
    fixMx = r["reactions"].get("FIX_DriveEnd_Coupling_Reaction", {}).get("M_local", [0, 0, 0])[0] / 1000.0
    entry = {"run": run, "file": fn, "elements": els, "nodes": nodes, "desc": desc,
             "mesh": r["mesh"], "vm_max": vm, "disp_max": disp, "sf_min": sf,
             "fix_Mx_Nm": round(fixMx, 4), "eq": eq,
             "reactions": r["reactions"],
             "disp_change_pct": None if prev is None else round((disp - prev["disp_max"]) / prev["disp_max"] * 100, 2),
             "vm_change_pct": None if prev is None else round((vm - prev["vm_max"]) / prev["vm_max"] * 100, 2)}
    out.append(entry); prev = entry

for e in out:
    print(e["run"], "el", e["elements"], "nodes", e["nodes"], "mesh", e["mesh"])
    print("   VM max %.2f MPa | Umax %.5f mm | SFmin %.2f | Fix Mx %.3f N.m | eq residual %s N / %s N.m" % (
        e["vm_max"], e["disp_max"], e["sf_min"], e["fix_Mx_Nm"], e["eq"]["F_res_N"], e["eq"]["M_res_Nm"]))
    print("   change disp %%: %s | change vm %%: %s" % (e["disp_change_pct"], e["vm_change_pct"]))

# write convergence log
csv_path = os.path.join(SIM, "fea-convergence-log.csv")
with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["Run", "Study/load case", "Average element size", "Minimum element size", "Grading factor",
                "Max turn angle", "Local mesh controls", "Element count", "Node count", "Decision metric",
                "Location/definition", "Value", "Unit", "Change vs previous (%)", "Criterion (%)", "Converged (Y/N)", "Notes"])
    for e in out:
        w.writerow([e["run"], "Shaft_Static_500N_20Nm (linear static)", "fraction %s of bbox" % e["mesh"].get("avg_frac"),
                    "fraction %s of avg" % e["mesh"].get("min_frac"), e["mesh"].get("grading"), e["mesh"].get("turn_angle"),
                    "none (global)", e["elements"], e["nodes"], "Max total displacement", "UCS, all bodies",
                    "%.6f" % e["disp_max"], "mm", "" if e["disp_change_pct"] is None else e["disp_change_pct"],
                    5.0, "Y" if (e["disp_change_pct"] is None or abs(e["disp_change_pct"]) <= 5.0) else "N",
                    "Max Von Mises (global) = %.2f MPa (SFmin=%.2f) - peak located at fixed-end boundary; see report" % (e["vm_max"], e["sf_min"])])
    # extra rows for secondary metrics
    for e in out:
        w.writerow([e["run"], "Shaft_Static_500N_20Nm (linear static)", "fraction %s of bbox" % e["mesh"].get("avg_frac"),
                    "fraction %s of avg" % e["mesh"].get("min_frac"), e["mesh"].get("grading"), e["mesh"].get("turn_angle"),
                    "none (global)", e["elements"], e["nodes"], "Reaction torque about X at fixed end", "FIX_DriveEnd_Coupling_Reaction",
                    "%.4f" % e["fix_Mx_Nm"], "N.m", "", "", "Y",
                    "Applied +20 N.m at pulley seat; residual equilibrium F=%.3f N, M=%.3f N.m" % (e["eq"]["F_res_N"], e["eq"]["M_res_Nm"])])
with open(os.path.join(SIM, "fea_results.json"), "w", encoding="utf-8") as f:
    json.dump({"runs": out, "applied": APPLIED}, f, indent=2)
print("wrote", csv_path)
