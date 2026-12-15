675SS Oval84 dyno stack (T29 "Roll", as tested) on the v3 / v3 +10 base
=========================================================================

Print three identical parts: left, centre and right are the same. Units are mm. The part frame is the v3's: the socket
face is at z = 0 and the bend turns toward +x (the filter).

WHAT IS KEPT FROM THE v3 (the part your v3 +10 shares)
- Everything below the plane square to the centreline at station s 72: the socket, boot bands, both flanges, the
  anti-rotation key, the groove the airbox lip sits in, and the ring above it.
- The v3 STEP's flange top is the same face the study used as the fitted +10's datum: point (1.934, 0, 61.487),
  normal (0.144, 0, 0.990). The base and the +84 route therefore sit in the same frame as the study.
- Check: 19,035 surface samples from the socket face up to the ring top lie on the new part within 0.03 mm
  (mesh tolerance). Above the ring there is only plain tube wall. In the last ~1.5 mm under the s 72 joint the new
  oval body overlaps it, and that wall is up to 0.34 mm thicker.
- The v3's two half-round beads on the bend sit above s 72 and are not on the tested part, so they are gone.

WHAT IS THE OVAL84, AS TESTED (T29 study: rings/oval_id.csv and routes/oval_plus84_upper.csv)
- Bore:
  - 40.5 round from the ring (s 14.5) to s 29.
  - Tapers to 47.29 round at s 70–72.
  - Holds 47.29 equivalent diameter while flattening to 55.9 x 40.0, then runs flat.
  - Final 18 mm flare to 64 x 40 at s 220.3.
- Rolled lip: the bore opens by 3 mm over a further 1.5 mm, to 67 x 43, as in the tested "Roll" profile. The outside
  rounds in to meet it, leaving a 0.5 mm flat at the crest.
- Route: the fitted +10 centreline is kept to s 72. After that it follows the study's +84 folded route (50.95 mm
  bend radius), ending with the mouth facing the filter.
- Outside: the study's envelope, 53.3 x 52.3 at s 72 rising to 70 x 46 at the rim. The upper wall is 2.5–3.0 mm.
- Thinnest wall: 1.91 mm at s 60, under the airbox-lip groove. Your fitted +10 has the same bore there (45.64), so
  it has the same wall. The study logs 1.88 mm.

VERIFIED
- The STL is one watertight body. The STEP reads back as one valid solid, 113.1 cm3 (the v3 is 93.6).
- The bore is within 0.06 mm of the tested ID at every 2 mm station from s 16 to s 219.5. The equivalent diameter is
  within 0.04 mm (oval84_verify.json, oval84_bore_check.csv).
- Tallest point: z 148.1 in the part frame. The v3 is 143.4; the study puts the fitted +10 at 151.0.

FIT WARNING (added after the E118 cold fit)
- The E118 would not let the lid close: the lid pushed it down into the filter. In the study's reconstructed frame the
  E118's top is 47.1 mm above the filter, so the real lid there is lower than the reconstructed 52 mm, roughly 44-45 mm
  or less.
- The Oval84 is about 2 mm taller than the E118 at every station over the filter (48.5 vs 46.9 mm at the top) and sits
  closer to the filter (3.4 vs 6.2 mm). Expect it not to close either. Do not print a set before a cold fit, and see
  ../e118_redesign/README.md.

NOT VERIFIED: FIT IN THE CLOSED AIRBOX
The study's own clearance numbers are nominal, and they rest on a 52 mm lid-to-filter gap that was never measured:
- rims 3 mm from the roof and the filter;
- rims 7 mm from each other at 77 mm pitch;
- side margin +2.21 mm, or −0.53 mm if the assumed 8 mm rise is not there.

Before the dyno, cold-fit one part with the lid closed (a fast, low-infill print is enough). Put clay on the rim and
the arch top, close the lid, and measure. Also check that the mouths do not crowd the filter face or the snorkel.

DYNO TEST
- Run FS10 (your fitted +10), then Oval84, then FS10 again, with at least 3 WOT pulls per block on the same day.
- Hold the coolant and intake air temperature at the start of each pull. Log lambda: the model assumes fuel follows
  the extra air.
- Accept a change only if it beats 2 x scatter x sqrt(1/n1 + 1/n2), where scatter is the pull-to-pull standard
  deviation of the FS10 pulls.

What the model predicts (scaled from the model, not a dyno gain), with ranges across the study's scenarios:
- +4 to +6 hp at 8,000–8,500 (+1.5 to +5.7 across scenarios).
- -1.6 to -1.9 hp at 5,500.
- About +0.4 hp at 11,500 once the grid is converged (-1.6 to +5.0 across scenarios).

FILES
- performance_stack_oval84_dyno.step / .stl: the part.
- oval84_section.png: bend-plane section over the v3.
- cad/: build_oval84.py, verify_oval84.py, section_plot.py, v3_prof.json (the measured v3 centreline), and the two
  study CSVs the part is built from.
