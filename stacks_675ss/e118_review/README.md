# E118 stack review (E118 Full Ribs R2, cold fit)

**Question:** ChatGPT designed a stack, the E118. Its mouth sits close to the air filter and
droops over the middle of it. What does that do to airflow and power on the CFMoto 675SS?

**Short answer:** the E118 is a midrange and upper-midrange stack, not a 10–12k one. These
are model numbers scaled to the BT Moto run, not dyno results.
- **Midrange gain:** +2 to +4.4 whp against your v3 +10 at 7,250–8,250 and 9,250–10,500 rpm,
  with a flat spot near 8,750.
- **Top-end loss:** 1.6–2.2 whp from 11,250 to 12,000 as drawn. Installed in the box it is
  2.6–3.3 whp (mid case) and up to 4.4 (high case).
- **Peak moves down:** the simulated peak shifts from about 11,000 to about 10,250–10,500.

Being close to the filter is not the main problem. Two things matter more:
1. **No bellmouth.** The flat oval ends in a sharp 0.5 mm lip with only a 1 mm chamfer.
2. **Runner length.** At 389 mm acoustic length it tunes about 22% lower than the v3 +10.

![Simulated wheel hp vs the BT run](e118_dyno.png)

## What the STL is

These numbers come from the uploaded STL. The file header reads "one runner / mm / unpowered
fit only".

- **The part:** one watertight body, 142.6 cm³ of material. The Oval84 is 113 cm³ and the v3 is 94 cm³.
- **Base:** the same as your v3 +10, the study's fitted FS10 +1. Its bore is 40.5 mm at the
  throat, 43.8 mm at s 30 and 45.3 mm at s 45, matching the v3 +10 bore table. It uses the
  same coordinate frame.
- **Runner** (traced in `geometry/centreline.csv`):
  - It follows the v3 +10 to about s 72.
  - It then flattens to 62.9 × 33.5 mm inside: 1,862 mm², equivalent to a 48.7 mm round bore.
  - It climbs to 126 mm, turns forward and down, and runs a 48 mm straight that ends level
    over the filter.
  - The air path is 255.8 mm from the socket face. That is 120 mm longer than the v3 +10
    (136.3) and 34 mm longer than the Oval84 (221.8).
- **Mouth:** there is no bell or rolled lip.
  - Over the last 17 mm the passage widens sideways from 62.9 to 67.0 mm while its height
    drops from 33.5 to 32.0 mm.
  - A 1 mm chamfer then opens it to 34.5 × 69.5 mm at a tip only 0.5 mm thick.
  - The area hardly grows: 1,862 → 1,894 → 2,115 mm².
- **Walls and ribs:** walls are about 2.5 mm. The ribs bring the outside to 39.7 × 71.6 mm.
- **Box volume:** each unit displaces 0.29 L of the clean box, 0.87 L for three (the Oval84
  set displaces 0.49 L). The clean side drops from 4.2 L to 3.33 L.

## Where it sits

These positions use the study's reconstructed airbox, which is not measured: a 52 mm lid
above the filter and a 77 mm stack pitch.

![Layout](e118_layout.png)

| | E118 | Oval84 |
|---|---|---|
| Gap to the filter | 6.4 mm | 3.0 mm |
| Gap to the lid | 4.9 mm | 3.0 mm |
| Mouth plane, forward of the stock lip reference | 110 mm (over the middle of the filter) | 75 mm |
| Mouth facing | level, forward, at mid-height of the slab | same |
| Gap between neighbouring units | 4.0 mm (at the ribs) | 7.0 mm |
| Outer unit to the side wall outline | 5.6 mm | 13.9 mm |
| Share of the filter with a stack over it | about 40% | about 12% |

So yes, it droops over the middle of the filter. But the lumped gap-flow model
(`scripts/volume_filter.py`) shows air under the tubes still escapes forward and sideways
through the 6–7 mm gap. The filter drop rises only 3–17%, from 250 Pa to 256–293 Pa at
0.07 kg/s. That is worth less than 0.1 whp.

## Simulations run

All runs use the same quasi-1D solver as the T29 study and the Oval84 work. The model
v3 +10 and Oval84 reproduce the study's values exactly. The E118 uses its traced bore area
along its own centreline length.

| # | Run | Details | Runs |
|---|---|---|---|
| 1 | Main sweep | Case N, 1.0 mm grid, 16 cycles, 3,000–12,000 rpm every 250. Covers v3 +10, stock approximation, Oval84 open box and installed (mid), plus the E118 variants listed below. | 407 |
| 2 | Engine-assumption sets | The study's other six sets (S, L, P, Q, X, Y: spigot, valve path, intake closing, valve, primary, box volume, temperature). 1.6 mm grid, v3 +10 / stock / Oval84 / E118. | 888 |
| 3 | Grid check | 0.7, 1.0 and 1.6 mm at seven speeds. | 56 |
| 4 | Lip-loss sensitivity | Entry loss 0.25 and 0.80 (0.50 is the drawn lip). | 38 |
| 5 | Acoustic cross-check | Independent plane-wave transfer-matrix calculation, no CFD (`results/acoustic_e118.csv`). | — |

The E118 variants in the main sweep:
- **As drawn, open box.**
- **With a proper bellmouth**, hypothetical.
- **Single effects:** filter shadow only, and slab inertance only.
- **Installed:** low, mid and high cases.

**E118 inputs**

| Input | Value | Basis |
|---|---|---|
| Entry loss of the drawn lip, at mouth velocity | 0.50 (low 0.35, high 0.70) | Thin projecting slot with a 1 mm chamfer |
| Bend loss | 0.15 at 47.3 mm | Same as the study and the Oval84 |
| Bellmouth variant entry loss | 0.05 | The study's bell value |

**Installation effects (low / mid / high)**

| Effect | Low | Mid | High |
|---|---|---|---|
| Lid/filter confinement, extra entry loss | +0.05 | +0.10 | +0.20 |
| Outer two mouths facing the side wall, extra entry loss | 0 | +0.05 | +0.15 |
| Filter shadow f | 0.02 | 0.06 | 0.15 |
| Slab inertance | +8 mm | +14 mm | +20 mm |

The filter shadow values are deliberately above what the gap model gives (0.01–0.08).
The slab inertance is half-cylinder spreading in the 52 mm slab.

**Scaling.** Each model curve is the BT run × the simulated torque ratio to the stock-stack
model (V2). Your v3 +10 model sits within 0.4 whp of the BT line.

## Results

Each cell is the change against the v3 +10 in scaled whp. Unless marked, runs are case N at
the 1.0 mm grid.

| Case | 4–6k worst | 7.5–9k mean | 8,250 | 9–10k mean | 10–11.5k mean | 11,500 | 12,000 | 10–12k mean | Best gain |
|---|---|---|---|---|---|---|---|---|---|
| **E118 as drawn, open box** | −1.58 | +2.26 | +2.56 | +2.38 | +0.60 | **−2.25** | −1.60 | +0.09 | +4.36 @ 7,750 |
| E118, filter shadow only | −1.58 | +2.24 | +2.54 | +2.35 | +0.55 | −2.31 | −1.65 | +0.03 | +4.35 @ 7,750 |
| E118, slab inertance only | −1.38 | +2.01 | +1.94 | +3.14 | +0.73 | −2.89 | −2.24 | +0.04 | +4.72 @ 10,000 |
| E118 installed, low | −1.57 | +2.21 | +2.21 | +2.93 | +1.00 | −2.37 | −1.78 | +0.36 | +4.56 @ 7,500 |
| **E118 installed, mid** | −1.38 | +1.88 | +1.84 | +2.87 | +0.29 | **−3.26** | −2.56 | −0.38 | +4.31 @ 10,000 |
| E118 installed, high | −1.05 | +1.43 | +1.50 | +2.52 | −0.88 | −4.41 | −3.69 | −1.53 | +4.02 @ 7,250 |
| E118 runner + bellmouth (hypothetical) | −1.60 | +2.67 | +2.87 | +3.04 | +1.99 | −0.90 | −0.56 | +1.41 | +5.00 @ 7,750 |
| Oval84, open box | −1.89 | +2.79 | +5.87 | +2.29 | +0.67 | +0.55 | +0.36 | +0.64 | +5.87 @ 8,250 |
| Oval84 installed, mid | −1.70 | +2.79 | +4.94 | +2.33 | +0.84 | −1.19 | −1.05 | +0.41 | +5.49 @ 8,000 |

**Peak of each scaled curve** (3,000–12,000 every 250 rpm; BT's printed peak label is 98.4 whp):

| Curve | Peak |
|---|---|
| BT run | 98.0 @ 11,000 |
| v3 +10 | 98.0 @ 11,000 |
| Oval84 installed | 98.4 @ 10,750 |
| E118 as drawn | 98.5 @ 10,500 |
| E118 installed (low–high) | 98.4 @ 10,250 (97.4–99.2) |
| E118 + bellmouth | 100.1 @ 10,500 (model only, not a promise) |

At 12,000 the installed E118 is about 93.7 whp, against 96.2 for the v3 +10.

**Across the study's engine-assumption sets** (1.6 mm grid; N is at 1.0 mm), as change
against the v3 +10:

| Set | E118 at 11,500 | E118 at 12,000 | E118 10–12k mean | Oval84 at 11,500 | Oval84 at 12,000 | Oval84 10–12k mean |
|---|---|---|---|---|---|---|
| N | −2.25 | −1.60 | +0.09 | +0.55 | +0.36 | +0.64 |
| L | +2.89 | −0.02 | +1.75 | +5.00 | +2.12 | +2.74 |
| P | +0.96 | −2.83 | +2.01 | +1.98 | +0.10 | +2.17 |
| Q | −0.08 | −3.21 | −0.50 | +1.71 | −0.73 | +0.76 |
| S | −2.52 | −5.79 | −0.31 | −0.97 | −1.99 | +0.64 |
| X | −3.86 | −5.80 | −3.10 | −1.87 | −4.17 | −1.52 |
| Y | +1.53 | −0.71 | +3.02 | +1.42 | +1.09 | +2.24 |

These hold in every set:
- **7,500–10,000:** the E118 gains in every set. The 7.5–9k mean runs +1.7 to +3.2 and the 9–10k mean +1.1 to +2.6.
- **12,000:** the E118 is at or below the v3 +10 in every set.
- **Against the Oval84:** the E118 is weaker in the 10–12k band in 6 of 7 sets.
- **11,500 on its own:** this single point swings from −3.9 to +2.9, so it is not robust.

**Checks**

- **Grid:** E118 minus v3 +10 at 0.7, 1.0 and 1.6 mm agrees within 0.2 whp at all seven
  speeds (`results/e118_grid_check.csv`). Mass balance error is at most 0.14%.
- **Lip loss**, at 11,500, open box:

  | Entry loss | 0.05 (bell) | 0.25 | 0.50 (as drawn) | 0.80 |
  |---|---|---|---|---|
  | Change vs v3 +10 | −0.90 | −1.52 | −2.25 | −3.08 |

  Each +0.25 of entry loss costs about 0.7 whp at the top end.
- **Acoustics:** the E118's main resonance is 0.78–0.79 × the v3 +10's. That puts a v3 +10
  feature at 11,000 near 8,550–8,700 rpm. With the 0.6r end correction the quarter-wave ratio
  is 0.67.
  - The as-solver quarter-wave pick for the E118 (652 Hz) latched onto the second mode, so
    it is ignored.

## Opinion

1. **It is aimed at the wrong band for your goal.** In the model the E118 makes the 675
   stronger from about 7,250 to 10,500, by +2 to +4.4 whp, apart from a flat spot near 8,750.
   It gives back 1–2.2 whp from 11,000 to 12,000 as drawn, or 2–3.3 installed (mid case). If
   the goal is more power at 10–12k, this design goes the other way.
2. **The filter isn't what hurts it.** Even lying 6–7 mm over 40% of the filter, the filter
   loses little: less than 0.1 whp. The bigger costs are elsewhere:
   - **Sharp lip:** worth about 1.35 whp at 11,500 against the same runner with a bell.
   - **Length:** the long runner tunes the stack low.
   - **Confinement:** about 1 whp more once installed (mid case).
3. **Against the Oval84** (both installed, mid case): the E118 is better from 9,750 to 10,500,
   at +2.3 to +4.3 against +1.4 to +3.2. It is worse at 8,000–8,500, where the Oval84 has its
   +5–6 peak, and worse at 11,000–12,000.
4. **Fit is tight on paper:** 4 mm between units, 5 mm under the lid and 6 mm over the
   filter, all in an unmeasured reconstruction. The 0.5 mm tip is fragile. The file itself
   says "unpowered fit only".
5. **If you want to try it,** give it a radiused lip of at least 3 mm full radius. You can
   build the radius inward so the outline doesn't grow. In the model that recovers about
   +1.3 whp at 10–12k. Then dyno it v3 +10 / E118 / v3 +10 back to back, and look at
   7,500, 10,000 and 11,500.

## Files

| Path | Contents |
|---|---|
| `scripts/inspect.py` | Mesh check |
| `scripts/basecheck.py` | Base against the v3 |
| `scripts/march.py` | Centreline and section trace |
| `scripts/place.py` | Mouth sections and box placement |
| `scripts/volume_filter.py` | Displaced volume and filter gap model |
| `scripts/layout.py` | Draws the layout figure |
| `scripts/e118sim.py` | Solver driver. Run it from a copy of the study's `study/` with `./engine` built: `python -I e118sim.py centreline.csv out.csv 4 main\|cases\|grid\|loss` |
| `scripts/analyze_e118.py` | Bands and scaled curves |
| `scripts/dyno_chart.py` | Draws the dyno chart |
| `scripts/dump_ducts_e118.py` | Duct export for the acoustic check, which uses `../t29_audit/scripts/acoustic.py` |
| `geometry/` | Centreline and sections, placement, volume and filter-shadow numbers |
| `results/` | Raw solver outputs; band tables vs the v3 +10; engine-set bands; grid and lip checks; scaled whp curves (`dyno_curves_scaled.csv`); acoustic results |

The uploaded STL itself (27 MB) is not committed.
