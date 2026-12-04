# MX1: best cut-line stack set the model can find (fine grid)

**These are model results, not a dyno run.** The tool is the 1D gas-dynamics solver from the cut-line handoff
(native port), with three runners on one airbox. Every result is compared with a stock-stack control at the same
rpm, engine fit and grid. The change is applied to BT Moto's best published 675SS run (93 octane, flash plus full
exhaust).

![MX1 on BT's run](charts/mx1_on_bt.png)

## The set

| Runner | Bell | Length vs stock | Lip OD |
|---|---|---|---|
| Left | S48: 48 mm mouth, 46 mm neck, 6 mm blend | **+12 mm** | 60 mm |
| Centre | S52: 52 mm mouth, 49 mm neck, 10 mm blend | **+8 mm** | 74 mm |
| Right | S52 | **+4 mm** | 74 mm |

![sections](charts/sections_MX1.png)

All three runners are different on purpose. The longer, smaller-mouth runners pull their tuning down into
10,000–10,500 rpm, and the staggered lengths spread the three peaks so the losses stay small.

## How it was found

1. **Single-runner screen at 0.9 mm.** Each runner position was changed alone (others stock), from 6,000 to
   12,000 rpm. That covered 45 designs per position: the factory shape and four printed bells, from −20 to +20 mm.
2. **Ranking.** All 125,000 L/C/R combinations were ranked by adding the single-runner effects. Sets that dropped
   more than 0.5 whp at any rpm were excluded, and so were lengths above +12 mm, to keep about 38 mm to the lid.
3. **Full-set check at 0.7 mm.** The top sets were re-run with all three runners changed together, every
   250 rpm.
4. **Confirmation of MX1** on the 0.5 mm grid, on engine fits B, C and D, and down to 3,000 rpm.

## Numbers (whp change vs stock stacks, on BT's scale)

| Check | 6–12k avg | 9.5–10.5k | 11–12k | Worst point | Best point |
|---|---|---|---|---|---|
| Engine A, 0.7 mm | +0.22 | +1.14 | −0.32 | −0.69 at 11,250 | +1.47 at 10,250 |
| Engine A, 0.5 mm | +0.16 | +1.10 | −0.43 | −0.87 at 11,250 | +1.38 at 10,250 |
| Engine C, 0.7 mm | +0.27 | +1.07 | −0.14 | −0.52 | +1.21 |
| Engine D, 0.7 mm | +0.24 | +1.06 | −0.21 | −0.54 | +1.29 |
| Engine B, 0.7 mm | +0.33 | −0.20 | +0.82 | −0.63 | +1.36 at 9,000 |

Over 3,000–12,000 at 0.7 mm the average is +0.17 whp: 3–6k +0.09, 6–9k +0.04, 9–12k +0.39.

**For comparison** (engine A, 0.7 mm):

- **All-out set** (left S52 +12, centre S52 +8, right S48 +20): +0.24 average, but +2.5 / −1.6 swings, and the
  right runner needs about 30 mm of lid clearance it may not have.
- **TE1:** +0.11 average, strongest at 11,500–12,000 (+0.6 to +0.9).

## What this means

- **The gain is real but small.** MX1 is positive on average for every engine fit and grid, at +0.16 to +0.33 whp
  across 6–12k. That is below what a dyno can resolve as an average.
- **The useful part is local.** About **+1.1 to +1.5 whp around 10,000–10,500**, right where you land after a
  shift at 11,500. In return it gives up about 0.4–0.9 whp at 11,000–11,500. Engine fit B puts the bump at 9,000
  instead, so the model can't place it more precisely than about ±500 rpm.
- **The ceiling is low.** Inside the stock airbox, from the cut line, the model can't find more than this. The
  intake waves are already well tuned for this engine, and every length or bell change moves power around more
  than it adds.

## Checks before running it

- **Measure first:** stock cut-to-lip length, the bell profile, and lid clearance, as listed in the README. MX1's
  left runner is 12 mm taller than stock.
- **Dyno test:** donor box with the CTRL set, then MX1, then CTRL again, 4 pulls each, with wideband logged. Look
  at 9,500–10,500 for the gain and 11,000–11,500 for the cost.
