# Top-end runner TE100 (long runner, rolled lip, on the E118 / v3 +10 base)

**Request:** make a longer stack with a better bellmouth that can flow what the engine needs and
makes more power at the top end. It must fit the space the E118 used, with the lid ridges sanded.
Leave the base alone up to the seal.

**Short answer.** TE100 is the best long runner the model finds that fits where the E118 fits.
It is 100 mm longer than your v3 +10 and has a rolled lip and a big flat-oval throat. All numbers
below are model results scaled to the BT Moto run, not dyno results.

| TE100 against your v3 +10 | open box | installed (mid case) |
|---|---|---|
| 10,000 rpm | +2.0 whp | +2.5 |
| 10,500 | +0.7 | +2.0 |
| 11,000 | +0.2 | +0.2 |
| 11,500 | −0.1 | −1.0 |
| 12,000 | +0.6 | −0.4 |
| 10–12k average | **+0.6** | **+0.6** |
| 9–10k average | +2.0 | +2.1 |
| 6–9k average (peak gain +5.3 at 8,250) | +1.6 | +1.7 |

- **Against the E118 as drawn:** TE100 is +2.1 whp better at 11,500 and +2.2 better at 12,000.
  The E118 loses 2.3 and 1.6 there. TE100 also gives up about 1 whp of the E118's gain at
  10,000–10,500.
- **What it does not do:** add much at 11–12k over the v3 +10. In this space the model gives about
  +0.2 whp averaged over 11–12k in the open box, and −0.5 with the mid airbox effects.
- **Where the gain is:** 10,000–10,500 and the midrange.
- **Why not more:** every runner that fits trades the same way. More length moves gain from
  11,250–12,000 down to 10,000–10,750 (see "Why not longer" below).

![TE100 vs the BT run](topend_dyno.png)

## The part

![Where it sits](topend_layout.png)

**Base:** below the s 72 plane the part is your v3 itself: socket, boot bands, both flanges,
anti-rotation key, the airbox-lip groove and the ring above it.
- The outside matches the v3 within 0.17 mm.
- The bore is the v3 +10 (FS10 +1) bore. It matches the E118's bore within 0.03 mm on 95% of points.
- The E118 differs from it only in a few spots between s 55 and s 70, on the outside above the
  groove (2.5% of that surface, at most 3 mm).

**Route:**
- The v3 +10 centreline to s 72.
- A 16.4 mm straight, then a 55 mm-radius arc that turns 106° and levels off with its centreline
  26.6 mm above the filter. This is the E118's own route.
- A level run to the mouth, 92 mm forward of the stock lip reference, over the filter. The E118's
  mouth is at 110 mm.

**Length:** the air path is 236.3 mm from the socket face. That is 100 mm longer than the v3 +10
(136.3), 15 mm longer than the Oval84 (221.8) and 20 mm shorter than the E118 (255.8).

**Bore:**
- 47.3 mm round at s 72.
- Grows to about 52 mm equivalent while it flattens in the turn.
- Holds a 31.7 × 65.7 mm flat oval (49.6 mm equivalent, 1,930 mm²) along the level run.
- The E118's level run is 33.5 × 62.9 (48.7 equivalent).

**Mouth:** a rolled lip of 2.4 mm radius.
- The bore turns through a quarter circle until it faces straight out at the mouth plane, opening
  to 36.5 × 70.5 mm.
- The wall follows the curl at 1.5 mm and ends in a half-round crest.
- Outside at the mouth: 38.0 × 72.0 mm.
- The E118 ends in a sharp 0.5 mm edge with a 1 mm chamfer.

**Walls:** 3.0 mm at the joint and 2.5 mm along the runner, tapering to 1.5 mm in the curl.
The thinnest base wall is the same as your v3 +10's: 1.91 mm under the groove.

**Material:** 117.6 cm³, against 142.6 for the E118, 113 for the Oval84 and 94 for the v3.

### Fit: inside the E118 everywhere

Positions are in the study's reconstructed airbox frame (not measured), the same frame the E118
review used. The fit was checked point by point in side view (`geometry/TE100/outline_vs_e118.csv`).

| | TE100 | E118 as drawn |
|---|---|---|
| Highest point above the filter | 45.6 mm | 46.9 mm |
| Top over the filter | 44.0–45.5 | 45.2–46.7 |
| Closest to the filter | 7.6 mm | 6.4 mm |
| Widest (77 mm pitch) | 72.0 mm, 5.0 mm gap to the next unit | 72.7 mm at the mouth, 4.0 mm at the ribs |
| Mouth plane, forward of the stock lip reference | 92 mm | 110 mm |
| Clean-box volume taken, three units, beyond the v3 +10 set | 0.71 L | — |

- Wherever the E118's top is above 25 mm, TE100 sits at least 0.3 mm lower. Over the filter it is
  at least 0.4 mm further from the filter.
- So if the E118 closes once the ridges are sanded, TE100 closes with 0.3 mm or more to spare at
  every point and 1.3 mm at the E118's highest point. If the E118 still touches, TE100 may too.

**Cold-fit one before printing three.** A fast low-infill print is enough. Put clay on the top
of the arch and on the mouth crest, close the lid, then measure the clay.

## How it was found

1. **Geometry inside the loop.** Every candidate was built as real geometry with
   `../e118_redesign/scripts/make_long_geom.py`: the route, sections capped to stay inside the
   E118 side outline (0.2 mm margin), a 72 mm width limit, the throat taper and the rolled lip.
   Each one was then simulated on its own as-built area profile.
2. **Losses the 1D solver does not include,** added as mouth loss at the velocity the solver applies
   it to (`../e118_redesign/scripts/geo_search.py`):
   - The rounded-inlet loss of the lip, from radius over hydraulic diameter, converted from throat
     velocity to mouth-plane velocity.
   - A diffuser loss wherever the passage widens again toward the engine. The solver would
     otherwise recover that pressure for free.
   - Your v3 +10's own bell was scored the same way ("F_cons"). It lands within 0.07 whp of the
     study's v3 +10 model.
3. **Sweeps** (case N, 1.6 mm grid, 10–12k every 250 rpm, open box, plus installed mid-case where
   noted):
   - Extra length 60–118 mm, lip radius 2.0–6.0 mm, throat taper 30–130 mm, body size and bulge.
   - About 250 designs in total (`results/sweeps/`).
4. **Confirmation** of TE100 and TE098 (a sturdier-lip version):
   - The full 3–12k curve on the 1.0 mm grid, open box and installed low, mid and high.
   - Six more engine sets.
   - A grid check at 0.7, 1.0 and 1.6 mm.

### Why a small lip and a big throat, not a big bell

In this slab the outside height at the mouth is fixed, about 38 mm. A rolled lip of radius r takes
2r + wall out of the throat in both directions. The model clearly prefers the bigger throat:

| Extra length +100, lip radius | Throat (equiv.) | 11,500 | 12,000 | 10–12k worst |
|---|---|---|---|---|
| 6.0 mm | 39.9 mm | −2.4 | −1.8 | −2.4 |
| 4.5 mm | 43.5 mm | −1.4 | −1.0 | −1.4 |
| 3.5 mm | 46.3 mm | −0.7 | −0.3 | −0.7 |
| **2.4 mm (TE100)** | **49.6 mm** | **0.0** | **+0.7** | **0.0** |

At 2.4 mm the lip still cuts the entry loss from the E118's sharp edge (about 0.5) to about 0.18,
both measured at throat velocity.

### Why not longer

TE100 lip and throat, case N, 1.6 mm grid, against the v3 +10:

| Extra length | 10,000 | 10,500 | 11,000 | 11,250 | 11,500 | 12,000 | 10–12k mean |
|---|---|---|---|---|---|---|---|
| +92 | +1.8 | −0.2 | −0.6 | −0.2 | +0.4 | +1.1 | +0.3 |
| +96 | +1.9 | +0.3 | −0.1 | 0.0 | +0.2 | +0.9 | +0.5 |
| **+100 (TE100)** | **+2.0** | **+0.8** | **+0.3** | **+0.1** | **0.0** | **+0.7** | **+0.7** |
| +106 | +2.3 | +1.5 | +0.6 | −0.2 | −0.3 | +0.3 | +0.9 |
| +110 | +2.7 | +2.1 | +0.7 | −0.4 | −0.5 | +0.1 | +1.0 |
| +118 (E118 length) | +3.7 | +3.4 | +0.1 | −1.1 | −1.1 | −0.8 | +1.0 |

- +100 is the longest runner that stays positive across 10–12k.
- If you care more about 10,000–11,000 than 11,250–12,000, +110 is the pick. I can build it from
  the same files.

### Why not shorter (and why a bulge does not help)

![Short vs long](short_vs_long.png)

These designs are the v3 +10 bore and bell cut down, with an optional mid-length bulge (`w` mm added
to the diameter at the middle of the upper). They use the same model as TE100: case N, 1.6 mm grid,
whp change against the v3 +10.

| Design | 6–9k | 10,000 | 10,500 | 11,000 | 11,500 | 12,000 | 10–12k mean | Worst 10–12k |
|---|---|---|---|---|---|---|---|---|
| 10 mm shorter | −0.2 | −0.7 | −1.5 | −1.7 | +0.2 | +1.2 | −0.6 | −1.8 |
| 10 mm shorter, 3 mm waist | −0.1 | −0.4 | −0.9 | −1.1 | +0.2 | +0.7 | −0.4 | −1.1 |
| 10 mm shorter, 3 mm bulge | −0.2 | −0.9 | −2.0 | −2.2 | 0.0 | +1.6 | −0.8 | −2.3 |
| 10 mm shorter, 6 mm bulge | −0.2 | −1.0 | −2.4 | −2.7 | −0.3 | +1.9 | −1.1 | −2.8 |
| 20 mm shorter | −0.3 | −0.9 | −2.9 | −3.3 | −0.7 | +2.1 | −1.4 | −3.3 |
| 20 mm shorter, 6 mm bulge | −0.3 | −0.5 | −3.4 | −4.0 | −1.5 | +2.0 | −1.8 | −4.0 |
| **TE100** | **+1.6** | **+2.0** | **+0.7** | **+0.2** | **−0.1** | **+0.6** | **+0.6** | **−0.1** |

The TE100 row is the 1.0 mm confirmation run, as in the rest of this README. The shorter designs
are 1.6 mm runs against the plain v3 +10. The two grids agree within 0.13 whp and the two v3 +10
references within 0.07 whp.

- **Shorter does add top end, but only above about 11,500.** It does not add power: it moves the
  intake's tuned peak up the rev range, and the following dip moves up with it. The dip lands at
  10,250–11,250.
- **The BT run peaks at 11,000 and falls to 96.5 at 12,000.** The v3 +10 already puts the intake
  tune on that peak. A shorter stack moves the help to 11,750–12,000, where the engine is already
  falling off. The peak ends up about the same height (98.4 at 12,000 for 20 mm shorter, against
  98.0 at 11,000), with a 2–3 whp hole where the engine is strongest.
- **A bulge acts like more shortening, not like extra midrange.** A pressure wave that reaches a
  sudden area increase partly reflects there, as if the open end were closer. So a bulge pushes the
  tune higher still: more at 12,000, a deeper hole at 10,500–11,000, and slightly less at 6–9k. A
  waist does the reverse. Every short variant sits on the same trade line found in `opt_study`.
- **The midrange comes from length.** TE100's +5 whp at 8,250 and +1.6 average over 6–9k come from
  the longer runner moving a lower tune into that range; no shape on a short runner reproduces it.
- **When shorter is the right pick:** only if the bike lives above about 11,250 (upshifts landing
  above about 10,750, as in `opt_study`). Built short options already exist: S-7 and v3 −10 (see the
  top-level README).
- The way to get both is a variable-length intake (long low down, short at the top). That needs a
  moving part and an actuator; fixed printed stacks cannot do it.
- **Built for the dyno A/B:** SH05, a short runner with a rolled lip, in `../short_sh05/`. It is 5 mm
  shorter than the v3 +10 with a 59 mm throat.

### Robustness

**Engine sets,** 10–12k against the v3 +10 (1.6 mm grid; case N on the 1.0 mm grid):

| Set | N | L | P | Q | S | X | Y |
|---|---|---|---|---|---|---|---|
| Mean | +0.6 | +2.7 | +2.1 | +0.8 | +0.6 | −1.4 | +2.3 |
| Worst point | −0.1 | −0.7 | −0.3 | −0.9 | −2.7 | −3.6 | +0.9 |
| Worst at | 11,500 | 10,000 | 12,000 | 10,000 | 12,000 | 12,000 | 12,000 |

- The average is positive in six of seven sets.
- 12,000 is the weak spot when the engine is assumed to breathe differently (S, X).

**Grid:** at 10–12k, 0.7, 1.0 and 1.6 mm agree within 0.13 whp. For example, at 11,500 the
results are −0.03, −0.10 and −0.03.

**Installed:** with the low, mid and high airbox effects from the E118 review (crowding of the
mouth, filter shadow, the slab's air mass):

| | low | mid | high |
|---|---|---|---|
| 10–12k average | +0.7 | +0.6 | +0.2 |
| Worst | −0.6 at 11,500 | −1.0 at 11,500 | −1.7 at 11,250 |

## The lid

A taller lid helps mainly by clearing the air around the mouth. A bigger bell is not where the gain
comes from.

- **Raising the lid 10 mm.** In the open-box model this adds only about 0.1–0.2 whp at 11–12k. The
  best runner found then is +104 mm with a 4.5 mm lip: 10–12k mean +0.7, worst +0.1, 11–12k
  average +0.5.
- **Where the room matters more.** The installed losses above (about 1 whp at 11,500 in the mid
  case) come from the mouth sitting in a 45 mm slab between the filter and the lid. More height
  over the mouth is what reduces them.
- **When you redesign the lid,** plan for more space above and in front of the mouths, not just
  over the runner.

## Dyno test

1. Run FS10 (your fitted v3 +10), then TE100, then FS10 again. Do at least three WOT pulls per block,
   on the same day, with coolant and intake air temperature held at the start of each pull. Log lambda.
2. Accept a change only if it beats 2 × scatter × √(1/n₁ + 1/n₂), where scatter is the
   pull-to-pull standard deviation of the FS10 pulls.
3. **Signals that would confirm the model:**
   - +1.5–2 whp around 9,500–10,250.
   - A midrange bump near 8,000–8,500.
4. **Signals that the installed effects are bigger than modelled:** the 11,000–12,000 band coming
   in well below FS10, by more than about 1 whp. That is the case for more lid height.

## Files

- `parts/topend_TE100_step.zip`, `parts/topend_TE100_stl.zip`: the part. Print three identical
  units; the frame is the v3's. Notes are in `parts/topend_TE100_readme.txt`.
- `parts/topend_TE098_thicker_lip_step_stl.zip`: the same idea, 98 mm longer, with a 2.8 mm lip
  radius and a 1.7 mm curl. It is within 0.1 whp of TE100 everywhere in 10–12k. Use it if the
  1.5 mm curl seems too delicate.
- `geometry/TE100/`, `geometry/TE098/`:
  - design inputs and centreline/section tables (`design_id.csv`, `design_upper.csv`,
    `sections_box.csv`);
  - `outline_vs_e118.csv`, the side-outline comparison;
  - `bore_check.csv`, the STL bore against the design at every 2 mm (largest error 0.10 mm
    equivalent diameter);
  - `build.json`.
- `results/`:
  - `dyno_curves_scaled.csv` and `bands_vs_v3p10.csv`;
  - confirmation runs (`confirm_*`);
  - the sweeps (`sweeps/`, including `length_check_r2.4.csv` and `lid_plus10_check.csv`);
  - `short_vs_long/`: the shorter-stack check (designs, raw runs, band table, curves vs the v3 +10).
- `scripts/dyno_topend.py`, `scripts/layout_topend.py`, `scripts/short_vs_long.py`: the figures.
  `scripts/short_bands.py` builds the shorter-stack band table.
- The geometry generator, loss accounting, runner and CAD builder are in `../e118_redesign/`:
  - `scripts/make_long_geom.py`, `scripts/geo_search.py`, `scripts/outline_compare.py`,
    `scripts/runset.py`;
  - `cad/build_upper.py`, which now handles the rolled-lip ending.

## Limits

- These are model numbers. Neighbouring speeds scatter by about ±0.5 whp, and the engine-set
  range above is wider than the gains.
- The airbox frame is reconstructed. The fit claim is relative to the E118 as drawn, not to a
  measured lid.
- The lip and diffuser losses use handbook coefficients. A different choice shifts the
  lip-radius trade a little, but not the length trend.
