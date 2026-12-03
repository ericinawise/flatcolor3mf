# Bellmouth-only study (factory stack length kept), against BT Moto's curve

**Model results only, not a dyno run.** Tool: the 1D gas-dynamics solver from the cut-line handoff (native port),
with three runners on one airbox. Every bell is compared with a stock control at the same rpm, engine fit and
grid. The change in torque is applied to BT Moto's published 93-octane curve. Engine fit A is nominal, with
fits B–D as a spread.

![result](charts/bell_result_final.png)

## Bottom line

1. **Reshaping only the bell can't add net power.** Long flares (cones at 15–35° and a 25 mm trumpet, 58–62 mm
   crest) move about **0.4–0.5 whp into 10,750–11,750**, peaking around +1.2 to +1.7 at 11,500. They take about
   **0.5–0.85 whp out of 9,500–10,250**. Averaged over 10,000–12,000 the change is about zero.
2. **Bell angle and the airflow around the mouth hardly matter.** Taking entry loss from the stock level (about
   0.04) to ideal (0.02) is worth +0.04 whp. Even a badly crowded mouth (0.25) only costs about 0.4 whp at the top.
3. **Coarse grids overstated every gain.** The first sweep (2.5 and 1.6 mm cells) showed +1.0 whp across
   10,000–12,000. Refining to 0.5 mm shrinks it steadily toward zero (chart, bottom right).
4. **The same applies to TE1.** Rebuilt exactly as the handoff built it, TE1 matches the handoff's 1.6 and 1.2 mm
   numbers to the hundredth. On finer grids its 10,000–11,000 gain disappears (−0.4 whp at 0.5 mm). It keeps about
   +0.7 to +1.0 at 11,500–12,000.

   ![TE1](charts/te1_recheck.png)

With a shift at 11,500 you land around 9,500–10,000 after each upshift, and that is where the long-flare bells
lose. For this engine and this model, the bell isn't where the power is.

## Shapes tested

The lip stays at the factory position and everything below the bell is stock. Shapes:

- circular-arc bells with 53, 60 and 64 mm crests (the 60 mm one is a stock check and comes out at 0.00 everywhere)
- elliptical bells with 55, 60 and 64 mm crests and 12–30 mm long flares
- trumpets: 45 → 60 mm over 25 mm, and 45 → 64 mm over 35 mm
- straight cones at 15°, 25° and 35° flare

The 64 mm crest cap keeps the rolled lips clear of each other at 77 mm pitch. See `charts/bell_shapes.png` and
`charts/bell_all_deltas.png`.

## Numbers (engine fit A, whp change against stock)

| Bell | 10–12k avg, 1.6 mm | 10–12k avg, 0.5 mm | 10,750–11,750, 0.5 mm | 9,500–10,250, 0.5 mm |
|---|---|---|---|---|
| Cone 25° (45 → 60 mm) | +0.90 | +0.25 (extrapolates to about 0) | +0.71 | −0.47 |
| Trumpet 25 mm (45 → 60 mm) | +0.89 | +0.21 (extrapolates to about 0) | +0.86 | −0.78 |

The full table for all shapes, engines A–D and the 2.5 and 1.6 mm grids is in `data/bell_summary_full.txt`. The
largest last-cycle settling (change in VE between the final cycles) is 3.3e-4.

## Not modelled

- 3D flow in the box: the lid, the neighbouring stacks, the direction air arrives from the filter. This only enters
  through the entry-loss sweep above.
- The real stock bell profile. The model's stock bell is 60 → 45 mm over 7.5 mm. If the real rubber bell is
  already a longer flare, the long-flare result above is already in the stock part.
- Tune-specific fuelling.

## Files

| File | What it does |
|---|---|
| `bell_study.py` | runs the sweeps |
| `analyze_bell.py` | tables |
| `plot_bell.py`, `plot_final.py` | charts |
| `te1_check.py` | TE1 re-check |

`data/` holds every run. To reproduce, run `python bell_study.py <handoff StackStudy/solver-with-libfast dir>
shapes|fine|kfixed|ksens|conv`.
