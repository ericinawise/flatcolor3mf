# New upper on the E118 base

**Question:** keep the E118 base as it is up to just past the lip that seals into the airbox. Above that,
design a better shape, size and fit inside the airbox: one that makes more power from 10,000 to 12,000 rpm,
holds the gain across that whole band, and doesn't fall away at the top.

**Short answer:** no upper that fits in your airbox does that. In the model, your v3 +10's upper is already as
good as a stack gets for 10–12k. The numbers below are model changes scaled to the BT Moto run, not dyno results.

- **Shapes that fit:** 736 designs were tried, 660 of them small enough to fit under your lid. None of the 660
  gains at every speed from 10,000 to 12,000.
- **Best shape that fits ("Fit A"):** within ±0.16 whp of the v3 +10 everywhere, in all seven engine-assumption
  sets. It is the same stack as far as the engine can tell, so it is not worth printing.
- **Every other shape that fits trades:** what it gains at 10,000–10,750 it loses at 11,250–12,000, along one
  line: high-band change ≈ −0.36 − 0.58 × low-band change. The earlier `opt_study` found nearly the same line
  (slope −0.61) with a different solver.
- **Only much longer runners gain everywhere in 10–12k:** at least 100 mm longer than the v3 +10, which is about
  E118 length. The +100 mm runner gives +0.3 to +2.4 whp in the main case, but in the other engine sets its worst
  10–12k point ranges from −4.1 to +1.4. They also need room your box doesn't have.

No CAD was built this time: the only shape worth building would need space the airbox doesn't have.

![Every design: low-band change against high-band change](trade_map.png)

## What your fit report changed

You found the E118 would not let the lid close: the lid pushed it into the filter.
- **E118 size:** in the study's reconstructed frame the E118's top is 47.1 mm above the filter, and its body is
  about 40 mm tall where it lies over the filter.
- **Real lid height:** the lid there must be lower than the reconstructed 52 mm, roughly 44–45 mm or less.
- **Oval84:** about 2 mm taller than the E118 at every station over the filter (48.5 vs 46.9 mm) and closer to the
  filter. It will almost certainly not close either. A warning has been added to the Oval84 build notes.

The new upper was therefore limited to what fits under a lid about 42 mm above the filter, with at least 14 mm of
air above the rim (`results/envelope.txt`). The v3 +10's rim top is 15.4 mm above the filter. Keeping the v3 +10's
own route:

| Length change vs v3 +10 | Rim top above the filter | Mouth axis to a 42 mm lid | Fits? |
|---|---|---|---|
| −10 mm | 6 mm | 51 mm | yes |
| 0 | 16 mm | 41 mm | yes |
| +10 mm | 26 mm | 30 mm | yes, at the limit |
| +20 mm | 36 mm | 20 mm | no |
| +30 mm | 45 mm | 10 mm | no |

Tipping the mouth further forward doesn't buy length. It raises the rear lip, and drops the front lip into the
space ahead of the stacks. Anything longer has to bend forward and lie in the gap over the filter, which is
exactly where the E118 and the Oval84 run out of room.

## What was run

All runs use the T29 study's solver (`engine.cpp`) and its case N inputs, as in the E118 review.
- **Base:** below s = 72 mm (just past the seal ring) the bore is the study's v3 +10 bore, which is also the E118's base.
- **Upper:** above that it is described by four variables:
  - length change;
  - bore where the bellmouth starts;
  - a mid-body bulge or waist;
  - bellmouth lip radius and flare length.
- **Losses:** entry loss is 0.05 for a proper bellmouth. A bend adds 0.15 dynamic heads per 100° at its own bore.
- **Box volume:** the clean box loses the volume the bigger upper displaces.

| Stage | Designs | Settings | Speeds |
|---|---|---|---|
| Screen | 186: length −20 to +30 mm, top bore 46–58 mm, bulge/waist ±3 mm, lip radius 6 or 10 mm | 1.6 mm grid, 13 cycles | 10,000–12,000 every 250 |
| Fine search, inside the fit | 540: length −8 to +8 mm, top bore 51–57 mm, waist 0 to −3 mm, lip radius 6–10 mm, flare 1–2 × the radius | same | same |
| Long runners, for context | 10: +40 to +120 mm, bore 50 or 54 mm, 8 mm lip, 100° bend | same | same |
| Confirmation | Fit A, Fit B and the +100 and +120 runners | 1.0 mm grid, 16 cycles | 3,000–12,000 every 250 |
| Other engine sets | same four | S, L, P, Q, X, Y at 1.6 mm | 9,000–12,000 every 250 |
| Grid check | same four | 0.7, 1.0 and 1.6 mm | seven speeds |
| Lid proximity | v3 +10 and two shorter twins | 1.6 mm | 10,000–12,000 |

**Scaling:** change in whp = BT whp(rpm) × torque change ÷ stock-model torque. The v3 +10 model sits within
0.4 whp of the BT line.

**Noise floor:** a copy of the v3 +10 built from the same four variables differs from the study's exact v3 +10
profile by up to 0.5 whp. Its bellmouth curve is a slightly different shape. So differences under about
0.5 whp are within what the model can resolve.

## Results

![Simulated wheel hp vs the BT run](redesign_dyno.png)

**Case N, 1.0 mm grid, change vs your v3 +10** (scaled whp):

| Design | What it is | 10–12k worst | 10–12k mean | 10,000 | 10,500 | 11,000 | 11,500 | 12,000 | 7.5–9k mean | 4–6k worst |
|---|---|---|---|---|---|---|---|---|---|---|
| **Fit A** (steadiest that fits) | +4 mm, 57 mm top bore, 3 mm waist, 8 mm lip over 16 mm | −0.11 | −0.00 | +0.05 | +0.07 | +0.03 | −0.08 | −0.11 | 0.00 | −0.12 |
| **Fit B** (best 10–12k mean that fits) | +4 mm, 51 mm top bore, 3 mm waist, 6 mm lip over 12 mm | −2.05 | +0.16 | +1.70 | +2.14 | +0.01 | −2.05 | −0.79 | −0.05 | −1.58 |
| +100 mm runner (does not fit) | 50 mm bore, 8 mm lip, 100° bend | +0.31 | +0.76 | +2.37 | +0.74 | +0.42 | +0.41 | +0.32 | +2.69 | −1.93 |
| +120 mm runner (does not fit) | 54 mm bore, 8 mm lip, 100° bend | −0.03 | +1.29 | +2.72 | +2.10 | +1.23 | −0.03 | +0.63 | +2.78 | −1.55 |

Peaks of the scaled curves: v3 +10 98.0 @ 11,000; Fit A 98.0 @ 11,000; Fit B 98.6 @ 10,750; +100 runner
98.4 @ 11,000; +120 runner 99.2 @ 11,000.

**Across the six other engine-assumption sets** (1.6 mm grid, 10–12k, change vs v3 +10):

| Design | Worst speed, range over the sets | Band mean, range over the sets | 12,000, range over the sets |
|---|---|---|---|
| Fit A | −0.16 to −0.08 | −0.08 to +0.03 | −0.06 to +0.02 |
| Fit B | −2.46 to −0.74 | −0.45 to +1.06 | −1.90 to +0.64 |
| +100 mm runner | −4.05 to +1.41 | −1.47 to +2.82 | −4.05 to +2.20 |
| +120 mm runner | −4.07 to +1.14 | −1.23 to +3.30 | −4.07 to +1.97 |

The long runners are midrange parts first: +4.9 to +6.1 whp at 8,250, like the Oval84. Their 10–12k result
depends on the engine assumptions, and in sets Q, S and X both lose at 12,000.

**Grid check:** at 0.7, 1.0 and 1.6 mm the four designs agree within 0.1 whp at every checked speed from 10,000 to
12,000, and within 0.4 whp at 8,250 (`results/confirm_grid.csv`).

**Lid proximity (sensitivity only).** If the real lid sits close over the v3 +10, it adds acoustic length at the
mouth. Here that is modelled with the radial-gap formula from the Oval84 installed study. That formula overstates
the effect when the gap is close to the mouth radius, as it is here. A shorter twin with the same open-box result
(4 or 8 mm shorter) gets about 4 or 7.5 mm more headroom:

| Lid height above the filter | Comparison | 10,000 | 10,500 | 11,000 | 11,500 | 12,000 |
|---|---|---|---|---|---|---|
| 43 mm | v3 +10 under the lid vs open box | +1.86 | +2.72 | −0.27 | −2.21 | −0.51 |
| 43 mm | 8 mm shorter twin vs v3 +10, both under the lid | −0.62 | −1.08 | +0.49 | +0.67 | −0.25 |
| 36 mm | 8 mm shorter twin vs v3 +10, both under the lid | −1.29 | −1.01 | +1.31 | +0.66 | −0.35 |

Extra headroom doesn't escape the trade either. It shifts the tune up, buying 11,000–11,500 with 10,000–10,500.
It does say the real v3 +10 may peak a little lower than the open-box model if the lid is close, which a clay check
can settle.

## Opinion

1. **Keep the v3 +10 for 10–12k.** Inside the space your airbox has, its upper is already on the best trade line.
   Fit A matches it within the model's noise; nothing else that fits does better across the whole band.
2. **A stack can only move power around inside 10–12k.** The tune is set by the narrow port and throttle-body
   sections below the stack, as the T29 audit found. The wide upper can slide power between 10,000–10,500 and
   11,500–12,000 (Fit B shows how), but it can't lift the whole band.
3. **The E118's gains came from length,** and that length doesn't fit. Even with room for a +100 mm runner and a
   proper bellmouth, the 10–12k gain is under 1 whp in the main case and changes sign across the engine sets.
   The robust gain is at 7,500–10,000.
4. **For more power across 10–12k, look outside the stacks.**
   - Intake air temperature: every 3 °C cooler at the intake is about 1% more air, roughly 1 whp at 98 whp.
   - A tune made on this bike on a dyno.
   - The exhaust.
5. **Two clay checks are worth doing before printing anything that goes near the lid:**
   - lid height over the v3 +10 lip;
   - lid height over the back of the filter, about 40–75 mm ahead of the stack row.

## Files

| Path | Contents |
|---|---|
| `trade_map.png`, `redesign_dyno.png` | The two figures |
| `scripts/upper.py` | Parametric upper on the v3 +10 / E118 base, solver input builder |
| `scripts/screen.py` | First screen. Run from a copy of the study's `study/` with `./engine` built: `python -I screen.py <scripts_dir> <out.csv> 4` |
| `scripts/mk_refine.py` | Writes the fine-search and long-runner design lists |
| `scripts/runset.py` | Runs a design list: `python -I runset.py <scripts_dir> <designs.json> <out.csv> 4 main\|refine\|band\|cases\|casesband\|grid` |
| `scripts/rank_screen.py`, `scripts/rank_set.py` | Rankings vs the v3 +10 |
| `scripts/analyze_confirm.py` | Bands, scaled curves and grid check for the confirmation runs |
| `scripts/trade_map.py`, `scripts/dyno_chart.py` | Figures |
| `scripts/layout_path.py`, `scripts/envelope.py` | Box-frame route and rim positions behind the fit table |
| `results/*_raw.csv` | Every solver output: screen, fine search, long runners, confirmation (N, other sets, grid), lid runs |
| `results/*_ranked.csv`, `results/trade_map.csv` | Per-design summaries |
| `results/confirm_bands_N_1mm.csv`, `results/confirm_bands_cases.csv`, `results/confirm_grid.csv`, `results/lid_bands.csv` | The tables above |
| `results/dyno_curves_scaled.csv` | Scaled whp curves for the chart |
| `results/*.json` | Design lists as run |
| `results/envelope.txt` | Rim positions in the box frame for each length and mouth angle |
