# Extending the removable correction to higher minus powers

The earlier 38 mm overlay was evaluated at −2 D sphere / −1 D cylinder. This study traced new assemblies at −5 D and −9 D sphere, each with −1 D cylinder. It asks how much of the nominal optical design survives a stronger prescription, and how the answer changes when the carrier supplies part of the correction.

![High-minus simulation showing edge thickness across prescription and paired contrast before and after exit-surface fitting](high-minus-comparison.svg)

## The thicker patch is only one part of the problem

| Prescription | Full correction on plano carrier | High-index patch on plano carrier | Powered carrier and weaker patch |
|---|---:|---:|---:|
| −2 D sphere / −1 D cylinder | 2.25 mm | 1.92 mm | 2.25 mm |
| −5 D sphere / −1 D cylinder | 3.52 mm | 2.83 mm | 2.32 mm |
| −9 D sphere / −1 D cylinder | 5.46 mm | 4.12 mm | 2.47 mm |

These are maximum axial edge thicknesses of the **removable part** before freeform fitting. Moving power into the carrier saves 2.99 mm of patch edge thickness in the −9 D case. Total stack edge thickness only falls from 7.50 to 6.90 mm because the carrier carries the extra power. The −9 D patch then depends on a carrier already supplying −7 D sphere. Fitting the exit surface raises the split design's patch edge to 2.71 mm. [Geometry table](geometry.csv) · [Freeform development data](freeform_development.csv)

A prescribed 1% decrease in the exit surface’s curvature departure from the entrance shifts the modeled −9 D full-patch X power about +0.09 D. The split design shifts about +0.02 D under its corresponding perturbation. This test changes curvature directly. The amount of curvature change caused by attachment remains unmeasured.

## The nominal off-axis contrast can be recovered in the model

All four fitted configurations scored all ten evaluation views from 0° to 30°. The fitting inputs used seven different viewing tuples at 500 mm. Scores use a matched paraxial receiver and three discrete wavelengths.

| Prescription and design | Minimum score before fit | Minimum score after fit | Fitted median | Largest loss in any one view |
|---|---:|---:|---:|---:|
| −5 D, full correction patch | 0.024 | 0.155 | 0.268 | 0.004 |
| −5 D, powered carrier and patch | 0.030 | 0.148 | 0.341 | 0.004 |
| −9 D, full correction patch | 0.004 | 0.206 | 0.298 | 0.006 |
| −9 D, powered carrier and patch | 0.010 | 0.124 | 0.273 | 0.006 |

Each fit adjusted four exit-surface coefficients while retaining the target powers at the center. The full-correction design gained the most in worst-view score at −9 D, with the thickest patch edge. At 30° gaze and 90° azimuth in the unfitted −9 D full-patch model, the fixed contrast score was 0.007. Numerically removing wavelength-specific mean defocus and astigmatism raised it to 0.408. Aligning color centers alone raised it to 0.015. In that case, the diagnostic points first to off-axis wavefront error. It does not prove one surface can remove those terms simultaneously at every field angle. [Baseline, apertures and optical diagnostics](optical.csv) · [Paired candidate scores](freeform_evaluation.csv)

The baseline grid check repeated 36 cases at 129 pupil samples per axis. The largest change in the fixed score was 0.00042. Stronger powers needed up to 20 aiming iterations. This study increased the cap from 12 to 64 while retaining the same 0.2 µm geometric tolerance. It records clipping separately.

The single-element modeled reference family gives context for the poor unfitted scores. At −9 D its three baseline menisci had different worst scores, from 0.008 to 0.028. That range shows why the comparison needs a specified, measured custom lens before any claim about parity. The analysis uses an idealized receiver and leaves physical contact, scatter, wash durability and real higher-power spectacle performance unresolved.

## Carrier match remains the practical bottleneck

The nominal freeform gains survived the two selected 6 mm pupil probes without clipping. At 35°, the modeled score for the −9 D full-correction patch fell to 0.079, compared with 0.205 for the powered-carrier assembly at the same view. Across the fitted 97- and 129-point checks, the maximum paired score difference was 0.00036. [Wide-gaze and grid checks](candidate_stress.csv)

A rigid patch on an 82 mm carrier modeled with a fully filled gap shifted both axial powers by about −0.144 D. A 78 mm carrier shifted them by about +0.153 D. This persisted even when the carrier supplied most of the prescribed power. The model predicts a different sensitivity for curvature loss within the patch and curvature mismatch across the mounting interface.

| −9 D design on an 82 mm carrier | Minimum on matched carrier | Minimum with unadjusted patch | Minimum after restoring both axial powers |
|---|---:|---:|---:|
| Full correction patch | 0.245 | 0.142 | 0.246 |
| Powered carrier and patch | 0.171 | 0.106 | 0.180 |

These are the same five conditions across each row. They are distinct from the ten-case minima above. The last column uses a separate patch curvature for each carrier. This test supports investigating a matched-carrier system, since the surface needed to recover contrast depends on the carrier. For arbitrary surfaces, the outstanding design problem is how to preserve the power after repeated wet and dry mounting without individually recutting the patch. Before making a performance claim, measure the seated gap and surface shape and compare fixed-focus and through-focus contrast with a same-prescription custom lens. [Carrier mismatch data](carrier_mismatch.csv) · [Axial power compensation](curvature_compensation.csv)

## Reproduce

Run from this study directory after installing the [project dependencies](../../requirements.txt).

```sh
OPENBLAS_NUM_THREADS=1 python screen.py
OPENBLAS_NUM_THREADS=1 python freeform_trial.py
OPENBLAS_NUM_THREADS=1 python seating_trial.py
python summarize.py
```

[Protocol, assumptions and references](Protocol.md)
