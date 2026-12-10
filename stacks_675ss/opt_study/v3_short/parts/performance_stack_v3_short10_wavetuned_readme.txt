675SS performance stack v3: 10 mm shorter, wave-tuned bore (S-7)
=================================================================

What this is
  Your uploaded stock_length_performance_stack_v3.step, made 10 mm shorter through its upper bend,
  with the bore re-tuned so the intake pulse still lands across 10,000-12,000 rpm.
  Files: performance_stack_v3_short10_wavetuned.step (one solid, mm) and .stl (one watertight body, mm).

What changed outside
  - Length: the upper bend (13.8 to 50.3 degrees, 38 mm of centreline) is rebuilt as one constant-radius
    bend 28 mm long. Centreline radius 43.9 mm (the original bend runs 51 to 76).
  - Height: 134.4 mm, TB end face to the top of the lip (was 143.4). The mouth, lip and bell are exactly
    as drawn, moved 9.85 mm back along the bend: 8.9 mm lower and 4.2 mm toward the inside of the bend.
    The mouth points the same way as before.
  - Unchanged: the 44 socket, flat ledge, 40.5 ring, clamp seat, bands, seal flanges, groove and tab
    (everything below the start of the upper bend).
  - The two half-round beads on the bend are kept, at the same relative positions, so they sit 11.9 mm
    apart instead of 16.1. If they locate anything, check that it still fits.

What changed inside (x = mm from the lip crest along this part's own centreline)
  - Lip and outer flare (x 0-6): unchanged.
  - The flare now runs on down to 43.0 at x 15 (the uploaded part opens out to 50 there).
  - Taper 43.0 -> 40.1 by x 38, then held at 40.1 to x 96. 40.1 is the uploaded part's own narrowest point.
  - It rejoins the original bore above the 40.5 ring. Toward the engine the bore only narrows or runs
    straight, except the original part's own 0.4 mm rise into the ring.

Checks
  - One valid solid, 111.7 cm3 (the uploaded part is 93.6). The STEP reads back as one valid solid.
  - The STL is one watertight body.
  - Bore within 0.13 mm of target along the bend (mean -0.01) and within 0.21 mm in the bell.
  - Thinnest wall 3.99 mm (the uploaded part has 2.8 under the groove). Walls listed below include the beads.

Modelled power (handoff 1D model, fit A, applied to BT Moto's 98 hp run, change vs stock stacks)
                         10,000  10,500  11,000  11,500  12,000   10-12k avg
  this part (finest)      +0.11   +0.49   +0.22   +0.08   +0.48     +0.27
  uploaded v3 (finest)    -0.80   -0.95   +0.08   +1.31   +0.82     +0.11
  stock-length wave-tune  +0.09   +0.40   +0.23   +0.27   +0.33     +0.28
  - At 250 rpm steps (0.35 grid) its lowest point in 10-12k is -0.18 whp at 11,250.
  - From 6,000 to 9,500 it stays within -0.07 to +0.29 whp. The uploaded v3 swings from -0.9 to +1.2.
  - Being shorter does not add gain. Across 58 length and bore designs screened, more at 11.5-12k always costs
    more at 10-10.5k, and the 10-12k average tops out around +0.3 whp. Shortening moves the tune up
    the rev range; the narrower bore brings it back down.
  - Not in the model: the tighter bend (radius 43.9 vs 51-76) adds some bend loss, roughly 0.1 whp.
    All of these numbers are inside dyno run-to-run spread (about +/-0.5 whp).

Print and fit
  - Print it like the uploaded v3: TB end down, tree supports under the inside of the bend.
  - It is an unvalidated prototype. Check the lid and airbox with it fitted, then do a same-day,
    back-to-back dyno against the stock stacks before you trust any gain.

Bore table
x = mm from the lip crest along this part's own centreline; v3 = the uploaded part's bore at the same feature
(lip, x 0-6, unchanged; walls include the two beads where they sit)
     x    v3 D   new D  meas D   wall
   5.0   55.28   55.28   55.09       
  10.0   51.22   48.40   48.19       
  15.0   50.00   43.01   43.07       
  20.0   49.90   42.90   42.90   7.43
  25.0   49.50   42.50   42.49   7.48
  30.0   48.76   41.76   41.72   9.12
  35.0   47.72   40.72   40.66   7.43
  40.0   46.48   40.10   40.09   7.15
  45.0   45.23   40.10   40.09   6.42
  50.0   44.49   40.10   40.10   6.16
  55.0   44.06   40.10   40.09   5.96
  60.0   43.47   40.10   40.09   4.64
  65.0   42.59   40.10   40.09   5.36
  70.0   42.39   40.10   40.09   5.11
  75.0   42.24   40.10   40.09   5.04
  80.0   41.75   40.10   40.09   5.31
  85.0   41.20   40.10   40.09   4.54
  90.0   40.56   40.10   40.09   4.21
  95.0   40.21   40.10   40.10   4.01
 100.0   40.47   40.47   40.43   6.09
bore error vs target: bend mean -0.008, max 0.133; bell max 0.210 mm; min wall 3.99 mm
