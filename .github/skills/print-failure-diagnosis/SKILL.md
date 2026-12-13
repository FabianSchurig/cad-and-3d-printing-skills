---
name: print-failure-diagnosis
description: Diagnose a failed, warped, or badly fitting 3D print with a tight test-coupon loop and one variable per test.
disable-model-invocation: true
---

# Print Failure Diagnosis

## 1. Build the Test Loop First

Pick the fastest repeatable signal showing the defect: a caliper reading of the printed part, a cropped **test coupon** (only the failing snap-fit, dovetail, or bore — prints in a few minutes), or a tolerance ladder (`0.15 / 0.20 / 0.25 / 0.30 mm`).

## 2. Reproduce and Record Process State

Confirm the defect on the coupon and record: printer, nozzle, filament (brand, line, color, dryness), slicer version, layer height, wall loops, and print orientation.

## 3. Rank 3–5 Falsifiable Hypotheses

Write each hypothesis with the test that refutes it (e.g., *"Hole 0.25 mm undersize from first-layer squish → adding a 0.3 mm base chamfer makes the pin drop in"*):

| Symptom | Usual Suspects |
|---|---|
| Fit too tight / loose | Clearance per side, XY hole compensation, elephant's foot, wrong measured datum |
| Warping, corner lift | Bed adhesion, sharp base corners (`R < 4 mm`), drafts, PETG/PLA bed temp |
| Drooping overhangs, bad bridges | Angle `> 45°`, bridge `> 25 mm`, part cooling, print orientation |
| Layer splits, snapped clip | Bending load across Z layer lines instead of along XY, too few walls, short thick snap arm |
| Blurry fine detail | Feature narrower than `0.9 mm` (2 extrusion widths), layer height |

## 4. Change One Variable per Print

Measure before and after with the same calipers. Stop when one hypothesis survives and reproduces cleanly on the coupon.

## 5. Encode the Fix Permanently

Update the driving SolidCraft parameter (never scale a mesh), verify `inspect.interference = 0` and `inspect.overhang.report = 0`, re-export the lay-flat `.3mf`, and record the calibrated clearance in the design notes.
