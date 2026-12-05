# CFMoto 675SS cut-line stacks with a captured boot-band keeper

> **Current pick: MX1** (Dec 2026). It is the fine-grid optimised set: left S48 +12 mm, centre S52 +8 mm, right
> S52 +4 mm against stock. In the model it averages +0.16 to +0.33 whp over 6,000–12,000 on every engine fit. It
> peaks at about +1.1 to +1.5 whp around 10,000–10,500 and gives up about 0.4–0.9 whp at 11,000–11,500. Print
> `stl/MX1_stack_L/C/R.stl` with the same keepers. Details and the comparison on BT's best run are in
> `opt_study/RESULTS.md`. TE1 and TE1V are kept for reference.
>
> **Top-end pick: TE2** (target 10,500–12,000): left S52 at stock length, centre S56 +8 mm, right S52 at stock
> length. Model: about +0.4 to +0.5 whp across 10,500–12,000, peaking at +0.7 to +0.8 around 11,250–11,500. It
> stays at or above stock through the band on every engine fit and costs almost nothing below. Print
> `stl/TE2_stack_L/C/R.stl`.
>
> **Full-throttle 10,000–12,000 race pick: RS1** (Dec 2026, finest accuracy). It uses 64 mm trumpets +8 mm on
> the left and centre and a 60 mm trumpet +8 mm on the right, all with the hose-clamp collar. It is the most even
> pull across the band and stays at or above stock almost everywhere. Fully resolved, the model's net gain over
> 10–12k is only about +0.1 whp for **any** stack set, so expect no dyno-visible gain from stacks alone (see
> `opt_study/RESULTS.md`, RS1 section). Print `stl/RS1_stack_L/C/R.stl`, and use `stl/CTRLC_stack_*.stl` as the
> control.
>
> **Track / race-band pick: TR1** (Dec 2026). It is the same 64 mm trumpet on all three runners, +4 mm, with a
> **slotted hose-clamp collar** at the cut line instead of the keeper. Model: +0.9 whp over 11,000–12,000, peaking
> at +1.2 around 11,500, with at most −0.7 at 10,000–10,500. It keeps pulling to about 98.9 whp where stock
> flattens at 97.7. Print `stl/TR1_stack_L/C/R.stl`. Details are in `opt_study/RESULTS.md` (race-band section) and
> section 9 below.

New velocity stacks that attach at the green cut line on each factory rubber runner. Each one is held by a split
keeper that a boot band closes. The direction comes from the cut-line handoff. TE1 is the 38/55/38 top-end candidate,
rebuilt so it matches the real runner. No simulation was run for this package. Every size marked EST is a
photo/render estimate. **Nothing here has been fit-checked on the bike.** Measure first (section 5), then print.

![sections](views/sections_TE1.png)

> **Fine-grid re-check (Dec 2026):** TE1's modeled gain shrinks on finer grids, from +0.75 whp averaged over
> 10,000–12,000 at the handoff's 1.6 mm grid to +0.08 at 0.5 mm. On the finest grid it loses about 0.4 whp at
> 10,250–11,000 and keeps about +0.7 to +1.0 at 11,500–12,000. Treat TE1 as a top-end trade to confirm on the dyno,
> not a proven gain. See `bell_study/RESULTS.md`.

## 1. The dimension that changes the build

The model's 38 / 55 / 38 mm heights were set against **stock proxies of 45 / 39 / 45 mm** from cut to lip. Three
separate pieces of evidence put the real stock length near **60–66 mm**:

- The cut-line render, scaled by the 74.5 mm lip OD, measures about 65 mm from the cut centre to the lip centre.
- Lip to throttle body is 115–125 mm, and the boot below the box is 45–55 mm. That leaves about 60 mm above the
  cut.
- A 50° bend can't fit in 38 mm with a bend radius anywhere near stock.

The modeled gain comes from **changing** each runner: outers −7 mm, centre +16 mm. Printing 38 / 55 / 38 at the real
cut would shorten the outers by about 22–28 mm and the centre by about 5–8 mm, which is a different engine from
the one modeled. **TE1 is therefore built as stock length + (−7 / +16 / −7) for each runner.** Its bore is laid out
from the mouth down exactly as the model had it: 52 mm clear mouth, 49 mm neck at 10 mm, taper to 45 mm, then
straight 45 mm down to the cut. Lip-to-throttle-body length and the area profile then match the model, whatever
the real stock length turns out to be.

## 2. How this engine makes power, and why stacks haven't shown gains yet

- **Engine:** 72 × 55.2 mm short-stroke triple, 11.5:1, about 95 hp at 11,000 and 70 Nm at 8,250 (spec sheet). On
  BT's curve, torque peaks near 8,600 and power stays flat at about 97.7 whp from 10,800 to 11,500, then falls.
  Mean piston speed is about 21 m/s at 11,500. Past about 10,800, torque drops as fast as rpm rises. That's a
  breathing and timing limit set by cams, ports and exhaust, with the intake waves centred lower down.
- **The stock stacks are already good bellmouths.** Each is a 45 mm bore with a rolled lip of about 7 mm radius
  (74 mm OD, 60 mm crest). Entry loss is already small, so a nicer bellmouth alone has almost nothing to win. That
  is why "add velocity stacks" works on many bikes but not this one: those bikes start with a poor entry.
- **The real lever is wave timing.** The pressure pulse travels to the stack mouth and back. Runner length and
  bore decide which rpm it returns on time to pack the cylinder. Shortening gives top end, lengthening gives
  midrange. A ±5–10 mm crown moves the tuning only about 2–4 %, which is below dyno noise. That is why the
  earlier crowns looked like nothing. A visible change needs 10–25 mm per runner, which only cutting at the bottom
  makes possible. That's why this direction is the right one.
- **Mismatching the cylinders:** all three share one airbox. In TE1 the outers are shorter and bigger in bore near
  the mouth, so their tuning moves up, roughly +300 to +600 rpm by equivalent length. The centre is longer, so it
  moves down roughly 250–500 rpm. Instead of shifting the whole hump, this spreads the three peaks across
  10,000–12,000 to flatten the top end. These are hand estimates, not model runs.
- **What it costs:** the model only looked at 10–12k, and the trade lands lower, probably somewhere in 7,000–10,000.
  With a shift at 11,500, an upshift in the upper gears drops you to roughly 9,500–10,000, so **check 9–10k on
  the dyno too**, not just the top.
- **Fuel:** BT's map doesn't adjust for the intake change. One percent more air is about one percent leaner, so
  log a wideband at every test.

## 3. What changed from the handoff, and why

| Change | Why (gains / losses) |
|---|---|
| Heights = measured stock + (−7 / +16 / −7) | Builds the runner the model tested (section 1) |
| Mouth moves along its own axis; stock bend angle and radius kept | The compartment walls lean with the stacks, so wall clearance stays as stock. The centre gets 16 mm closer to the lid and the outers 7 mm further away |
| 52 mm clear mouth gets a **5.5 mm full-radius rolled lip** (74 mm OD, same as stock) | The modeled mouth turns radial with an almost sharp edge (about 0.2 mm radius), which gives higher entry loss than stock. Rolled over, it keeps the model's 52 mm mouth with a stock-like entry |
| Same bend angle and radius as stock, with the bore contracting through it | The bend sits where the bore tapers 49 → 45 mm (average about 46 mm), so bend loss is about stock or slightly lower (about 5–8 %). Contracting flow through a bend stays attached better. Putting the whole bend at 49 mm would cut its loss about 30 %, but it changes the area profile the model tested, so it's left as a later option |
| Flat sealing face printed on the bed, flush bore, nothing inside the bore | No step, no internal sleeve, flattest possible sealing face |
| Split keeper: 45° cone over the stack flange plus V-groove around the molded bead, closed by a 9 mm band | Positive capture both ways, not friction or glue. The band squeeze also pushes the stack down onto the rubber (0.2–0.6 mm preload), and the cone and V centre the bores. Prints without supports |
| Cutting guide that seats on the same bead | Square cut at exactly the stub height, so the joint seals |
| CTRL set: stock-shape copy with the same joint | Tests the joint by itself. If CTRL loses power against the uncut box, the joint is the problem, not the stacks |
| 38/54/38 dropped | 1 mm is inside the cut and print tolerance, so not worth a dyno session |

![joint](views/joint_detail.png)

## 4. Parts to print

| File | Qty | Material | Notes |
|---|---|---|---|
| `stl/TE1_stack_L.stl`, `_C`, `_R` | 1 each | ASA, or PA-CF / PET-CF | Upright on the flat base. 6 walls, 0.12–0.16 mm layers. Tree supports **outside only** (block the bore). Sand the lip roll and the first 15 mm inside with 400 grit |
| `stl/MX1_stack_L.stl`, `_C`, `_R` | 1 each | ASA, or PA-CF / PET-CF | **Recommended set** (`opt_study/RESULTS.md`). Each runner is different: left, centre and right files are not interchangeable |
| `stl/RS1_stack_L.stl`, `_C`, `_R` | 1 each | ASA, or PA-CF / PET-CF | **Race set for 10–12k**, with the hose-clamp collar. The right stack has the 60 mm trumpet |
| `stl/CTRLC_stack_L.stl`, `_C`, `_R` | 1 each | same | Stock-shape control with the hose-clamp collar, for A-B dyno tests of any collar set |
| `stl/TR1_stack_L.stl`, `_C`, `_R` | 1 each | ASA, or PA-CF / PET-CF | **Track set**, with a built-in slotted collar and one hose clamp per stack (section 9). Print upright on the collar with a 5–8 mm brim, then snip the 6 breakaway bridges at the bottom of the slots (section 9) |
| `stl/TE2_stack_L.stl`, `_C`, `_R` | 1 each | ASA, or PA-CF / PET-CF | **Top-end set** for 10,500–12,000 (`opt_study/RESULTS.md`). The centre file differs from the outers |
| `stl/TE1V_stack_L.stl`, `_C`, `_R` | 1 each | same | Venturi test set (section 8), same keepers |
| `stl/CTRL_stack_L.stl`, `_C`, `_R` | 1 each | same | Control set (section 7) |
| `stl/keeper_half.stl` | 6 | ASA or PA-CF, 100 % | Upright as exported, no supports |
| `stl/cut_guide_half.stl` | 2 | anything (PLA is fine) | Exported blade-face-down |
| `stl/fitcheck_base.stl` | 1 | anything | 15-minute print to test the keeper fit on the stub before printing stacks |

No PLA or PETG for running parts: the box runs hot next to the engine. Hardware: 3 × 9 mm boot bands closing
around 61–62 mm, either stepless ear clamps sized about 58–63 mm or 9 mm worm clamps covering 61 mm. Turn worm
housings fore or aft, not toward the neighbour; the gap between keepers is about 14 mm. Mark the bend direction
with a paint pen. The small rib above the keeper on each stack is the lean-direction mark.

## 5. Measure (donor box), then rebuild

Put the numbers into `stack_config.json`, run `python build_stacks.py`, or send them to me.

**Before cutting**
1. Use clay on each stock lip, then close the lid and torque it. Measure the thinnest squash anywhere around the
   rim. The **centre needs at least 36 mm**, because TE1 brings it 16 mm closer and it needs about 20 mm left. If it
   has less, set `delta.C` lower before printing.
2. Paint a line on each bead on the side the mouth leans toward.

**Cut** each runner using the printed guide (two halves around the bead, with a rubber band in the groove). Run a
sharp blade wet with soapy water flat along the guide's top face.

**After cutting, on the removed tops** (`stock_upper`)
3. `length`: cut face to lip crest along the centreline, the average of a tape run along the inside and the outside
   of the bend.
4. `bend_deg`: set the cut face flat on the table and measure the lip plane's tilt with a phone level.
5. `top_straight`: from the crest down to where the outside of the bend starts curving.

**On the stubs** (`cut`)
6. `bore_id` and `rubber_od` at the cut, each in two directions.
7. `stub_above_bead`, plus `bead_od` and `bead_height`.
8. `gap_below_bead`, from the bead to the floor flange. If it's 0, set 0.
9. `rubber_od_below_bead` and `od_over_ribs_at_cut`.

## 6. Fit and safety checks (stop if any fails)

- Print `fitcheck_base` plus 2 keeper halves, then band them onto a stub. The halves should close to under 0.5 mm
  gap, with no rocking and no visible step in the bore. Check by finger or phone camera; under 0.3 mm is the target.
- Fit the full set with the lid closed. Re-check clay clearance on the **whole** rim of the centre lip, and the
  neighbour gaps. The parallel-runner layout check gives about 13 mm.
- Pull test after a hot run: each stack holds a 5 kg pull without moving. Re-check band tension after the first
  heat cycle.
- Inspect after every session. Anything that cracks or sheds inside the clean side goes into the engine.

## 7. Dyno day (same dyno, same BT map, 93, DNA filter, exhaust and inlet boot throughout)

1. Original uncut box: 4 pulls.
2. Donor box with **CTRL**: 4 pulls. This should match step 1 within noise. If it's lower, the joint is leaking or
   stepped. Fix that first.
3. Donor box with **TE2** (top end) or **MX1** (10–10.5k): 4 pulls.
4. Donor box with **TE1V** (venturi): 4 pulls. Judge it against TE1, since the venturi is the only difference.
5. Donor box with **CTRL** again: 4 pulls.

Log a wideband and intake air temperature, and start every pull at the same coolant and air temperature (±2 °C).
A set counts as a gain only where it beats the average of steps 2 and 5 by **more than twice the
pull-to-pull spread over at least 1,000 rpm**. Look at 9,000–12,000 for the gain and 7,000–10,000 for the cost. If lambda goes more than
about 2 % leaner with TE1, tell BT. Stack swaps are keepers and bands only.

## 8. Venturi test set (TE1V)

![venturi](views/bore_profiles.png)

TE1V uses the same lengths and the same −7 / +16 / −7 mismatch as TE1. The only change is inside the bore:

- **Bigger opening:** 56 mm clear mouth and 53 mm neck, against TE1's 52 / 49. The rolled lip is 4.5 mm radius, so
  the OD stays at 74 mm.
- **Funnel:** a smooth contraction down to a **45 mm throat half way** between the cut and the crest. That is 29 mm
  up on the outers and 39 mm on the centre. The funnel is part of the wall all the way round, so it needs no
  struts in the airflow.
- **After the throat:** it opens to 47 mm over 14 mm (under 6.5° per side, so the flow stays attached), then
  narrows back to the 45 mm cut bore 6 mm above the cut, clear of the keeper.
- **No new restriction:** the throat equals the bore already at the cut. The throttle-body entry (about 42 mm) is
  still the narrowest point in the runner.
- **Printing:** the inside never overhangs more than 47°, so there are no supports in the bore. It fits the same
  keepers.

What a venturi can and can't do here:

- **No fuel job.** In a carburettor the venturi's job is suction for the fuel jet. With injection nothing uses
  that suction.
- **It can't add airflow on its own.** Air speeds up through the throat but loses the same amount of pressure,
  and the widening section only wins most of it back. In steady flow it is a small loss, mostly felt at
  11,500–12,000 where flow is highest.
- **Where it could still help:**
  - *Waves:* the big top end acts shorter (toward top end) and the throat acts longer. Each reflects part of every
    pulse, and the net effect isn't predictable by hand. That is what this test finds out.
  - *Reversion:* a funnel lets air in more easily than back out, which can tidy the range where the intake pulses
    backward, usually low and mid rpm.
- **Expect** a small change in either direction. Keep it if TE1V beats TE1 by more than the noise somewhere you
  ride, without losing more than that at 11,000–11,500. The `venturi` block in `stack_config.json` sets throat size,
  position, opening size and diffuser. One change per test print.

## 9. Hose-clamp collar (all optimised sets)

![collar](views/collar_detail.png)

MX1, TE2, TR1, RS1 and the CTRLC control attach without the separate keeper.

**How it fits:**

- **Fit:** the bottom of each stack is a sleeve that slides down over the cut rubber. A flat inner ledge sits on
  the cut face, so the bore lines up flush. A 45° cone inside seats on top of the molded bead, so the stack lands
  at the same height every time.
- **Grip:** **6 slots** turn the sleeve into fingers. A hose clamp on the band seat squeezes them onto the bead
  and the rubber.
- **Airflow:** the slots stop 0.8 mm below the cut line, so nothing opens into the airflow.

**Built to survive printing** (Dec 2026 revision):

- **Fingers:** 2.8 mm thick, up from 2.0, and 6 wider fingers instead of 8 thin ones.
- **Footprint:** the bottom is flat and about 3.5 mm wide on the bed, with no outer chamfer and only a 0.3 mm inner
  lead-in. That gives about 640 mm² of bed contact per stack.
- **Breakaway tie ring:** a 1 mm clamp lip runs round the bottom and is **left uncut across the slots** for its
  first 0.8 mm. It holds all six fingers together while they print. **After printing, snip the six small bridges**
  (about 0.9 × 0.8 mm each, one at the bottom of each slot) with flush cutters or a hobby knife so the fingers can
  close. The lip then keeps the clamp from sliding off.

**Print settings:** print upright on the collar with a **5–8 mm brim**, 4+ walls (the fingers are solid), and
slower first layers. ASA or carbon-filled nylon / PET. The 2.8 mm inner seal ledge is a short overhang; add
supports inside the collar only if it sags.

**Clamp:** an 8–9 mm band. The seat is 61.5 mm OD and the lip 63.5 mm OD. Turn the clamp screw fore or aft, not
toward the next stack. With the default 2 mm stub above the bead, the fingers are 6.4 mm long and a 9 mm band hangs
a little over the relief ring above, which is fine. For a full-width band on the fingers, cut about 4 mm above the
bead: set `cut.stub_above_bead` to 4 and rebuild, which updates the collar and the cutting guide together.

**Fit check:** tighten the clamp and look down the bore. You should see no step at the cut, and the stack shouldn't
rock. Re-check the clamp after the first heat cycle.

**Settings** in `stack_config.json` → `build`: `collar_wall`, `collar_slots`, `collar_slot_width`,
`collar_tie_ring`, `collar_lip`. Any new set uses the collar with `"base": "collar"` on each runner.

## Files

`build_stacks.py` (geometry), `render_views.py` (pictures), `stack_config.json` (every dimension),
`views/report.txt` (lengths, bend radius, lip sizes, neighbour gaps, warnings). Needs Python with
`numpy trimesh manifold3d scipy matplotlib`.
