# Short runner SH05 (rolled lip, on the v3 +10 base), for the dyno A/B against TE100

**Request:** build the short stack with the rolled lip for the dyno test.

**What it is for:** the model says shorter stacks trade 10,250–11,250 for 11,500–12,000 on this
engine, and that TE100 (long) does the opposite. The engine-assumption sets disagree on how big
each effect is, and often on its sign. One dyno session with FS10, SH05 and TE100 settles it.

**Not a recommendation to run it for 10–12k.** In the base model SH05 averages −0.6 whp over
10–12k against your v3 +10. TE100 averages +0.6.

![Where it sits](sh05_layout.png)

## The part

- **Base:** the v3 below s 72, unchanged (within 0.01 mm). Same socket, bands, flanges, key, lip
  groove and bore as TE100.
- **Route:** the v3 +10's own centreline, ending 5 mm sooner. It sits where your fitted stacks sit.
- **Air path:** 131.3 mm (v3 +10: 136.3; TE100: 236.3).
- **Bore:** round. 47.3 at s 72, opening steadily to 59.0 at the throat, a 6° half-angle taper. The
  v3 +10 is about 52 at the same point. The bigger bore does most of the shortening: SH05 is tuned
  like a plain v3 +10 cut down by a little over 10 mm.
- **Mouth:** a rolled lip, radius 4.0 mm, curl wall 2.0 mm. 67.0 inside, 69.0 outside.
- **Walls:** 3.0 at the joint, 2.5 along the runner, 2.0 in the curl.
- **Fit (study frame, reconstructed):** highest point 10.8 mm above the filter top, about 5 mm lower
  than the v3 +10's bell; mouth 69.0 across against about 71; 8.0 mm to the next unit. The body
  between s 100 and s 128 is fatter than the v3 +10's (up to 62.6 outside against about 57).
  Cold-fit one part first.
- **Checks:** one watertight body, 69.6 cm³. The STEP reads back as one valid solid and needed no
  repair. The bore is within 0.03 mm equivalent diameter of the design at 57 stations.

## Model results

Case N, 1.0 mm grid, open box, whp change against your v3 +10, scaled to the BT run:

| | 6–9k | 9–10k | 10,000 | 10,500 | 11,000 | 11,500 | 11,750 | 12,000 | 10–12k | 11.5–12k |
|---|---|---|---|---|---|---|---|---|---|---|
| **SH05** | −0.2 | +0.3 | −0.8 | −1.6 | −1.7 | +0.3 | **+1.3** | **+1.4** | −0.6 | **+1.0** |
| TE100 | +1.6 | +2.0 | +1.9 | +0.7 | +0.2 | −0.1 | +0.3 | +0.6 | +0.6 | +0.3 |

- SH05's worst point is −1.9 at 10,750. Its peak is 97.8 at 11,750, against 97.9 at 11,000 for the
  v3 +10 model (BT run: 98.0 at 11,000).
- Grid check: 0.7, 1.0 and 1.6 mm agree within 0.08 whp at seven speeds.

![SH05 vs TE100](sh05_dyno.png)

**Engine sets,** 9–12k on the 1.6 mm grid (N on 1.0 mm), against the v3 +10:

| | N | L | P | Q | S | X | Y |
|---|---|---|---|---|---|---|---|
| SH05, 11.5–12k avg | **+1.0** | −0.2 | −1.8 | −0.1 | −1.2 | +0.2 | −1.8 |
| SH05, 10–12k avg | −0.6 | 0.0 | −0.7 | 0.0 | −0.7 | 0.0 | −1.0 |
| TE100, 11.5–12k avg | +0.3 | **+3.6** | +0.9 | +0.9 | −1.5 | −2.3 | +1.3 |
| TE100, 10–12k avg | +0.6 | +2.7 | +2.1 | +0.8 | +0.6 | −1.4 | +2.3 |

- SH05's top-end gain shows clearly only in case N. That is the least certain part of the prediction.
- TE100's 10–12k average is positive in every set except X. At 11.5–12k it loses in S and X.
- SH05 beats TE100 at 11.5–12k in N, S and X, and loses to it in L, P, Q and Y.

## What the dyno test tells you

Run FS10, SH05, TE100, FS10 on the same day, three or more WOT pulls per block. Hold coolant and
intake air temperature at the start of each pull, and log lambda. Count a difference only if it
beats 2 × scatter × √(1/n₁ + 1/n₂), where scatter is the pull-to-pull standard deviation of the
FS10 pulls.

| What you see | What it means | Next step |
|---|---|---|
| SH05 +1 or more at 11,750–12,000 and −1.5 or so at 10,500–11,000; TE100 up at 9,500–10,500 and near zero above 11,250 | The base model (N) is about right | Pick by where you ride. Above about 11,500 most of the time, SH05; otherwise TE100 |
| SH05 flat or down above 11,500; TE100 up across 10–12k | Long tuning wins on this engine (L, P, Q, Y) | TE100, and possibly longer (+110) |
| SH05 up above 11,000; TE100 down by 1–3 above 11,000 | The engine wants a shorter intake (X) | Explore shorter; TE100 is the wrong direction |
| Neither moves outside the scatter | Installed effects dominate, or the model overstates both | Keep FS10; look at the lid and filter first |

## How it was chosen

- **Search:** 90 designs generated with the TE100 geometry code on the v3 +10 centreline:
  - length −25 to 0 mm against the v3 +10;
  - throat 50–62 mm;
  - lip radius 2.4, 4, 6 and 8 mm, with the throat limited so the mouth stays at or under 72 mm
    outside.
- **Losses:** the same accounting as TE100. Lip loss comes from the radius over the throat and is
  quoted at rim velocity; the v3 +10 reference uses its own bell's loss (K 0.147).
- **Runs:** case N, 1.6 mm grid, 9–12k. The finalists then ran 3–12k and the six other engine sets.
- **Findings:**
  - No short design beats the v3 +10 on the 10–12k average. The best are −0.16 at the v3 +10's
    own length and −0.21 at −5 mm.
  - The 11.5–12k average peaks at about +1.3 for −5 to −10 mm with a big throat. Shorter than that
    moves the gain past 12,000: at −15 mm and 62 throat it reaches +2.4 at 12,000, but the 11.5–12k
    average falls.
  - Lip radius changes the 10–12k average by 0.3 whp at most (0.5 at 11.5–12k). On a short
    stack, length and bore decide the result. The rolled lip was kept because you asked for it and
    because a 2.0 mm curl prints well.
- **Pick:** SH05 (−5 mm, 59 throat, r 4) had the best 11–12k average in case N among the short
  designs (+0.1) and was the least bad of the finalists across the engine sets. SH-05_D62_r4 gives
  a stronger 12,000 signal (+1.95) for a deeper hole (−2.3).

## Files

- `parts/short_SH05_step.zip`, `parts/short_SH05_stl.zip`: the part. Print three. Notes are in
  `parts/short_SH05_readme.txt`.
- `geometry/SH05/`:
  - `design.json`, `design_id.csv`, `design_upper.csv`, `sections_box.csv`, `geom_report.json`;
  - `bore_check.csv`, the STL against the design every 2 mm;
  - `build.json`.
- `results/`:
  - `dyno_curves_scaled.csv`, `bands_vs_v3p10.csv`;
  - `SH05_by_engine_set_9-12k.csv`, `TE100_by_engine_set_9-12k.csv`;
  - raw runs: `sh05_main_raw.csv` (1.0 mm), `sh05_cases_raw.csv`, `sh05_grid_raw.csv`;
  - `grid_check_sh05.csv`.
- `results/search/`: the 90-design search (spec, designs, geometry table, raw runs, ranking) and the
  finalists' 3–12k and engine-set runs.
- `scripts/`:
  - `dyno_sh05.py` and `layout_sh05.py`, the figures;
  - `check_part.py`, the mesh checks.
- The geometry generator is `../e118_redesign/scripts/make_long_geom.py`. It now takes
  `"route": "base"` to follow the v3 +10 centreline. The search is `geo_search.py` with `turn_extra`
  0, and the CAD builder is `../e118_redesign/cad/build_upper.py`.

## Limits

- **Model, not dyno.** These are the T29 model's numbers scaled to the BT run. Neighbouring speeds
  scatter by about ±0.5 whp.
- **Open box only.** SH05's mouth is farther from the lid and filter than TE100's, so installed
  effects should be smaller for SH05. That was not modelled separately.
- **Nothing above 12,000.** The BT run stops at 12,000, and a short stack's gain keeps rising past
  it. If your shift point is well above 12,000, SH05 looks better than these numbers show.
- **The fit is estimated.** The airbox frame is reconstructed, not measured.
