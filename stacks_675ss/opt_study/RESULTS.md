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

---

# TE2: best set for 10,500–12,000 rpm (fine grid)

![TE2 on BT's run](charts/te2_on_bt.png)

| Runner | Bell | Length vs stock | Lip OD |
|---|---|---|---|
| Left | S52: 52 mm mouth, 49 mm neck, 10 mm blend | **0 (stock length)** | 74 mm |
| Centre | S56: 56 mm mouth, 50 mm neck, 12 mm blend | **+8 mm** | 74 mm |
| Right | S52 | **0 (stock length)** | 74 mm |

![TE2 sections](charts/sections_TE2.png)

**How it was found:**

1. **Single-runner screen.** Every 250 rpm from 10,000 to 12,000 at 0.9 mm. It covered 53 designs per position:
   the factory shape and five bells (48–64 mm mouths), from −26 to +8 mm.
2. **Ranking.** Sets were scored by their average over 10,500–12,000, with every point in that band required to be
   at or above stock.
3. **Full-set check at 0.7 mm.** The top five sets were run every 250 rpm from 6,000 to 12,000.
4. **Confirmation of TE2** on the 0.5 mm grid, on engine fits B–D, and down to 3,000 rpm.

Very short runners (−20 and −26 mm) did not win. The best sets sit near stock length with a slightly bigger mouth
and a slightly longer centre.

| Check | 10.5–12k avg | Lowest point in band | 9–10.5k | 6–9k | Peak |
|---|---|---|---|---|---|
| Engine A, 0.7 mm | **+0.53** | +0.06 | −0.10 | +0.12 | +0.81 at 11,250 |
| Engine A, 0.5 mm | **+0.39** | −0.10 at 10,500 | −0.12 | +0.09 | +0.66 at 11,500 |
| Engine B, 0.7 mm | +0.23 | +0.12 | +0.46 | +0.03 | +0.76 at 10,000 |
| Engine C, 0.7 mm | +0.52 | +0.24 | +0.01 | +0.12 | +0.72 at 11,250 |
| Engine D, 0.7 mm | +0.52 | +0.15 | −0.04 | +0.12 | +0.76 at 11,250 |

From 3,000 to 6,000 the change is −0.01 whp, which is nothing.

**Other sets in the same 10.5–12k band** (engine A, 0.7 mm):

- All S52, centre +4: +0.56, but dips to −0.13 at 10,500 and −0.33 at 10,000.
- TE1: +0.35, strongest at 11,750–12,000, loses 10,250–11,000.
- MX1: −0.01.

**What it means:** TE2 is the strongest set the model finds for 10,500–12,000, and it costs almost nothing
anywhere else. The gain is small: about **+0.4 to +0.5 whp** across the band and about **+0.7 to +0.8** at
11,250–11,500. That is at the limit of what a dyno can see, so test it with control / TE2 / control, 4 pulls each,
and judge it on the 10,750–11,750 average.

---

# X1: maximum 11,000–12,000 gain, losses ignored (for information)

![X1 on BT's run](charts/x1_on_bt.png)

The goal here was to see how much power the stacks alone could find at 11,000–12,000. Losses at any other rpm
were allowed. The only constraints were that everything fits in the box: lip OD of 74 mm or less, and no taller
than stock +8 mm.

**Search:**

- **Shapes:** 64 mm exponential trumpets (30 and 50 mm long), 48–64 mm bells, a 25° cone, and 50 and 55 mm
  big-bore runners.
- **Lengths:** from stock −40 mm (only about 25 mm of stack left above the cut) to +8 mm.
- **Runs:** a single-runner screen at 0.9 mm every 250 rpm from 10,000 to 12,000, a ranking purely on the
  11–12k average, a full-set check from 6,000 to 12,000 at 0.7 mm, then confirmation at 0.5 mm and on engine
  fits B–D.

**Winner X1:** 64 mm trumpets (45 → 64 mm over 30 mm) on all three runners, with the outers 8 mm shorter than
stock and the centre at stock length. The shortest runners (−24 to −40) overshot the band and lost.

| Check | 11–12k avg | Peak gain | 10–11k | 6–10k | Worst |
|---|---|---|---|---|---|
| Engine A, 0.7 mm | **+1.81** | **+3.28 at 11,750** | −2.19 | about 0 (swings of ±1.5 to 2) | −2.71 at 10,500 |
| Engine A, 0.5 mm | **+1.70** | **+3.25 at 11,750** | −2.34 | — | −2.86 at 10,500 |
| Engine C | +1.72 | +2.49 | −1.45 | — | −2.20 |
| Engine D | +1.61 | +2.84 | −1.81 | — | −2.15 |
| Engine B | −0.46 | +2.91 at 10,500 | +2.20 | — | −0.93 |

On BT's scale, peak power goes from **97.8 whp at 11,000 to about 100.0–100.1 whp at 11,500**. That is about
+2.2–2.3 whp, or +2.3 %, and the peak moves 500 rpm higher. The longer-trumpet variant X2 (50 mm trumpets, all at
stock length) gives the same 11–12k gain (+1.80) and loses slightly less at 10–11k (−1.86).

**Caveats:**

- **The peak position depends on the engine fit.** Engine fit B, with different valve timing, puts the whole peak
  at 10,500. The real cam timing decides where it lands.
- **The trumpet needs a thin lip.** With a 64 mm crest, the rolled lip can only be about 2.5 mm radius to stay at
  74 mm OD.
- **The shortened outers can't keep the full stock bend.** The mouth would point a little more sideways.
- **These are model results, not a dyno run.** Nothing here has been fit-checked.

---

# Race-band smoothing of X1 (track use, 9,000–12,000)

![race band](charts/track_band.png)

The goal was to keep as much of X1's top end as possible while filling its 10,000–11,000 hole, so the pull stays
strong from where you land after a shift up to the top.

**Search:**

- **Extra designs:** 20 / 30 / 40 / 50 mm trumpets with a 64 mm crest, a 60 mm-crest trumpet, lengths in 4 mm
  steps from −16 to +8, and "gap fillers" at +12 / +16.
- **Scale:** about 150 designs per runner, combined into every left/centre/right set.
- **Scoring:** the best 11–12k gain for each allowed dip size, then a track pick.
- **Confirmation:** the candidates on the 0.5 mm grid every 125 rpm from 9,000 to 12,000, from 6,000 at 0.7 mm,
  and on engine fits B–D.

**Results** (0.5 mm grid, whp vs stock stacks on BT's scale):

| Set | Runners (left / centre / right) | 11–12k | 10–12k | Deepest dip 9.5–11k | Peak |
|---|---|---|---|---|---|
| X1 | 64 mm trumpet −8 / at stock length / −8 | **+1.75** | −0.31 | **−2.86** | +3.25 at 11,750 |
| TR2 | short trumpet −4 / medium trumpet +8 / 60 mm trumpet at stock length | +1.27 | +0.20 | −1.24 | +1.86 at 11,500 |
| **TR1** | **the same 64 mm trumpet (30 mm long) on all three, +4 mm** | **+0.89** | **+0.27** | **−0.69** | **+1.24 at 11,500** |
| TR0 | trumpet at stock length / S52 +16 / short trumpet −4 | +0.51 | +0.21 | −0.27 | +0.85 |

From 6,000 to 9,000 at 0.7 mm the change is +0.08 to +0.13 for all three; the worst single point is −0.4 to −0.9
at 6,000. On engine fits C and D, TR1 gives +0.82 / +0.90 over 11–12k with dips of about −0.5. Engine fit B moves
the peak down, as it does for every trumpet set.

**What it shows:**

- **The trade is steady.** Each extra whp at 11,000–12,000 costs about 1.2–1.5 whp of dip at 10,000–11,000.
- **TR1 is the best pull across the race band.** It tracks the stock curve through 9,500–11,000 within 0.7 whp.
  Instead of flattening at 97.7 whp after 11,000 like stock, it keeps climbing to about 98.9 whp at
  11,375–11,500. It uses one part design printed three times and sits only 4 mm taller than stock.
- **X1 is the fastest at the very top** (about 100 whp), but its 3 whp hole at 10,500 is where you land after a
  shift.

All of these are model results, not dyno runs. The trumpet sets need a thin lip (about 2.5 mm roll radius) to keep
the 64 mm crest within the 74 mm OD limit.

**Built:** TR1 is in `stl/TR1_stack_L/C/R.stl`. Each stack has the 64 mm trumpet with a 2.5 mm rolled lip (lip
OD 72.1 mm, 5.2 mm between neighbouring lips) and a slotted hose-clamp collar at the cut line. See
`views/sections_TR1.png` and `views/collar_detail.png`.


---

# RS1: best set for full-throttle 10,000–12,000 (finest accuracy)

![race band](charts/race_band_final.png)

**Goal:** the strongest pull across the whole 10,000–12,000 band at full throttle, as accurate as the model can
make it.

**Method:**

1. All about 150 screened designs per runner were re-ranked by 10–12k average, with versions that put a floor on
   the worst rpm.
2. The finalists ran head-to-head with MX1 / TE2 / TR1 / TR2 / X1 on the 0.5 mm grid, every 125 rpm from 9,000 to
   12,000.
3. The top sets were then re-run on 0.35 mm and 0.25 mm grids and on engine fits B–D, and extrapolated to a fully
   resolved grid.

**Head-to-head** (0.5 mm grid, whp vs stock stacks on BT's curve):

| Set | 10–12k | 10–11k | 11–12k | Worst in band |
|---|---|---|---|---|
| RS2: 64 mm trumpets +8 / +12 / +8 | +0.36 | +0.77 | −0.04 | −0.34 |
| **RS1: 64 mm trumpets +8 (L, C), 60 mm trumpet +8 (R)** | **+0.34** | +0.56 | +0.11 | **−0.06** |
| RS4: 64 mm trumpets +12 on all three | +0.34 | +1.21 | −0.53 | −0.95 |
| TR1 | +0.27 | −0.36 | +0.89 | −0.69 |
| TE2 | +0.25 | −0.02 | +0.51 | −0.25 |
| MX1 | +0.21 | +0.86 | −0.45 | −0.87 |
| X1 | −0.31 | −2.37 | +1.75 | −2.86 |

**Accuracy check** (engine fit A, 10–12k average at 10.0 / 10.5 / 11.0 / 11.5 / 12.0k):

| Grid | 0.7 mm | 0.5 mm | 0.35 mm | 0.25 mm | Fully resolved (extrapolated) |
|---|---|---|---|---|---|
| RS1 | +0.46 | +0.33 | +0.23 | +0.17 | **+0.09** |
| RS2 | +0.48 | +0.34 | +0.24 | +0.18 | +0.09 |
| TR1 | +0.40 | +0.27 | +0.17 | +0.12 | +0.04 |

Fully resolved, RS1 is +0.18 / +0.32 / +0.17 / −0.21 / −0.04 whp at 10 / 10.5 / 11 / 11.5 / 12k. TR1 is
−0.65 / −0.80 / +0.04 / +1.07 / +0.32.

On engine fits C and D, RS1 averages +0.44 / +0.47 over 10–12k at 0.7 mm, with no point below stock. Engine fit B
gives +0.27.

**What it means:**

- **No net gain across the band.** Once the model is fully resolved, no stack set adds a meaningful average gain
  across 10,000–12,000. The best is about +0.1 whp, far below dyno resolution. The factory runners are already
  tuned close to optimal for this band.
- **Stacks can only move power within the band.** RS1 stays at or just above stock almost everywhere, making it
  the most even pull. TR1 is the only set whose gain held up on finer grids: about +1 whp at 11,500, paid for with
  about −0.7 to −0.8 at 10,000–10,500.
- **Earlier numbers were inflated by the grid.** The gains reported at 0.9–0.7 mm for every set (MX1, TE2, TR1,
  RS) shrink by about a half to three-quarters when fully resolved.
- **The bigger levers are elsewhere.** Cooler intake air, a custom dyno tune on your bike, and the exhaust are
  each worth more in this band than any stack shape.

**Built:** RS1 is in `stl/RS1_stack_L/C/R.stl`, with the hose-clamp collar. All optimised sets (MX1, TE2, TR1,
RS1) now use the collar, and `stl/CTRLC_stack_*.stl` is the stock-shape control with the same collar for dyno
A-B tests.

## +10 build (full-replacement v3 stack, 10 mm more through the bend): all three vs outers only

Modelled as the factory runner shape with 10 mm more length (the +10 adds about 9 mm net, so the real effect is
about 10% smaller). Compared on BT Moto's orange best run, which `plus10/bt_98_run.csv` holds: the handoff trace below 10,000 rpm and
the dyno sheet digitized above. Files are in `plus10/`, and the chart is `plus10/plus10_on_bt.png`.

| Setup | Peak (model on BT run) | 9–11k avg | 10–12k avg | 10–12k fully settled | Worst point |
|---|---|---|---|---|---|
| Stock (BT run) | 97.9 at 11,050 | – | – | – | – |
| All three +10 | 98.1 at 10,500 | **+1.09** | −0.10 | −0.11 | −2.4 at 11,250 |
| Outers +10, centre stock | 97.6 at 10,750 | +0.73 | −0.11 | −0.11 | −1.9 at 11,250 |
| Centre +10 only | 98.0 at 10,750 | +0.38 | +0.02 | +0.02 | −0.8 at 11,500 |

The results hold steady on finer grids: 0.5, 0.35 and 0.25 mm agree within 0.1 whp. Longer runners move the
tuning peak down by about 500 rpm. That gives up to +2.4 whp at 10,000–10,500, paid for with up to −2.4 at
11,000–11,750. The peak stays about the same. Outers only is a milder version of the same shift. With the centre
left stock, the peak comes out about 0.5 whp lower.

## v3 stack size for 10,000–12,000 (length and bore sweep)

The factory-shape v3 runner was swept over length (−15 to +10 mm through the bend, all three the same) and bore
(+1 and +2 mm), with the outers and centre also changed on their own. It is compared on BT's orange run. Files are in
`v3_size/`, and the chart is `v3_size/v3_size_on_bt.png`.

| v3 size | 10–12k avg | 11–12k avg | Worst in 10–12k | Peak on BT run |
|---|---|---|---|---|
| All three −15 | −0.89 | +1.09 | −3.3 at 10,500 | 99.6 at 11,750 |
| **All three −10** | −0.41 | **+1.13** | −2.3 at 10,500 | **99.1 at 11,500** |
| Outers −10, centre stock | −0.18 | +0.94 | −1.6 at 10,500 | 98.8 at 11,500 |
| All three −5 | −0.12 | +0.71 | −1.2 at 10,500 | 98.5 at 11,500 |
| Stock length | 0 | 0 | 0 | 97.9 at 11,000 |
| All three +5 | 0.00 | −0.79 | −1.2 at 11,250 | 98.0 at 10,750 |
| All three +10 | −0.10 | −1.41 | −2.4 at 11,250 | 98.1 at 10,500 |
| All three +1 bore | −0.12 | +0.42 | −0.9 at 10,500 | 98.3 at 11,250 |
| All three +2 bore | −0.29 | +0.75 | −1.7 at 10,500 | 98.4 at 11,500 |
| All three −5, +1 bore | −0.33 | +0.98 | −2.0 at 10,500 | 98.9 at 11,500 |

The 0.5, 0.35 and 0.25 mm grids agree within 0.15 whp for these sizes.

- **No v3 size beats stock length on the 10–12k average.** Stock is the best compromise across the whole band.
- **Shorter moves power to 11,000–12,000.** −10 mm on all three gives the most there: up to +2.3 at 11,750 and a
  99.1 peak, at the cost of about −2.3 at 10,500. −15 adds no more top end and loses more lower down.
- **Rule of thumb:** the break-even is about where your upshifts land. If the tach lands above about 10,750 after a
  shift at the limiter, −10 is faster. If it lands near 10,000, stock is.
- **Bore:** a bigger bore acts like a milder shortening with no extra benefit, so keep the v3 bore and its 3.0 mm wall.
- **Not modelled:** the model ignores bend loss, so a tighter bend radius for the −10 is not penalised here.

## Fixed v3 fine-tune (outer pair and centre in 2 mm steps, bore + length)

The outer pair and the centre were each changed by −10, −6, −4, −2, +2, +4, +6 and +10 mm on the 0.35 mm grid.
The two results were added to rank all 81 combinations; additivity was checked against the measured ±10 sets, within
about 0.15 whp. Three bore + length sets were also run. Chart: `v3_size/v3_finetune.png`.

- **Stock-length v3 is already within about 0.03 whp of the best fixed set for 10–12k.** The best combinations (centre
  +4 to +6, outers stock or −2) average +0.02 to +0.03.
- **Centre +4, outers stock** moves about 0.3 whp from 11,250–12,000 down to 10,000–10,750, which is where upshifts
  land. No point is worse than −0.33. All of this is below dyno repeatability.
- **Bore + length:** +5 mm with a +1 bore averages −0.03 and +5 mm with a +2 bore −0.12. +10 mm with a +2 bore averages
  −0.05. None beats stock.

## Stock-length stack, wave-tuned bore and bellmouth

The length stays at stock. The bellmouth (mouth diameter and flare length), a linear bore taper and smooth local bulges
or waists were screened on the 0.35 mm grid at 10,000–12,000. The best features were then combined and refined over
four rounds. Files are in `shape_tune/`, and the chart is `shape_tune/wave_tuned.png`.

Single features (10–12k average / worst point): taper +2 → −2 mm (wider at the top) +0.11 / −0.14; 64 mm mouth with an
18 mm flare +0.10 / −0.34; 14 mm flare on the 60 mm mouth +0.09 / −0.13; 2.5 mm waist low in the bore +0.05 / −0.21.
Bulges and a reverse taper (wider at the bottom) lose.

**Pick, F3:** 60 mm mouth with a 14 mm flare (stock about 7.5). The bore is +2 mm just under the flare and tapers in a
straight line to −2 mm where the throttle-body neck starts. On top of that sits a smooth 2.5 mm waist, 60 mm long, centred
85% of the way down the straight; its walls stay under 4°, so the flow should not separate. Changes are relative to the
model's stock bore of 45 mm.

| Grid | 10,000 | 10,500 | 11,000 | 11,500 | 12,000 | 10–12k avg |
|---|---|---|---|---|---|---|
| 0.5 mm | +0.15 | +0.38 | +0.36 | +0.41 | +0.19 | +0.33 |
| 0.35 mm | +0.13 | +0.32 | +0.24 | +0.37 | +0.18 | +0.28 |
| 0.25 mm | +0.11 | +0.29 | +0.18 | +0.35 | +0.18 | +0.24 |

Extrapolated to a fully resolved grid, F3 comes to about **+0.2 whp averaged over 10–12k, positive at every point**.
That makes it the first fixed shape in this project with no loss anywhere in the band, though it is still below
dyno repeatability. Over the whole pull it stays between −0.2 and +0.46.

**Caveats:**
- The model's stock bore is a constant 45 mm, but the v3, copied from the real part, measures 42.4–44.1 and already
  narrows toward the throttle body. Apply the changes relative to the v3 bore, and do not take the narrowest point below
  the v3's existing 40.5 mm lip ring. The model's narrowest point sits about 1 mm under the throttle-body bore.
- The 1D model does not capture flow separation, which is why the waist walls are kept under 4°.

## Wave-tuned v3, from the uploaded STEP (`stock_length_performance_stack_v3.step`)

The uploaded file is not the v3 on the build sheet. It is 143.4 tall with a 4.0 mm wall. Its bore, measured along the
curved centreline from the lip crest, runs: 70 mouth, a 15 mm flare down to 50, then a steady taper to 40.1 just above
the 40.5 ring. The rim is 74 OD, and the mouth faces up and to the side at the end of a bend of about 55°. Files are in
`v3_wavetune/`.

**Method.** The bore was measured with sections square to the tracked centreline (`cad/measure.py`, `cad/v3_bore.py`).
That profile is placed in the model with the v3 rim at the stock lip (x = 0) and the ring at x = 111, followed by the
stock throttle-body tail. The centre runner gets the same length rule as before. Designs are changes to that measured
bore (`v3_tune.py`), clipped to a printable envelope: never under 40.1 (v3's own narrowest point) and at least 2.5 mm
of wall. The lip, the outer flare (the first 6 mm), the ring and the socket are never touched.

**Findings (0.35 mm grid, 10–12k on BT's run):**
- v3 as uploaded: +0.14 average, but −0.8 to −1.0 at 10,000–10,750 and +1.3 at 11,500–11,750. Opening from 40 to 50
  tunes it high.
- Anything that adds area (a wider top, a wider bottom, bulges) pushes the tuning higher still and loses on average.
- Anything that takes area away (a narrower top, waists, a uniform shrink) brings the tuning down and fills
  10–10.75k. The average levels off at about +0.30. The designs differ in shape, not in average.

**Pick, T-2W-2@80x50:** the top of the bore 2 mm narrower (faded into the flare between 6 and 15 mm from the crest),
running linearly back to zero at x = 100, plus a 2 mm, 50 mm-long waist centred at x = 80. The waist reaches the 40.1
floor from x = 76 to 95. Going toward the engine, the bore only narrows or runs straight.

| Grid | 10,000 | 10,500 | 11,000 | 11,500 | 12,000 | 10–12k avg | worst |
|---|---|---|---|---|---|---|---|
| 0.35 mm (9 pts) | +0.10 | +0.42 | +0.27 | +0.28 | +0.32 | +0.30 | +0.10 |
| 0.25 mm | +0.09 | +0.40 | +0.23 | +0.27 | +0.33 | +0.28 | +0.09 |
| v3 as uploaded, 0.25 mm | −0.80 | −0.95 | +0.08 | +1.31 | +0.82 | +0.11 | −0.95 |

T-2W-2@70x60 and S-2 (both ends 2 mm narrower) tie within 0.01 on the finest grid. Below 10k the pick stays between
−0.31 (9,500) and +0.27, where the uploaded v3 swings from −0.9 to +1.2.

**CAD** (`cad/modify.py`). A plug of the old bore plus half the wall is fused in over the changed span. The new bore is
then cut as a loft of circles square to the measured centreline, every 2.5 mm, and closed faces are split so the STEP
reads back clean (`cad/stepfix.py`). Result: one valid solid, 103.9 cm³ (was 93.6). The measured bore is within
0.07 mm of target and the flare within 0.11. The thinnest wall in the changed span is 3.7, under the groove (was 2.8).
The STL is one watertight body. The parts are in `v3_wavetune/parts/`, the chart is `v3_wavetune/v3_wavetuned.png`,
the bend-plane cut is `section_compare.png`, and the bore table is `bore_table.txt`.

Scripts expect to run from a working folder next to `opt_study.py` and the handoff solver, like the other studies.
The CAD scripts need `cadquery-ocp`, `trimesh` and `shapely`.

## Shortened wave-tuned v3 (from the uploaded STEP)

Question: can the uploaded v3 be made shorter and wave-tuned so that it loses less and gains more at 10–12k?
Files are in `v3_short/`.

**Method.** `v3_short.py` is `v3_tune.py` plus a length change `L` (≤ 0). The bore is compressed through the upper bend
(x 18.9–56.9 from the lip crest, which is s 70–108 on the part), and the bell and lip move with it. The throttle body and
port keep their length. Bore changes use the same envelope as before: never under 40.1 and at least 2.5 mm of wall.

**Screen (0.5 mm grid, 58 designs, `short1`/`short2`).** Lengths are 0 to −25 mm, each with the plain bore and with
narrowing from 2 to 10 mm.
- Shortening raises the tuning. With no bore change, −10 mm gives +2.2 / +2.4 at 11,500 / 12,000, but −2.2 / −2.9 at
  10,000 / 10,500. At −20 mm, 12,000 reaches +3.8 and 10,500 drops to −4.4.
- Narrowing brings the tuning back down. Every design lands near one line: 11.5–12k change ≈ 0.57 − 0.61 × the
  10–10.5k change (rms scatter 0.16). Shortening and the bore only steer the tune along that line. The 10–12k average tops out at about
  +0.3 to +0.35 whp at any length.

**Refinement (0.35 mm grid, 9 points, `short3`) and finest grid (0.25 mm, `short4`):**

| Design | 10,000 | 10,500 | 11,000 | 11,500 | 12,000 | 10–12k avg (0.25) | worst at 0.35 |
|---|---|---|---|---|---|---|---|
| −10 mm, S-7 (built) | +0.11 | +0.49 | +0.22 | +0.08 | +0.48 | +0.27 | −0.18 (11,250) |
| −5 mm, M-6 | +0.17 | +0.52 | +0.14 | +0.16 | +0.33 | +0.27 | −0.13 (11,250) |
| −10 mm, T-8 | −0.07 | +0.24 | +0.23 | +0.28 | +0.53 | +0.25 | −0.07 |
| stock length, T-2W-2@80x50 | +0.09 | +0.40 | +0.23 | +0.27 | +0.33 | +0.28 | +0.10 |
| v3 as uploaded | −0.80 | −0.95 | +0.08 | +1.31 | +0.82 | +0.11 | −0.98 |

S-7 is the top of the bore 7 mm narrower (faded into the flare from x 6 to 15), running parallel to v3's taper until it
reaches the 40.1 floor at x 38. It holds 40.1 to x 96. Below 10k (0.35 mm grid, 6,000–9,500, `short5`) it stays
within −0.07 to +0.29. That is the steadiest of all the designs, where the uploaded v3 runs −0.90 to +1.22. The −5 mm
M-6 performs the same. It was not built because its waist re-widens by 1.8 mm at about 10° a side near x 60. That
re-widening is a diffuser the model does not penalise.

**CAD** (`cad/shorten.py`, then `cad/modify.py`, `cad/finalize.py` and `cad/patch_hole.py`).
- **Cut and rebuild.** The part is cut square to the centreline at s 70 and s 108. The bend between them is rebuilt
  as one constant-curvature tube, 28 mm long, with centreline radius 43.9 (the original runs 51–76). The wall is
  interpolated from the original's smooth wall, with the beads' bumps removed. The two half-round beads are
  re-created at the same relative positions, now 11.9 mm apart instead of 16.1. The bell piece moves (−4.22, 0, −8.9)
  so its axis keeps its direction. The pieces overlap 1.5 mm into each other and are fused.
- **Re-bore.** `modify.py` reads the new centreline, the moved bell axis and the bore mapped onto the shorter part
  (`cad/short_bore.py`), then re-bores it the same way as before.
- **STL patch.** The mesher leaves one 10-edge hole: a flat sliver face, 3.7 mm long, where the outside steps by
  under 0.1 mm at the s 70 join. `patch_hole.py` closes it with a flat fan.
- **Result.** One valid solid, 111.7 cm³ (the uploaded part is 93.6). Height 134.4 (was 143.4). The STEP reads back
  as one valid solid, and the STL is one watertight body.
- **Checks.** The bore is within 0.13 mm of target along the bend and within 0.21 in the bell (`cad/short_verify.py`).
  The thinnest wall is 3.99.
- **Files.** The parts are in `v3_short/parts/`, the chart is `v3_short/v3_short.png`, and the bore table is
  `bore_table.txt`.

**Not modelled:** the tighter bend's extra loss. As a rough estimate, the change in loss coefficient is about 0.03,
which is about −0.1 whp. Also unmodelled: whatever the beads locate, and the lid and airbox fit with the mouth 8.9 mm
lower. `plot_short.py` also reads `../v3_wavetune/v3conf_025.csv` (copy it in) and BT's run, like the other plots.
