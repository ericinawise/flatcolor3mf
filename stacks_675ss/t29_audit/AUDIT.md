# 675SS T29 study audit

Audit of the uploaded `675SS_T29_Numerical_Review` package (numerical edition, no STEP files), 2026-12-10.
The full report with tables is the "675SS T29 Study Audit" doc; this file keeps the decision, the numbers that matter
and how to rerun the checks. All hp values are the study's scaled output (BT curve × torque change ÷ V2 torque), case N.
None of them is a measured dyno gain.

## Decision

- Do not build Oval84 for top end. Its gain at 11,500 rpm is about +0.44 hp once the grid is converged. Across the
  scenario set it runs from −1.64 to +5.01 (3 mm grid), so even its sign is not robust.
- Oval84 is a midrange part. It moves the main ram peak from about 11,000 to 8,250 rpm: about +5.9 hp at 8,250 and
  −1.6 to −1.9 hp at 5,500. The independent acoustic model confirms where that peak lands. Its size is probably
  overstated: the 0-D box, an optimistic bend loss, a 3 mm wall gap and fuel always following air all favour it.
- +3–4 whp at 11,500 from stacks is not supported. Of 744 rows (638 designs, 18 batches), the best is +1.94 hp,
  on a coarse grid with zero bend loss. Moving the tune needs the narrow port and throttle sections to change, not
  the wide stack.
- Keep FS10 as the benchmark. The next test is FS10 / M8 / FS10 back-to-back, accepted only if the gain exceeds
  2σ√(1/n₁+1/n₂) of the pull-to-pull scatter.

## Key numbers

Grid convergence. The 1.6 mm and 3 mm rows are the study's. The 0.7, 0.5 and 0.35 mm rows are new audit solves,
16 cycles each, with the exhaust grid tied to the intake grid as in the study:

| Grid (mm) | Oval84 @ 8,250 | Oval84 @ 11,500 | M8 @ 11,500 |
| --- | --- | --- | --- |
| 3.0 | +5.70 | +1.00 | +0.55 |
| 1.6 | +5.78 | +0.67 | n/a |
| 1.0 | +5.87 | +0.55 | +0.49 |
| 0.7 | +5.86 | +0.45 | +0.48 |
| 0.5 | +5.86 | +0.45 | +0.49 |
| 0.35 | +5.92 | +0.44 | +0.47 |

Pressure wave at 8,250, integrated from the study's 2 mm traces:

- Net charge: FS10 239.6 mg/cycle; Oval84 252.9 mg/cycle (+5.5%).
- Port mean from 220° to IVC: 110.6 kPa (FS10) vs 117.9 kPa (Oval84). The port peak falls at 227° and 226°, so the
  phase is the same and only the amplitude is larger.
- Lip and valve mass agree within 0.12% per cycle.

Independent acoustic model (transfer matrices on the solver's own area profiles):

| Part | Resonance vs FS10 | FS10's 11,000 peak moves to |
| --- | --- | --- |
| Oval84 | 0.818–0.829 | ~8,030–9,000 rpm |
| M8 | 1.009–1.021 | ~11,100–11,230 rpm |
| M12 | 1.018–1.036 | ~11,200–11,400 rpm |

Adding a 0.6r end correction barely changes these ratios.

## Tests that ran

| Test | Result |
| --- | --- |
| `review/check.py` | PASS. Same output as the archive plus the SHA-256 line (all 160 hashes match). See `results/check_rerun.txt`. |
| `review/replay.py` | PASS, bit-exact on all 32 points. Run with g++ 13.3, Python 3.13, NumPy 2.5 and pandas 3.1, a different toolchain from the archive. See `results/replay_rerun.txt`. |
| Pulse integration | `scripts/pulse_check.py` → `results/pulse_check.csv` |
| Frontier over all paired batches | `scripts/frontier.py` → `results/frontier.csv` |
| Band metrics, 3 mm full sweeps | `results/bands_3mm.csv` |
| Duct profiles and acoustic model | `scripts/dump_ducts.py` and `scripts/acoustic.py` → `results/ducts.json` and `results/acoustic.csv` |
| Fine-grid re-solves | `scripts/gridrun.py` and `scripts/gridtab.py` → `results/raw_grid_*.csv` and `results/grid_refine.csv` |

Unverified:

- CAD solids, wall thickness and printability. The edition has no round_CAD or oval_CAD.
- Installed clearance and the lid-to-filter gap. The 52 mm gap is reconstructed.
- Any dyno result.

These checks repeat the study's own physics. A bit-exact replay shows repeatability, not accuracy. The acoustic model
is the only independent physics check here.

## Rerun

1. Extract the package into its own empty folder.
2. Copy `study/` to a fresh folder and compile it there with
   `g++ -O3 -std=c++17 -march=native engine.cpp -o engine`.
3. From that folder, run:
   - `python -I <scripts>/gridrun.py 0.7 audit_g07`
   - `python -I <scripts>/gridtab.py out.csv tight.csv audit_g07.csv`

   `pulse_check.py`, `frontier.py` and `acoustic.py` take their paths as arguments.
