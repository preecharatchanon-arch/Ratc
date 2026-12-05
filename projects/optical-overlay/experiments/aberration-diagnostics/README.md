# Defocus, astigmatism and lateral color

This study removed modeled aberration terms one at a time to estimate which contributions were largest before changing the optic. At 400 mm and 30° gaze, the monochromatic contrast score went from **0.361** to **0.706** when both mean defocus and the directional quadratic term were removed. These removals were numerical diagnostics.

For the three-wavelength calculation at the same view, the score was **0.182** with the modeled wavelength-dependent image shifts and **0.380** after aligning the color image centers in software. A comparison lens also showed lateral color loss. The result motivates measuring color-dependent image position on both specimens.

Optiland 0.6.3 checked ray intersections, directions and optical paths using the same modeled surface and material assumptions. The image calculations use the project’s own receiver and pupil model.

[Protocol](Protocol.md) · [Figure](aberration-and-color.png) · [Aberration removal](ablation.csv) · [Overlay dispersion](dispersion.csv) · [Reference dispersion](reference_dispersion.csv) · [Ray cross-check](optiland_crosscheck.csv)

```bash
OPENBLAS_NUM_THREADS=1 python diagnostic.py
python plot.py
```

To rerun the separate ray trace, follow the [Optiland setup](../../docs/AUDIT.md#optional-optiland-cross-check).
