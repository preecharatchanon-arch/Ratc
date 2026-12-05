# Through-focus analysis

A loss of contrast at one focus setting could come from a shifted focus or from blur that persists after refocusing. This study swept focus at a fixed view, using the difference between the overlay wavefront and a modeled comparator.

At 400 mm from the modeled eye pivot, 17° gaze, and a 5 mm pupil, the fixed score with the original comparator was **0.472**. A common focus adjustment raised it to **0.585** on the 129-point pupil grid. Moving the comparator to the overlay’s rear vertex raised the fixed score to **0.556**. A different comparator reversed the sign of the best focus adjustment. That reversal recurred in two additional 24° conditions. These results motivated testing each optic against a common receiver in the next study.

[Protocol](Protocol.md) · [Figures](through-focus.png) · [Per-case summary](summary.csv) · [Through-focus sweeps](through_focus.csv) · [Sign-reversal checks](repeat_check.csv)

Run from this directory with the project dependencies.

```bash
(cd legacy && OPENBLAS_NUM_THREADS=1 python budget.py)
OPENBLAS_NUM_THREADS=1 python diagnose.py
OPENBLAS_NUM_THREADS=1 python repeat_check.py
python plot_results.py
```
