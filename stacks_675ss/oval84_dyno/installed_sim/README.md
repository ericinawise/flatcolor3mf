# Oval84 installed in the airbox

**Question:** the Oval84 bends forward and lies right over the air filter. Does that hurt the
simulated gains?

**Short answer:** partly.
- **Midrange gain survives.** It shrinks a little and moves about 250 rpm lower: roughly +5 to +5.5 whp at 8,000 instead of +5.9 at 8,250.
- **10–11.5k band average is unchanged** at about +0.5 to +0.8 whp.
- **Small top-end gain turns into a loss at 11,250–12,000** when compared with the v3 +10 as the study modelled it: about −0.3 to −2.1 whp at 11,500, mid case −1.2.
- **Filter coverage is the smallest of the three effects.** The losses come from the mouths sitting in the shallow space between filter and lid.

**Correction (added later):** an earlier version of this note said the study puts the v3 +10
about 16 mm under the lid. That was wrong. 16 mm is how high its lip sits above the filter.
In the study's reconstruction the lid is 37–45 mm above that lip, so the lid barely affects
it, and the "open-box v3 +10" comparison is the one to use. The "both installed" rows below
only apply if a clay check finds the lid much lower than reconstructed.

**Fit warning (added after the E118 cold fit):** the E118 would not let the lid close; the lid pushed it into
the filter. Its top is 47.1 mm above the filter in the reconstructed frame, so the real lid is lower than the 52 mm
used here, roughly 44–45 mm or less. The Oval84 is about 2 mm taller than the E118 over the filter (48.5 vs 46.9 mm),
so it most likely will not close either. See `../../e118_redesign/README.md`.

![Oval84 vs v3 +10](oval84_installed.png)

## What the study's model could not see

The T29 study treats the clean side of the airbox as one lumped 4.2 L volume. Every mouth
sees the same pressure, so where a mouth sits in the box makes no difference.

The airbox photo shows what that misses. The flat panel filter fills the lower box. The
Oval84 folds forward and lies over the back of the filter. Its rims sit about 3 mm above
the mesh and 3 mm below the lid, using the study's reconstructed 52 mm lid-to-filter height.
The mouths face forward along a 52 mm slab of air.

This re-run keeps the study's solver (`engine.cpp`), its case N inputs and its finest
settings: 1.0 mm intake grid, 3 mm exhaust grid and 16 cycles, every 250 rpm from 3,000 to
12,000. The driver reproduces the study's Oval84 ("Roll") exactly: 63.148 N·m at
11,500 rpm. It then adds three installation effects.

| Effect | What it represents | How it enters the solver | Low / mid / high |
|---|---|---|---|
| Filter shadow | Tube bodies 3 mm over a strip of filter about 28 mm deep: the filter starts 48 mm ahead in the study's sketch, the mouth plane at 74 mm. Also covers uneven loading in front of the mouths. | Filter drop at 0.07 kg/s scaled by 0.15/(1−f) + 0.85/(1−f)², the solver's own linear and quadratic split | f = 0.08 / 0.15 / 0.25 → 292 / 338 / 428 Pa (vs 250) |
| Mouth confinement | Lid and filter 3 mm from the top and bottom of each rim, so air can't wrap round the rim there | Extra entry loss at mouth velocity, on top of the study's 0.30 | +0.10 / +0.20 / +0.35 |
| Slab inertance | Air drawn along a 52 mm slab instead of out of open volume. This adds acoustic mass at the mouth and pulls the tune lower. | Extra end length at mouth diameter. Half-cylinder spreading in a 52 mm slab, from 24.5 mm out to 80–150 mm, gives 16–25 mm. | +10 / +18 / +25 mm |

**Fairness check (sensitivity only).** Your v3 +10 (F) faces the lid. In the study's
reconstruction its highest lip point sits 15.4 mm above the filter, leaving 37–45 mm to the
52 mm lid; this is not measured. A gap that size has little effect. In case the real lid is
much lower, F is also run as if the gap were about 16 mm. A radial gap of that height adds
about 23 mm of acoustic length, from A·ln(R/r)/(2πh):

| Case | Extra entry loss | Extra end length |
|---|---|---|
| `F_lid` | +0.15 | +15 mm |
| `F_lid_hi` | +0.30 | +25 mm |

**Scaling.** The study's convention is used: change in whp = BT whp(rpm) × ΔT / T_V2, with
T_V2 the stock-approximation torque. These are model differences scaled to the 98 hp BT
run, not dyno predictions. Neighbouring speeds scatter by about ±0.5 whp, so the band
averages are more trustworthy than any single speed.

## Results

All values are changes in scaled whp.

**Against the open-box v3 +10** (the comparison the study made):

| Oval84 case | 4–6k worst | 8,250 | Peak gain | 10–11.5k mean | 11,500 | 12,000 |
|---|---|---|---|---|---|---|
| Study (open box) | −1.89 | +5.87 | +5.87 @ 8,250 | +0.67 | +0.55 | +0.36 |
| Filter shadow only (f 0.15) | −1.91 | +5.82 | +5.82 @ 8,250 | +0.53 | +0.38 | +0.21 |
| Mouth confinement only (+0.20) | −1.88 | +5.59 | +5.59 @ 8,250 | +0.23 | −0.10 | −0.12 |
| Slab inertance only (+18 mm) | −1.69 | +5.22 | +5.82 @ 8,000 | +1.48 | −0.51 | −0.54 |
| **Installed, low** | −1.86 | +5.78 | +5.78 @ 8,250 | +0.84 | −0.27 | −0.48 |
| **Installed, mid** | −1.70 | +4.94 | +5.49 @ 8,000 | +0.84 | **−1.19** | −1.05 |
| **Installed, high** | −1.49 | +3.94 | +5.10 @ 8,000 | +0.54 | −2.13 | −1.60 |
| Abrupt-step channel (floor) | −1.50 | +2.63 | +3.10 @ 8,000 | −1.43 | −3.96 | −3.30 |

**Both installed** (only if the v3 +10 really sits about 16 mm under the lid; the study's
geometry says 37–45 mm):

| Comparison | 4–6k worst | 8,250 | Peak gain | 10–11.5k mean | 11,500 | 12,000 |
|---|---|---|---|---|---|---|
| Oval84 low vs `F_lid` | −2.82 | +5.15 | +5.24 @ 8,000 | +0.39 | +1.40 | +0.28 |
| **Oval84 mid vs `F_lid`** | −2.66 | +4.31 | +5.58 @ 8,000 | +0.39 | **+0.48** | −0.30 |
| Oval84 high vs `F_lid_hi` | −1.56 | +2.78 | +4.92 @ 8,000 | +0.07 | +0.47 | −0.94 |
| `F_lid` vs open-box F | −1.55 | +0.63 | — | +0.45 | −1.67 | −0.76 |
| `F_lid_hi` vs open-box F | −1.42 | +1.16 | — | +0.48 | −2.60 | −0.67 |

## What it means

1. **The cost is the confinement, not the filter coverage.** Covering about 15% of the filter
   costs about 0.15 whp at 11,500. The 3 mm gaps above and below each rim cost more: they add
   entry loss and acoustic mass, which retunes the stack about 250 rpm lower. That moves
   power from 11,250–12,000 down to 10,000–10,750. Installed, the mid case gains +1.2 to +1.4 at
   10,500–10,750 and loses about 1.2 at 11,500.
2. **The 8,000 rpm gain is robust.** Every realistic case keeps +3.9 to +5.8 whp near
   8,000–8,250. Only the deliberately harsh abrupt-step model takes it below +3.
3. **The 3–4 whp at 11,500 target is still out of reach.** No case gets there, which matches
   the audit. Installed, the Oval84 is a midrange stack, not a top-end one.
4. **The 5,500 dip stays.** It is −1.5 to −1.9 against the open-box F in every case.
5. **What decides it is measurable.** Two clay checks, described below, settle it.

## Measurement that settles it

Both checks are done with modelling clay and the lid fully seated.

1. **Lid gap over your v3 +10.** Put a clay pad on the v3 +10 lip, close the lid, open it and
   measure the squashed thickness. The study's geometry predicts 37–45 mm. If it is 25 mm or
   more, use the "open-box v3 +10" rows. Only if it is around 16 mm do the "both installed"
   rows apply.
2. **Lid-to-filter height where the Oval84 mouths would sit.** Put a clay column on the filter
   frame about 75 mm ahead of the stack row. Under 52 mm, the Oval84 will not fit with 3 mm
   gaps and the high case applies, or it may not close at all. Over 60 mm, the low case
   applies.

On the dyno, compare v3 +10 / Oval84 / v3 +10 back to back. Look at 8,000 and 10,500 as well
as 11,500. If the Oval84 shows the 8k gain but loses above 11,000, that is this
confinement effect.

## The abrupt-step test

The first version of the slab model was a constant 52 × 77 mm channel ending in an abrupt
1.8:1 step into the mouth. It cost 2–3 whp at 11,500.

A split test (`results/split_check.csv`, `results/taper_check.csv`) separated the causes:
- **Volume:** removing the same 0.54 L from the box does almost nothing.
- **Implementation check:** a channel at the mouth's own diameter matches a plain end extension exactly.
- **The step itself:** a one-cell area step in this quasi-1D solver costs about 1 N·m more than the same channel with a gradual convergence. The gradual version behaves like an end extension of matching acoustic mass.

So the installed cases use end length, and the step model (`R_step45`) is reported only as
a pessimistic floor.

## Files

| File | Contents |
|---|---|
| `scripts/installed.py` | Driver. Run it from a copy of the study's `study/` folder with `./engine` built: `python -I installed.py out.csv 4 main` for the full sweep, or `split` for the split test. |
| `scripts/summarize.py` | Pairs every case against F, `F_lid` and `F_lid_hi` and writes the band table. |
| `scripts/chart.py` | Draws `oval84_installed.png`. |
| `scripts/pair.py` | Pairs the split test. |
| `results/main_raw.csv` | All 444 solver outputs (12 cases × 37 speeds), with filter drop, entry K and clean volume per run. |
| `results/installed_hp_vs_ref.csv` | Scaled whp per speed, each case against each reference. |
| `results/installed_bands.csv` | Band summaries. |
| `results/split_raw.csv`, `results/split_check.csv`, `results/taper_check.csv` | Slab-model checks. |

Health of the runs: mass balance error at most 0.15%, cell drift 0, no failed runs.
