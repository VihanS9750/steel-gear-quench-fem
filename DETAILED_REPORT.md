# Detailed Report — Phase Transformation in a Quenched S5140 Steel Gear

A full illustrated walkthrough of the thermo-metallurgical FEM study. *(The formatted PDF is in [`report/`](report/Report_MM5566_FEM.pdf); this page reproduces the analysis with every figure so it renders directly on GitHub.)*

**Vihan Shah · MM23B010 · MM5566 Finite Element Methods for Metallurgists · IIT Madras · Abaqus 2024**

---

## 1. Problem statement

Quenching sets the final microstructure — and therefore the hardness, toughness and fatigue life — of a steel gear. Cooling is inherently **non-uniform**: the teeth/surface contact the quenchant and cool fast, while the core lags due to finite conductivity. That spatial temperature gradient produces a spatial *microstructure* gradient.

**Objective (two-fold):**
1. Model spatially-resolved phase transformation of an **S5140 (AISI 5140)** gear during quenching, capturing the surface-to-core gradient.
2. Parametrically study four heat-transfer coefficients (`h = 50, 500, 1500, 3000 W/m²·K`) and interpret the resulting microstructures for gear service.

## 2. Alloy — S5140

A chromium-alloy medium-carbon steel chosen for gear relevance and well-documented transformation behaviour.

| C | Cr | Mn | Si |
|---|---|---|---|
| 0.38–0.43 | 0.70–0.90 | 0.75–1.00 | 0.20–0.35 |

Good hardenability (from Cr), supports the full ferrite/pearlite/bainite/martensite spectrum, and has well-documented TTT data.

## 3. Governing physics

**Transient heat conduction** with a convective film boundary:
```
ρc ∂T/∂t = ∇·(k∇T)        q = h (T − T∞),   T∞ = 25 °C
```

**Diffusional transforms** (austenite → ferrite / pearlite / bainite) — **JMAK (Avrami) + TTT**:
```
X = 1 − exp(−k·tⁿ)        k(T), n(T) extracted from the S5140 TTT diagram
```

**Martensite** (displacive, temperature-only) — **Koistinen–Marburger**:
```
X_M = 1 − exp[−α (M_s − T)]
```
with `M_s = 333 °C`, `M_f = 217 °C`, `α = 0.0194`. Phase fractions are conserved (Σ fᵢ = 1).

| Transformation | Type | Model |
|---|---|---|
| A → Ferrite / Pearlite / Bainite | Diffusional | JMAK + TTT |
| A → Martensite | Displacive | Koistinen–Marburger |

**Material thermal properties (constant):** ρ = 7.8×10⁻⁹ tonne/mm³ · k = 45 mW/(mm·°C) · c = 6.5×10⁸ mJ/(tonne·°C).
**Critical temperatures:** Ae₁ = 735 °C, M_s = 333 °C, M_f = 217 °C.

## 4. Geometry & mesh

A 16-tooth spur gear (modelled in Fusion 360, imported as STEP).

<p align="center"><img src="images/geometry.png" width="70%" alt="Gear geometry and dimensions"/></p>
<p align="center"><em>Gear dimensions — total radius 21.5 mm, tooth radial length 4.0 mm, thickness 10 mm, bore radius 5 mm.</em></p>

<p align="center"><img src="images/mesh.png" width="78%" alt="FE mesh"/></p>
<p align="center"><em>FE mesh: <b>57,741 DC3D4</b> linear heat-transfer tetrahedra, 12,110 nodes. Free-meshed to handle the tooth geometry; one integration point per element.</em></p>

## 5. Computation framework

The temperature history from the thermal solve drives the JMAK and KM models, updating phase fractions at every integration point each increment.

<p align="center"><img src="images/framework.png" width="55%" alt="Phase-fraction computation framework"/></p>
<p align="center"><em>Coupled framework: input files → thermal FEA → temperature history T(t) → (compare to M_s) → JMAK / KM phase-fraction update → output.</em></p>

**Boundary & initial conditions:** entire gear uniformly austenitised at **850 °C**, convective film on all exterior surfaces into a 25 °C medium.

| h (W/m²·K) | Biot no. | Medium | ~cooling time | Expected result |
|---|---|---|---|---|
| 50 | 0.0035 | air | ~700 s | Mostly ferrite/pearlite, no martensite |
| 500 | 0.035 | oil | ~80 s | Bainite + ferrite dominant |
| 1500 | 0.11 | still water | ~35 s | Mixed, martensite near surface |
| 3000 | 0.21 | agitated brine | ~18 s | Near-fully martensitic |

## 6. Cooling curves

<p align="center"><img src="images/cooling_curves.png" width="85%" alt="Cooling curves at surface and core nodes"/></p>
<p align="center"><em>Temperature–time at a surface node (85, gear tooth) and core node (3715, bulk) for all four h. As h rises the surface drops below M_s = 333 °C within seconds while the core lags; at h=50 both curves are nearly coincident (near-uniform, no martensite), at h=3000 the surface-to-core gap is largest.</em></p>

## 7. Spatial phase-fraction contours

Each panel shows martensite · bainite · ferrite · pearlite for that cooling rate.

**h = 50 (air)** — martensite = 0; ferrite-dominated (~73%). The critical cooling rate for martensite is *higher* than this cooling rate, so transformation is purely diffusional.
<p align="center"><img src="images/phases_h50.png" width="85%" alt="phase contours h=50"/></p>

**h = 500 (oil)** — martensite 0.79–0.82, clear surface-to-core gradient; highest martensite near the teeth. Rapid enough to bypass the diffusional nose.
<p align="center"><img src="images/phases_h500.png" width="85%" alt="phase contours h=500"/></p>

**h = 1500 (still water)** — martensite 0.93–0.95; predominantly martensitic, residual ferrite/bainite in the core.
<p align="center"><img src="images/phases_h1500.png" width="85%" alt="phase contours h=1500"/></p>

**h = 3000 (agitated brine)** — martensite 0.96–0.98; essentially fully hardened, diffusional transforms almost entirely eliminated.
<p align="center"><img src="images/phases_h3000.png" width="85%" alt="phase contours h=3000"/></p>

### Phase volume fractions (whole gear)

| Phase | h=50 | h=500 | h=1500 | h=3000 |
|---|---|---|---|---|
| Martensite | **0.00%** | **80.79%** | **94.26%** | **97.06%** |
| Ferrite | 72.79% | 6.87% | 1.52% | 0.65% |
| Bainite | 9.38% | 6.34% | 2.29% | 1.18% |
| Pearlite | 8.77% | 1.04% | 0.31% | 0.14% |
| Austenite (retained) | 9.05% | 4.96% | 1.64% | 0.96% |

*(Volume-weighted via `V_phase = Σ fᵢ·Vᵢ` over all elements — see [`scripts/vol-ex.py`](scripts/vol-ex.py).)*

## 8. Spatial dependence along a radial path

A path from the gear centre to a tooth tip is used to extract how phases vary from core to surface.

<p align="center"><img src="images/radial_path.png" width="80%" alt="radial path on the gear"/></p>
<p align="center"><em>Radial path (centre → tooth tip) overlaid on the temperature field — it crosses regions of different cooling rate.</em></p>

<p align="center"><img src="images/phases_along_path.png" width="85%" alt="phase fractions along path"/></p>
<p align="center"><em>Phase fractions along the path (h=1500): martensite <b>rises toward the tooth</b> (faster surface cooling) while bainite, ferrite and pearlite fall — diffusional transforms are suppressed at the surface.</em></p>

<p align="center"><img src="images/martensite_vs_h.png" width="85%" alt="martensite along path for all h"/></p>
<p align="center"><em>Martensite along the radial path for all four h. At h=50 it is flat-zero; increasing h raises the whole curve and the surface (tooth) end the most — stronger hardening at exposed regions.</em></p>

## 9. Surface-vs-core kinetics & retained austenite

<p align="center"><img src="images/surface_vs_core.png" width="80%" alt="surface vs core kinetics"/></p>
<p align="center"><em>Temporal evolution at a tooth-surface node vs a bulk node (h=500): austenite (falling) and martensite (rising) transform earlier and more completely at the surface than in the core — the kinetic signature of the spatial gradient.</em></p>

Because **M_f = 217 °C > room temperature**, some austenite is always retained. It falls from **~9.2% (h=50) to ~1.2% (h=3000)**.

<p align="center"><img src="images/retained_austenite.png" width="85%" alt="retained austenite contours"/></p>
<p align="center"><em>Retained-austenite contours for all four h — concentrated in the slower-cooling core, decreasing with quench severity.</em></p>

## 10. Discussion

**Cooling rate controls phase dominance:**

| h | Dominant microstructure |
|---|---|
| 50 | Ferrite-dominated (~73%) |
| 500 | Mixed: martensite + bainite + ferrite |
| 1500 | Martensite-dominant (~94%) |
| 3000 | Near-fully martensitic (~97%) |

**Engineering implications for gear service:**

| h | Hardness | Toughness | Fatigue | Verdict |
|---|---|---|---|---|
| 50 | Low | Very high | Moderate | Not suitable (too soft) |
| **500** | High | Moderate | High | **Optimal** ✅ |
| 1500 | Very high | Low | Moderate | Limited |
| 3000 | Extremely high | Very low | Low | Not suitable (crack risk) |

Higher `h` improves hardness via more martensite, but excessively severe quenching elevates residual stress, distortion and quench-crack risk. **Moderate oil quench (h ≈ 500)** gives the best hardness/toughness/fatigue balance for a gear.

## 11. Conclusions

1. Cooling rate controls microstructure: dominant phase shifts from ferrite (~73%, h=50) to near-full martensite (~97%, h=3000).
2. Spatial gradients are significant — martensite concentrates at the surface/teeth; ferrite and bainite are retained in the core.
3. Retained austenite (M_f > 25 °C) is present in all cases, decreasing 9.2% → 1.2% as h increases.
4. **Medium quench (h ≈ 500) is the recommended condition** for gear service.
5. The framework is general and extensible to other alloys/geometries given their transformation data.

## 12. Limitations

Isothermal-TTT (JMAK) kinetics; weak coupling (no latent-heat feedback, no transformation-induced plasticity, no residual-stress field); temperature-independent properties; linear DC3D4 elements; no tempering step; radial-path analysis only for h=1500.

## 13. Key references

Ghosh & Chatterjee (2008) · Porter & Easterling, *Phase Transformations in Metals and Alloys* · Koistinen & Marburger (1959) · Johnson–Mehl & Avrami (1939) · Meysami et al. (2025, AISI 4140 direct-quench) · ASM Handbook Vol. 4 (Heat Treating).

---

*Course project, MM5566, IIT Madras. S5140 parameters from published TTT data and the Abaqus documentation. AI-assisted tools were used for language/debugging/formatting; all simulations, interpretations and conclusions were independently developed and verified by the author.*
