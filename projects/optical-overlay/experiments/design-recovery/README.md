# Near focus and shape retention

The reusable-interface study found two problems for a washable, slightly flexible overlay. At a centered 325 mm view it gave up contrast to a fitted spectacle-lens model. Its response to carrier mismatch looked good only when both optical surfaces followed nearly the same curvature change. This study verifies the cause of the first problem and tests how sensitive the second result is to the assumed bending geometry.

![Modeled contrast changes after adjusting lens spacing and comparing two prescribed bend models](method-comparison.svg)

## Fixed focus and lens spacing

At 325 mm, the −5 D full patch had a green-line paraxial focus offset of **+0.084 D** relative to the bench receiver. The modeled spectacle reference had **+0.024 D**. The straight-through phase fit on a 0.5 mm pupil agrees with the paraxial calculation. With a 5 mm pupil, the residuals were +0.094 and +0.031 D respectively. This gap is already visible in first-order propagation through the different lens stacks. The larger pupil adds a smaller increment to the mean in this centered case.

Setting the bench to the modeled reference's own best focus reduced the −5 D patch's contrast deficit from 0.181 to **0.061**, with both lenses imaged at that same setting. Independent refocus made the patch look sharper still, but relies on a different focus for each lens. [Paraxial and ray comparison](focus_diagnosis.csv) · [Common-focus results](shared_focus.csv)

| Method | Observed effect |
|---|---|
| Fixed sphere offset | The tested offsets could improve central near contrast but lost contrast in other views. No tested nonzero offset passed the paired contrast margin across the numerical views. |
| Fourth-order exit-surface adjustment | With central power fixed, the tested radial sag changes improved the 305 mm axial score by at most 0.010. That fell short of the 0.050 recovery screen. |
| Reposition and recalibrate the whole stack | With paraxial infinity power held fixed at the model pupil, a shift of about 2 mm away from the pupil for −5 D, and about 1 mm for −9 D, matched the reference's near paraxial mean vergence at 325 mm. The centered −5 D full patch improved from 0.387 to 0.619 in that view. Its centered infinity score changed by about +0.001, but its 400 mm, 30° diagonal view lost 0.041. |

The 325 mm view set the spacing through the paraxial model. The 305 mm and 365 mm centered views were separate checks. This intervention establishes a way to improve near contrast through geometry. Any implementation would require a specified lens position and recalibrated lens powers. [Optical adjustment sweep](focus_summary.csv) · [Spacing selection](vertex_selection.csv) · [Per-view scores](vertex_evaluation.csv)

A subsequent four-term surface refit reduced the off-axis penalty. None of the four refits met the 0.020 loss floor on the full development set. The −5 D split-power candidate is worth retesting because it gained **0.213** in the 305 mm centered case while its largest loss across the separate challenge set was **0.012** on the finer grid. The −5 D full patch and both −9 D candidates still exceeded the paired-loss screen on that set. This is promising exploratory evidence for the split design. Absolute contrast against a measured spectacle lens and performance under simultaneous spacing and mounting variations still need testing. [Refit selection](refit_selection.csv) · [Paired refit results](refit_evaluation.csv)

## Equal curvature and equal axial displacement give different results

Both bend models keep the center power within 0.0015 D of target for the tested radius shifts. At −9 D, moving the full patch from its 80 mm carrier to a 78 mm carrier cost **0.004** contrast at worst if both surfaces received the same curvature increment. Preserving the axial thickness exactly by applying an identical displacement at every X,Y increased that loss to **0.060**. Across the four designs, both radius shifts and four views, every equal-curvature design passed the 0.020 contrast screen. Every equal-displacement design had a failing view.

The narrower equal-displacement screen gave worst losses of **0.012**, **0.025** and **0.046** for tested radius offsets up to ±0.25, ±0.50 and ±1.00 mm, respectively. These are sampled bounds around an 80 mm front radius, with the carrier rear curvature recalculated for its assigned power. They are candidate tolerances for a matched-carrier pilot. Actual bending, local sag, coating compatibility and wash durability require measurements. [Bend comparison](bend_summary.csv) · [Narrower carrier tests](carrier_window.csv)

A −5 D matched carrier remains the most controlled first bench comparison. Measure both surface maps, fixed-focus and through-focus contrast, then repeat after dry reseating and after washing. Central lensmeter power alone cannot establish optical stability. [Bench measurement plan](../reusable-interface/Bench-Plan.md)

## Reproduce

Run from this study directory with the [project dependencies](../../requirements.txt).

```bash
OPENBLAS_NUM_THREADS=1 python recovery.py
OPENBLAS_NUM_THREADS=1 python paraxial.py
OPENBLAS_NUM_THREADS=1 python vertex_trial.py
OPENBLAS_NUM_THREADS=1 python spacing_refit.py
OPENBLAS_NUM_THREADS=1 python carrier_window.py
python report.py
python figure.py
```

[Protocol and sources](Protocol.md) · [Grid checks](grid-checks.csv)
