# 🔥 Spatial Dependence of Phases vs. Cooling Rate in Quenched Steel Gears

> **A thermo-metallurgical FEM simulation that predicts the microstructure of a quenched steel gear — and shows how fast you cool it decides whether it survives.**

A weakly-coupled **transient heat-transfer + phase-transformation** finite-element analysis of a 16-tooth **S5140 (AISI 5140)** chromium-steel spur gear, built in **Abaqus 2024**. Temperature history at every material point drives phase-transformation kinetics (JMAK + Koistinen–Marburger), giving a spatially-resolved map of austenite, ferrite, pearlite, bainite and martensite as a function of quench severity.

*Vihan Shah · MM23B010 · MM5566 — Finite Element Methods for Metallurgists · IIT Madras · 2026*

![Tool](https://img.shields.io/badge/Abaqus-2024-orange) ![Python](https://img.shields.io/badge/post--processing-Python-blue) ![License](https://img.shields.io/badge/license-MIT-green)

<p align="center">
  <img src="images/gear.jpg" width="300" alt="16-tooth S5140 spur gear (Fusion 360)"/>
  <br><em>The 16-tooth S5140 spur gear being quenched.</em>
</p>

---

## 🎯 TL;DR

How fast a gear is cooled controls which phases form — and therefore its hardness, toughness and fatigue life. Sweeping four cooling intensities (heat-transfer coefficient `h = 50 → 3000 W/m²·K`), the microstructure flips from **ferrite-dominated (soft)** at slow cooling to **near-fully martensitic (hard but brittle)** at aggressive cooling.

**Headline result:** a **moderate oil quench (h ≈ 500 W/m²·K)** gives the best hardness / toughness / fatigue balance for gear service. Faster quenches over-harden and risk distortion and quench cracking; air cooling never reaches the critical rate for martensite at all.

> 📖 **Prefer the full illustrated walkthrough?** Read **[DETAILED_REPORT.md](DETAILED_REPORT.md)** — every figure, rendered on GitHub.

## 🧮 The physics (coupled multiphysics)

**Thermal — transient heat conduction** with a convective film boundary:
```
ρc ∂T/∂t = ∇·(k∇T)        q = h (T − T∞)
```

**Diffusional transforms** (austenite → ferrite / pearlite / bainite) — **JMAK (Avrami) + TTT data**:
```
X = 1 − exp(−k·tⁿ)        k(T), n(T) from the S5140 TTT diagram
```

**Martensite** (displacive, temperature-only) — **Koistinen–Marburger**:
```
X_M = 1 − exp[−α (M_s − T)]    M_s = 333 °C, M_f = 217 °C, α = 0.0194
```

Phase fractions are conserved (Σ fᵢ = 1) and tracked at every integration point as solution-dependent variables (SDVs).

| Transformation | Type | Model |
|---|---|---|
| A → Ferrite / Pearlite / Bainite | Diffusional | JMAK + TTT |
| A → Martensite | Displacive | Koistinen–Marburger |

## 🔬 Setup

- **Geometry:** 16-tooth S5140 spur gear (modelled in Fusion 360, imported as STEP).
- **Mesh:** 57,741 **DC3D4** linear heat-transfer tetrahedra, 12,110 nodes.
- **Initial:** uniformly austenitised at **850 °C**; quenched into a **25 °C** medium.
- **Parametric sweep:** `h = 50` (air), `500` (oil), `1500` (still water), `3000` (agitated brine) W/m²·K.

<p align="center">
  <img src="images/mesh.png" width="78%" alt="FE mesh: 57,741 DC3D4 elements, 12,110 nodes"/>
  <br><em>FE mesh — 57,741 DC3D4 tetrahedra, free-meshed to capture the tooth geometry.</em>
</p>

## 📊 Results — volume % of each phase

| Phase | h=50 (air) | h=500 (oil) | h=1500 (water) | h=3000 (brine) |
|---|---|---|---|---|
| Martensite | **0.00** | **80.79** | **94.26** | **97.06** |
| Ferrite | 72.79 | 6.87 | 1.52 | 0.65 |
| Bainite | 9.38 | 6.34 | 2.29 | 1.18 |
| Pearlite | 8.77 | 1.04 | 0.31 | 0.14 |
| Austenite (retained) | 9.05 | 4.96 | 1.64 | 0.96 |

<p align="center">
  <img src="images/phases_h50.png" width="49%" alt="h=50 (air): 0% martensite, ferrite-dominated"/>
  <img src="images/phases_h500.png" width="49%" alt="h=500 (oil): ~81% martensite"/>
</p>
<p align="center">
  <img src="images/phases_h1500.png" width="49%" alt="h=1500 (water): ~94% martensite"/>
  <img src="images/phases_h3000.png" width="49%" alt="h=3000 (brine): ~97% martensite"/>
</p>
<p align="center"><em>Phase-fraction contours (martensite · bainite · ferrite · pearlite) at each cooling rate — air, oil, water, brine. Martensite climbs from <b>0% (all blue) → 97% (mostly red)</b>: the microstructure transforms entirely with quench severity, and the teeth/surface harden before the core.</em></p>

**Key observations**
- **Air (h=50):** cooling never beats the critical rate → **zero martensite**, ferrite-dominated, soft.
- **Surface-to-core gradient:** martensite forms at the **teeth/surface first** (high surface-area-to-volume), ferrite/bainite retained in the **core** — a genuine spatial microstructure gradient.
- **Retained austenite** (since M_f = 217 °C > room temp) is present in every case, falling from **9.2% → 1.2%** as `h` rises.

| h (W/m²·K) | Medium | Dominant microstructure | Gear verdict |
|---|---|---|---|
| 50 | air | Ferrite (~73%) | Too soft — not suitable |
| **500** | **oil** | **Martensite + bainite + ferrite** | **Optimal** ✅ |
| 1500 | still water | Martensite (~94%) | Hard, limited toughness |
| 3000 | agitated brine | Near-full martensite (~97%) | Over-hardened, crack risk |

## 🗂 Repository structure

```
steel-gear-quench-fem/
├── README.md
├── DETAILED_REPORT.md                 ← full illustrated write-up (renders on GitHub)
├── LICENSE
├── scripts/
│   ├── vol-ex.py                      ← volume-weighted phase fractions from an .odb
│   ├── data-ex.py                     ← per-node temperature + phase histories → CSV
│   └── phase_vol_results.txt          ← reference results for all four h values
├── images/                            ← all figures (gear, mesh, contours, analysis plots)
└── report/
    └── Report_MM5566_FEM.pdf          ← full technical report (figures, contours)
```
> **Model files:** the runnable Abaqus inputs (`.inp`) and CAE database (`.cae`) are **not published** here (academic-integrity reasons). Available on request for academic, non-commercial use.
## ▶️ Method & post-processing

Each case (`h = 50/500/1500/3000`) was solved in **Abaqus 2024** — implicit transient heat transfer with a phase-transformation update at every integration point. The post-processing scripts read the resulting `.odb`:

```bash
abaqus python vol-ex.py     # -> volume-weighted phase fractions (whole gear)
abaqus python data-ex.py    # -> per-node temperature + phase histories (CSV)
```
> Scripts use Abaqus' `odbAccess` API — run inside Abaqus' Python, no `pip` dependencies.

The complete methodology (equations, parameters, framework) is in **[DETAILED_REPORT.md](DETAILED_REPORT.md)** and the [report PDF](report/Report_MM5566_FEM.pdf).

## ⚠️ Limitations (documented honestly in §8 of the report)

Isothermal-TTT (JMAK) kinetics; weak coupling (no latent-heat feedback, no transformation-induced plasticity, no residual-stress field); temperature-independent material properties; linear DC3D4 elements; no tempering step modelled; radial-path analysis only for h=1500.

## 📄 License & attribution

MIT License — see [LICENSE](LICENSE). © 2026 Vihan Shah. Course project for MM5566, IIT Madras; S5140 parameters are from published TTT data and the Abaqus documentation.

**AI-assisted tools** (ChatGPT, Claude, Gemini) were used for language refinement, debugging support, and LaTeX/formatting. All simulations, interpretations, and technical conclusions were independently developed and verified by the author.
