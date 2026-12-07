# Local shape errors can escape a vertex-power check

The optimized −2 D model passed a narrow set of global geometry perturbations. A reseated flexible optic could also develop a local ripple or dimple. This screen checks how a smooth error confined to one part of the exit face changes fixed-receiver contrast while leaving the nominal central vertex power unchanged.

The perturbation is a compact radial polynomial around a prescribed point on the positive X axis. If `u` is distance from that point divided by the support radius, the added axial sag is `peak × max(0, 1 − u²)^4`. Both signs were tested. The patch remains perfectly filled, centered and fully clear in the model. The test includes four 5 mm pupil views, including opposite 25° distance views. Rays are re-aimed and traced at each wavelength. The analytic surface gradient is checked against finite differences. Selected cases are repeated on a finer grid.

This is a sensitivity test for a family of smooth exit-surface errors. It gives no manufacturing yield, universal sag tolerance, clinical threshold or model of adhesives or bubbles. The model uses the same receiver, three wavelengths and two spatial frequencies as the [contrast optimization study](README.md).

## Result

A bump centered 13 mm off-axis, with 2 mm support radius and 0.5 µm peak sag, reduced the modeled 25° distance score from **0.3412 to 0.2710** at the finer grid. The opposite 25° view and the straight-ahead score were unchanged for that bump. The local perturbation is zero in a neighborhood of the vertex and leaves paraxial vertex power unchanged. This does not model the finite measurement aperture of a specific lensmeter.

| Peak bump at that location | Paired contrast loss at 25° |
|---|---:|
| 0.1 µm | 0.0062 |
| 0.2 µm | 0.0172 |
| 0.3 µm | 0.0321 |
| 0.5 µm | 0.0702 |

The 0.030 model loss screen was crossed between the sampled 0.2 and 0.3 µm cases for this shape and position. Across 440 traces, no modeled view clipped. Where rerun, the maximum change in paired loss between 97 and 129 pupil samples per axis was 0.000361. The figures give a reason to measure local optical performance before specifying a tolerance for an actual material.

## First physical measurement

Put a same-prescription spectacle reference, a rigid optical witness and the flexible patch in the same fixed-receiver test. Measure centered and opposite 20–25° views, with the receiver held at the reference focus. Through-focus images help identify whether a deficit is mostly focus shift. Record the mounted transmitted wavefront over the illuminated regions, or separately map the exit surface with a calibrated method. Save the aperture, coordinates, refraction and spacing with the images. Repeat the same setup after a dry remount before testing washing.

If off-axis quality is poor even in the rigid witness, check the geometry, optical material and receiver first. If only the flexible patch loses quality after reseating, inspect the local surface shape and coupling interface. [Optical profile](Engineering-Note.md) · [Bench setup](../moderate-power-prototype/Bench-Blueprint.md) · [Hartmann–Shack performance measurements on ophthalmic optics](https://doi.org/10.1364/AO.47.006434)

## Reproduce

```sh
OPENBLAS_NUM_THREADS=1 python local_figure_check.py
```

[Per-view results](local-figure.csv)
