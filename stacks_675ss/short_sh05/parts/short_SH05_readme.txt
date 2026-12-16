675SS short runner SH05 on the v3 / v3 +10 base (for the dyno A/B against TE100)
=================================================================================

Print three identical parts; left, centre and right are the same. Units are mm. The part frame is the v3's:
the socket face is at z = 0 and the runner leans toward +x (the filter).

WHAT IS KEPT FROM THE v3
- Everything below the plane square to the centreline at station s 72: the socket, boot bands, both flanges,
  the anti-rotation key, the groove the airbox lip sits in, and the ring above it.
  The outside matches the v3 within 0.01 mm at every 2 mm station below s 72.
- The bore below s 72 is your v3 +10 (FS10 +1) bore, the same as TE100's and the E118's.

THE NEW UPPER
- Route: the v3 +10's own centreline (the same 36 deg lean toward the filter), ending 5 mm sooner.
- Air path: 131.3 mm from the socket face, 5 mm shorter than the v3 +10 (136.3) and 105 mm shorter than TE100.
- Bore: round all the way. 47.3 at s 72, opening steadily to 59.0 at the throat (s 127.3), a 6 deg half-angle
  taper. The v3 +10 is about 52 mm at the same point. The bigger bore is what does most of the "shortening":
  in the model SH05 is tuned like a plain v3 +10 cut down by a little over 10 mm.
- Mouth: a rolled lip of 4.0 mm radius. The bore curls to face straight out at the mouth plane (67.0 inside);
  the wall follows the curl at 2.0 mm and ends in a half-round crest. Outside at the mouth: 69.0 round.
- Walls: 3.0 mm at the joint, 2.5 mm along the runner, tapering to 2.0 mm in the curl.

VERIFIED
- The STL is one watertight body of 69.6 cm3. The STEP reads back as one valid solid of 69.6 cm3
  (the v3 is 93.6). No repair was needed.
- The bore is within 0.03 mm (equivalent diameter) of the design at every 2 mm station from s 16 to the lip
  (../geometry/SH05/bore_check.csv). The upper's outside is within 0.54 mm of the design.
- Mouth outside measured on the mesh: 69.0 mm.

FIT (study airbox frame, reconstructed, not measured)
- Same centreline as the stacks you already run, so it sits in the same place.
- Highest point 10.8 mm above the filter top. The v3 +10's bell reaches about 16, so SH05 is about 5 mm lower.
- Mouth 69.0 across, against about 71 for the v3 +10's bell, leaving 8.0 mm to the next unit at 77 mm pitch.
- Between s 100 and s 128 the body is fatter than the v3 +10's (up to 62.6 outside against about 57), because the
  v3 +10 only widens in its bell. Cold-fit one part first; a fast low-infill print is enough.

PRINTING
- The 2.0 mm curl is sturdier than TE100's 1.5 mm. Print it with solid walls.

MODEL RESULT (scaled to the BT run, not measured; see ../README.md)
- Against your v3 +10, open box, case N: -0.8 whp at 10,000, -1.6 at 10,500, -1.7 at 11,000, +0.3 at 11,500,
  +1.3 at 11,750, +1.4 at 12,000. Average -0.6 over 10-12k, +1.0 over 11,500-12,000, -0.2 over 6-9k.
- The gain above 11,500 is the least certain part. Case N is the most favourable of the seven engine sets.
  Over 11,500-12,000, five of the other six show no gain (-0.1 to -1.8) and the sixth shows +0.2.

DYNO TEST
- Run FS10, SH05, TE100, FS10, with at least 3 WOT pulls per block on the same day. Hold the coolant and intake air
  temperature at the start of each pull, and log lambda.
- Accept a change only if it beats 2 x scatter x sqrt(1/n1 + 1/n2), where scatter is the pull-to-pull standard
  deviation of the FS10 pulls.
