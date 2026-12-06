# Moderate-power prototype screening protocol

## Model and evaluation

Use −2.00 and −3.00 D sphere, with zero cylinder, on one nominal plano carrier with an 80 mm front radius. This simplifies the pilot and avoids making high-minus correction and toric axis registration prerequisites. Compare a silicone-like optical material using assumed green-line index 1.414 and Abbe 50.4 with a rigid-like witness using 1.49 and 57. The filled layer uses assumed index 1.46 and Abbe 50. The separately fitted one-element numerical reference uses index 1.49 and Abbe 57 with an 85, 120 or 170 mm front radius selected on development. There is no measured commercial lens in the simulation.

Fit quartic and sextic radial departures to reduce off-axis wavefront curvature errors at six development views. Choose the trial fraction on those views using three-wavelength contrast and a floor on axial performance. Trace ten other conditions at 97 and 129 pupil grid points. The eight main views go to 25° gaze. Two 28–30° views are coverage and contrast stress probes. Compare the same optical geometry with 30, 34 and 38 mm clear apertures after fitting. Report clipping separately and use a paired numerical contrast loss margin of 0.030 versus the fitted conventional optic in every main view. Differences across powers are separate modeled prescriptions, with no assumption that changing the vertex radius alone produces the same field behavior.

Because the prototype has zero cylinder and is centered by design, nominal off-axis tests use one azimuth. Stress the decentered case in the modeled gaze plane. Physical evaluation must inspect other azimuths after mounting or under non-axisymmetric surface error.

## Spacing and tolerance

Use a separate centered 375 mm object distance to select bench placement from an idealized paraxial calculation. Solve for the modeled conventional reference’s mean pupil vergence while preserving the overlay's green-line distance power at the pupil. The scenario permits up to 5 mm of whole-stack displacement. Recalibrate the exit curvature while preserving the previous aspheric coefficients. Evaluate the changed geometry without changing the viewing conditions or fixed-receiver setting.

Select the prototype by the per-view screen, then the weaker spherical correction and coverage of both stress views. When no candidate passes the main optical comparison, this selection gives a candidate to investigate on the bench. It does not promote a failed optical comparison to a pass.

For the selected configuration, change one factor at a time across four fixed views and compare to that same specimen's nominal simulation. Use a 0.030 absolute score-loss limit to rank sensitivity. Apply two sign-corner widths for four combinations of departures in carrier radius, exit sphere, fourth-order coefficient and vertex spacing. Preserve each observed failure. Do not infer a production yield distribution from these deterministic corners. Treat haze, real curvature response and attachment, washing, and material aging as measurement-dependent.

## Reproduce

```sh
OPENBLAS_NUM_THREADS=1 python prototype.py
OPENBLAS_NUM_THREADS=1 python spacing.py
OPENBLAS_NUM_THREADS=1 python acceptance.py
OPENBLAS_NUM_THREADS=1 python corners.py
python blueprint.py
python verify.py
```

[High-minus numerical engine](../high-minus-feasibility/screen.py) · [Reference plane and previous spacing study](../design-recovery/README.md)
