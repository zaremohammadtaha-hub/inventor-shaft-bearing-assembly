# SBA-100 — Shaft–Bearing Assembly

**Belt-drive shaft on two pillow blocks: base plate, Ø20 shaft, single-groove pulley, DIN 6885 key, DIN 471 retaining ring, UCP204 bearing envelopes and bolted M10 hardware — with an Autodesk Inventor Stress Analysis convergence study of the shaft.**

![SBA-100 shaft–bearing assembly — isometric preview](media/hero.png)

![Autodesk Inventor 2027](https://img.shields.io/badge/Autodesk%20Inventor-2027-FF6A00)
![Status](https://img.shields.io/badge/status-Rev%201%20%C2%B7%20assumed%20envelopes-yellow)
![License](https://img.shields.io/badge/license-not%20specified-lightgrey)

[English](README.md) | [فارسی](README.fa.md)

---

## At a glance

| | |
|---|---|
| **Project code** | SBA-100 |
| **Type** | Shaft–bearing assembly: base plate, belt-drive shaft, V-belt pulley, parallel key, retaining ring, two UCP204 pillow blocks, 4 × M10 bolt/washer/nut stacks |
| **Revision** | Rev 1 — CAD complete, FEA convergence study (3 mesh levels) complete |
| **Tooling** | Autodesk Inventor Professional 2027 · mm, N, N·m, MPa |
| **Model totals** | 9 parts · 19 occurrences · 53 constraints (0 bad) · **0 interference** · mass **7.1503 kg** · volume 937.41 cm³ |
| **Drawings** | 2 sheets (Base Plate A3 · Shaft A3) |
| **Designed by** | Taha Zare |

> **Scope note:** purchased components (UCP204 pillow block, retaining ring) are **simplified envelopes**, and several geometry/material inputs are explicitly **ASSUMED**. The FEA is a linear-elastic shaft study under one assumed load case. See [Status, limitations & open items](#status-limitations--open-items).

---

## Overview

SBA-100 is a compact belt-drive shaft module used to exercise standard-part modelling (DIN/ISO hardware and bearing units), assembly constraints, engineering drawings and a mesh-convergence study in Inventor Stress Analysis:

- **Base plate** `SBA-001` — 220 × 160 × 12 mm, S235JR; four Ø9 hold-down holes for M8 hardware; carries both pillow blocks.
- **Shaft** `SBA-002` — Ø20 × 280 mm, C45E+QT; carries the pulley, key and retaining ring; supported at X = ±80 mm.
- **Pulley** `SBA-003` — Ø80 OD × 30 mm, Ø20 bore with 6 mm keyway, single SPA groove, C45.
- **Drive connection** — DIN 6885-1 form A parallel key 6 × 6 × 25 mm (`SBA-004`) and DIN 471 20 × 1.2 retaining ring (`SBA-005`).
- **Bearing units** — two UCP204 pillow blocks (`SBA-006`, simplified envelope, cast iron) at X = ±80 mm.
- **Fasteners** — 4 × ISO 4017 M10 × 45 (8.8) bolts (`SBA-007`), ISO 4032 M10 nuts (`SBA-008`) and ISO 7089 10 washers (`SBA-009`) clamping each bearing foot to the base plate.

---

## Parts & BOM

| PartNo | Part | Key data | Material | Unit mass (kg) | Qty |
|---|---|---|---|---|---:|---:|
| SBA-001 | Base Plate | 220 × 160 × 12 mm; 4 × Ø9 hold-down holes (M8 hardware **not supplied**) | S235JR | 3.2104 | 1 |
| SBA-002 | Shaft | Ø20 × 280 mm | C45E+QT | 0.6899 | 1 |
| SBA-003 | Pulley | OD 80 × 30 mm, bore Ø20, keyway 6, single SPA groove | C45 | 0.9057 | 1 |
| SBA-004 | Parallel Key | DIN 6885-1 A 6 × 6 × 25 | C45+C | 0.0067 | 1 |
| SBA-005 | Retaining Ring | DIN 471 20 × 1.2 (**simplified envelope**) | spring steel (assumed) | 0.0059 | 1 |
| SBA-006 | Pillow Block | UCP204 (**simplified envelope**) | cast iron | 1.0640 | 2 |
| SBA-007 | Bolt | ISO 4017 M10 × 45, class 8.8 | steel 8.8 | 0.0384 | 4 |
| SBA-008 | Nut | ISO 4032 M10 | steel | 0.0090 | 4 |
| SBA-009 | Washer | ISO 7089 10 | steel | — | 4 |

Totals: **19 occurrences** (base 1 + shaft 1 + pulley 1 + key 1 + ring 1 + pillow blocks 2 + bolts 4 + nuts 4 + washers 4), 53 constraints, 0 bad constraints, 0 interference, **7.1503 kg**. Machine-readable BOM: [`docs/BOM.csv`](docs/BOM.csv). Assembly: base grounded, two UCP204 envelopes at X = ±80 mm, shaft/pulley/key/ring coaxial, 4 bolt + washer + nut stacks through the bearing feet. Recorded inspection state: [`reports/engineering/inspect_state.json`](reports/engineering/inspect_state.json).

---

## FEA — shaft study (Autodesk Inventor Stress Analysis)

**Load case `Shaft_Static_500N_20Nm` (linear static):** 500 N in −Z applied at the pulley mid-plane (X = −119 mm) plus torque **T = +20 N·m** on the pulley seat; reaction at the drive end (X = +140 mm) with idealised radial bearing supports. Linear-elastic material model.

| Run | Mesh (avg / min fraction) | Elements / nodes | Max von Mises | Min safety factor (Re = 430 MPa) | Max displacement | Δdisp vs prev. | Δσ_vm vs prev. | Reaction torque Mx |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| R1_Coarse | 0.30 / 0.20 | 3,478 / 5,789 | 53.31 MPa | 8.07 | 0.069526 mm | — | — | −19.9232 N·m |
| R2_Medium | 0.10 / 0.05 | 4,847 / 7,840 | 51.49 MPa | 8.35 | 0.068045 mm | −2.13 % | −3.42 % | −19.8918 N·m |
| R3_Fine | 0.02 / 0.02 | 6,055 / 10,045 | 62.44 MPa | 6.89 | 0.068152 mm | +0.16 % | +21.27 % | −19.9769 N·m |

**Acceptance criteria and verdict (honest reading):**

- **Strength:** minimum safety factor **6.89** at the finest mesh (≥ 2 required vs Re = 430 MPa) — the shaft is far from yield under this load case.
- **Displacement convergence:** **converged** — max displacement changes −2.13 % then +0.16 % (criterion ≤ 5 %).
- **Peak stress convergence:** **not converged in the strict sense** — the peak von Mises stress rises +21.27 % at R3 because the maximum sits on the **fixed-end boundary singularity**; the global stress field is stable, the local peak is mesh-sensitive. Do not quote 62.44 MPa as a converged peak.
- **Boundary-condition sanity:** reaction torque −19.92…−19.98 N·m against the applied +20 N·m (about 0.1–0.5 % residual).

Data: [`reports/fea/fea_results.json`](reports/fea/fea_results.json) · [`reports/fea/fea-convergence-log.csv`](reports/fea/fea-convergence-log.csv) · full Inventor report [`reports/fea/Inventor_Shaft_Study_Report.html`](reports/fea/Inventor_Shaft_Study_Report.html) (≈ 20 MB).

---

## Status, limitations & open items

> **Not for manufacture.** This is a modelling and analysis exercise with assumed inputs; it is not a released design.

**Assumed inputs (see [`docs/assumption_register.csv`](docs/assumption_register.csv)):**

- **UCP204 pillow block** — modelled as a simplified envelope (housing block + bearing seat envelope) with an **ASSUMED** mass; bearing internals, dynamic rating, clearance and lubrication are not modelled.
- **Retaining ring** — simplified envelope, **ASSUMED** mass/material.
- **Shaft geometry** — **ASSUMED** (Ø20 × 280, no shoulders, grooves or chamfers for production).
- **Material** — C45E+QT properties (Re = 430 MPa) **ASSUMED**; no mill certificates.
- **Operating point** — speed, duty cycle, belt tension and service life are **UNKNOWN**.

**Not checked / not performed:**

- **Fatigue** (the 500 N / 20 N·m case is a single static load; no endurance or damage calculation), **buckling**, **impact**, **vibration / critical speed**, **thermal** effects.
- **Bearing life** (L10h), **base-plate FEA**, **weld analysis** (none — bolted assembly), **bolt preload / slip** and **key shear / bearing pressure** checks are not included in this package.
- **Base hold-down hardware** — the 4 × Ø9 holes are for M8 fasteners, but those fasteners are **not supplied**.
- **Support idealisation** — bearings are represented by idealised radial supports; the drive-end torque is balanced by an end moment at X = +140 mm.
- **Drawings** — 2 sheets only (Base Plate and Shaft, A3). No assembly drawing, no pillow-block or pulley drawings.
- **No independent QA report** was produced for SBA-100; the recorded inspection state and FEA report are the available evidence.

---

## Repository layout

```text
inventor-shaft-bearing-assembly/
├─ cad/                              native Inventor model
│  ├─ Parts/                         9 .ipt parts (SBA-001 … SBA-009)
│  ├─ Assembly/                      SBA-100_Shaft_Bearing_Assembly.iam
│  ├─ Presentation/                  SBA-100_Exploded_View.ipn
│  ├─ Animation/                     SBA-100_Shaft_Bearing_Assembly.ipn
│  ├─ Drawings/                      SBA-001_Base_Plate_A3.idw/.dims.json, SBA-002_Shaft_A3.idw/.dims.json
│  └─ Simulation/                    SBA-002_Shaft_Study.ipt + study data (AIP/FEA files, log)
├─ docs/                             BOM.csv, assumption_register.csv
├─ drawings/                         SBA-001_Base_Plate_A3.pdf/.png, SBA-002_Shaft_A3.pdf/.png
├─ media/                            hero.png, Storyboard1.wmv, previews/ (12 curated PNG)
├─ reports/
│  ├─ fea/                           fea_results.json, fea-convergence-log.csv, Inventor_Shaft_Study_Report.html
│  └─ engineering/                   inspect_state.json (parts, masses, occurrences, constraints, interference)
└─ automation/                       selected build/FEA scripts + README (reference copy)
```

Excluded from publication: `OldVersions/`, `*.bak`, `*.000N.*`, exploratory/probe/UI preview images, backup study parts, duplicate exploratory FEA HTML reports (only the main study report is kept) and scratch scripts.

---

## Deliverables

| Deliverable | Where |
|---|---|
| FEA results & convergence log | [`reports/fea/fea_results.json`](reports/fea/fea_results.json) · [`reports/fea/fea-convergence-log.csv`](reports/fea/fea-convergence-log.csv) |
| Full Inventor Stress Analysis report (HTML, ≈ 20 MB) | [`reports/fea/Inventor_Shaft_Study_Report.html`](reports/fea/Inventor_Shaft_Study_Report.html) |
| BOM & assumptions | [`docs/BOM.csv`](docs/BOM.csv) · [`docs/assumption_register.csv`](docs/assumption_register.csv) |
| Recorded inspection state | [`reports/engineering/inspect_state.json`](reports/engineering/inspect_state.json) |
| Drawings (2 sheets) | [`drawings/SBA-001_Base_Plate_A3.pdf`](drawings/SBA-001_Base_Plate_A3.pdf) · [`drawings/SBA-002_Shaft_A3.pdf`](drawings/SBA-002_Shaft_A3.pdf) (+ PNG previews) |
| Exploded view & assembly animation | [`cad/Presentation/SBA-100_Exploded_View.ipn`](cad/Presentation/SBA-100_Exploded_View.ipn) · [`cad/Animation/SBA-100_Shaft_Bearing_Assembly.ipn`](cad/Animation/SBA-100_Shaft_Bearing_Assembly.ipn) · [`media/Storyboard1.wmv`](media/Storyboard1.wmv) |
| Preview renders | [`media/previews/`](media/previews) — `01_Base_Plate` … `09_Washer_M10`, `10_Assembly_front/iso/top` |
| Automation scripts | [`automation/`](automation) |

---

## Opening the CAD

1. Clone the repository (or download the ZIP and extract the **whole folder**).
2. In Autodesk Inventor Professional 2027 open [`cad/Assembly/SBA-100_Shaft_Bearing_Assembly.iam`](cad/Assembly/SBA-100_Shaft_Bearing_Assembly.iam). Parts are referenced from `cad/Parts/`; if a link is not resolved, add `cad/` to the project search paths or resolve it once in the Resolve Link dialog.
3. **Keep the `cad/` folder structure intact.** The shaft study lives in `cad/Simulation/` (`SBA-002_Shaft_Study.ipt` + `SBA-002_Shaft_Study/` data).
4. Using an older Inventor release? Use the STEP files if present, or the preview images and PDF drawings.

---

## Automation scripts

`automation/` contains selected Python/COM scripts used to build parts, the assembly, drawings and the FEA study runs. They are a **reference copy**: written for Inventor 2027 through `win32com` and the author's original workspace paths (redacted as `<WORKSPACE>` / `<REPO_ROOT>` / `<USERPROFILE>`), some shared helper modules are not bundled, and output paths follow the original layout. Probe/UI scripts and scratch utilities were intentionally omitted.

---

## Credits & license

- **Design, CAD modelling, analysis and documentation:** Taha Zare.
- **Automation:** Python + Autodesk Inventor COM scripts (`automation/`).
- **License:** no license has been selected for this repository yet. No `LICENSE` file is included, so all rights are reserved by default; add a license before reusing or redistributing the files.
