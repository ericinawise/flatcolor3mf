675SS top-end runner TE100 on the v3 / v3 +10 base
===================================================

Print three identical parts; left, centre and right are the same. Units are mm. The part frame is the v3's:
the socket face is at z = 0 and the runner turns toward +x (the filter).

WHAT IS KEPT FROM THE v3
- Everything below the plane square to the centreline at station s 72: the socket, boot bands, both flanges,
  the anti-rotation key, the groove the airbox lip sits in, and the ring above it.
  The outside matches the v3 within 0.17 mm.
- The bore below s 72 is your v3 +10 (FS10 +1) bore, the same as the E118's (within 0.03 mm on 95% of points).
- The thinnest base wall is 1.91 mm under the groove, the same as your v3 +10.

THE NEW UPPER
- Route: from s 72, a 16.4 mm straight, then a 55 mm radius arc that turns 106 deg and levels off, which is the
  E118's route. Then a level run, with the mouth facing forward over the filter.
- Air path: 236.3 mm from the socket face, 100 mm longer than the v3 +10.
- Bore: 47.3 round at s 72, about 52 mm equivalent while it flattens in the turn, then a 31.7 x 65.7 flat oval
  (49.6 mm equivalent) along the level run.
- Mouth: a rolled lip of 2.4 mm radius. The bore curls to face straight out at the mouth plane (36.5 x 70.5 inside);
  the wall follows the curl at 1.5 mm and ends in a half-round crest. Outside at the mouth: 38.0 x 72.0.
- Walls: 3.0 mm at the joint, 2.5 mm along the runner, 1.5 mm in the curl.

VERIFIED
- The STL is one watertight body. The STEP reads back as one valid solid of 117.6 cm3 (the v3 is 93.6).
- The bore is within 0.10 mm (equivalent diameter) of the design at every 2 mm station from s 16 to the lip
  (../geometry/TE100/bore_check.csv).
- Side outline, in the study's reconstructed airbox frame, compared with the E118 as drawn:
  - at least 0.3 mm lower wherever the E118's top is above 25 mm;
  - at least 0.4 mm further from the filter;
  - highest point 45.6 mm (E118: 46.9), closest to the filter 7.6 mm (E118: 6.4);
  - mouth 18 mm further back;
  - width 72.0 mm, leaving 5.0 mm to the next unit at 77 mm pitch.

NOT VERIFIED: FIT IN THE CLOSED AIRBOX
The E118 did not let the lid close before the ridges were sanded. TE100 is inside the E118's outline everywhere,
so it closes wherever the E118 closes once sanded. Cold-fit one part first; a fast low-infill print is enough.
Put clay on the top of the arch and on the mouth crest, close the lid and measure.

PRINTING
- The 1.5 mm curl at the mouth is the delicate part. Print it with solid walls and handle it with care.
- If it feels too thin, use TE098 (topend_TE098_thicker_lip_step_stl.zip): 2.8 mm lip radius, 1.7 mm curl,
  98 mm longer than the v3 +10. In the model it is within 0.1 whp of TE100 everywhere from 10,000 to 12,000.

MODEL RESULT (scaled to the BT run, not measured; see ../README.md)
- Against your v3 +10, open box: +2.0 whp at 10,000, +0.7 at 10,500, +0.2 at 11,000, -0.1 at 11,500,
  +0.6 at 12,000. Average +0.6 over 10-12k; +1.6 over 6-9k.
- Mid-case airbox effects: average +0.6 over 10-12k, -1.0 at 11,500.

DYNO TEST
- Run FS10, then TE100, then FS10 again, with at least 3 WOT pulls per block on the same day. Hold the coolant and
  intake air temperature at the start of each pull, and log lambda.
- Accept a change only if it beats 2 x scatter x sqrt(1/n1 + 1/n2), where scatter is the pull-to-pull standard
  deviation of the FS10 pulls.
