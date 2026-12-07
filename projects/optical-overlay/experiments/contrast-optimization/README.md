# Off-axis contrast optimization

The −2 D moderate-power prototype recovered centered near contrast after a spacing change, but it still blurred oblique views. The original fitting step targeted monochromatic wavefront curvature. This study optimizes the actual three-wavelength contrast score across the field, while retaining the original distance correction and the spacing that recovered near focus.

![Paired numerical contrast and change to the patch exit surface](contrast-comparison.svg)

[Offline viewer for this design](../../visual/prototype-viewer.html) · [Current lab handoff](Engineering-Note.md)

## Selected exit surface

The best development design retained the original 80 mm plano carrier. Changing only the fourth- and sixth-order exit terms gave the smallest worst-view deficit among the tested surface orders and carrier curves on the development set. The new exit shape keeps the same central curvature, vertex power and pupil spacing. In the original 21° distance view, the fitted green-line mean focus error fell from −0.052 D to −0.006 D. [Development comparison](development.csv) · [Updated optical profile and bench handoff](Engineering-Note.md)

| Original test view, −2 D bench | Original blueprint | Optimized patch | Archived modeled spectacle lens |
|---|---:|---:|---:|
| Infinity, centered, 5 mm pupil | 0.719 | 0.718 | 0.720 |
| 330 mm, centered, 5 mm pupil | 0.675 | 0.673 | 0.677 |
| Infinity, 21° gaze, 5 mm pupil | 0.341 | 0.405 | 0.420 |
| Infinity, 25° gaze, 5 mm pupil | 0.280 | 0.341 | 0.348 |

The 129-point comparisons also cover 12 tuples omitted from fitting, with 11 of them new relative to the moderate-power study. Against the archived fitted spectacle model, the worst gap fell from **0.097 to 0.012**. Both median scores round to 0.452. The same optimized geometry passed the 0.030 paired-loss screen on both case sets. The scores describe fixed-receiver contrast in a three-line optical simulation. Physical parity is unverified. [Paired scores](evaluation.csv) · [Summary](comparison.csv) · [Finer-grid check](grid-check.csv) · [FFT calculation of the same OTF](fft-check.csv)

## The gain survives a refitted spectacle reference

The comparison also gave the single-element spectacle model the new optimizer. It could change its base curve and use an eighth-order term. It selected the 85 mm base curve and the three-term surface on the development views. Against this refitted reference, the overlay's maximum deficits were **0.00965** across the 12 comparison views and **0.01344** across the ten original views, with full coverage. The two lenses were modeled with the same receiver and evaluation criteria. A measured freeform or conventional spectacle lens can yield different results. [Refitted reference coefficients](refined-reference.csv) · [Comparison against the refitted reference](refined-comparison.csv)

## Manufacturing inputs that still matter

All 16 tested signed corners stayed within a 0.030 loss from the optimized overlay's own nominal score. The worst was 0.0292, close to the limit. These tests combine small specified departures in carrier radius, exit power, fourth-order figure and lens placement. The model uses centered, fully filled surfaces. Bubbles, adhesion, scatter, wear and wash cycles remain physical tests. [Combined tolerance results](corner_summary.csv)

Material dispersion deserves a separate measurement. At index 1.417 instead of 1.414, with the same Abbe number, restoring the green-line vertex power brought the worst loss from 0.0396 down to 0.00064. At nominal index and Abbe 45.4 instead of 50.4, the score loss was 0.0364 even with green-line power matched. Moving the nominal design 0.75 mm toward the pupil also exceeded the loss screen in one tracked case. [Material and placement tests](material_summary.csv)

A separate [local figure screen](local-figure.md) tested smooth exit-face bumps and dimples while preserving central power. The largest losses depended on whether the deformation intersected the oblique ray bundle. The bench follow-up measures off-axis performance on the seated sample.

## Reproduce

Run from this experiment directory after installing the [project dependencies](../../requirements.txt). Validation uses the saved selected surfaces. These scripts overwrite the corresponding outputs, so use a separate checkout to preserve the archived bytes.

```sh
OPENBLAS_NUM_THREADS=1 python optimize.py
OPENBLAS_NUM_THREADS=1 python validation.py
OPENBLAS_NUM_THREADS=1 python material.py
OPENBLAS_NUM_THREADS=1 python fft_check.py
python figure.py
```

[Protocol, thresholds and references](Protocol.md)
