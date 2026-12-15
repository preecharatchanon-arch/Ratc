# Engineering report

## The design question

A conventional spectacle lens sets optical power through its material, shape and position in the frame. The overlay adds a second optical part and a removable interface. Reattaching the patch can move it, change the shape of either optical face, or leave a liquid film or air gap. The engineering goal is a flexible patch that can be removed and cleaned while preserving both distance correction and contrast across gaze on a matched carrier. The public evidence currently consists of numerical models, dimensioned geometry and test protocols. See the [study map](STUDY-MAP.md) for the complete sequence and the [research index](RESEARCH.md) for spectacle design and existing wet-applied products.

## Optical architecture

![Cross-section of the dimensioned −2 D prototype and magnified coupling layer](../figures/nominal-section.svg)

| Part or datum | Current bench specification | Role |
| --- | --- | --- |
| Plano carrier | 80.000 mm front radius, 79.261 mm rear radius, 2.000 mm axial center thickness | Provides a curved, matched mounting surface while remaining plano in air in the green-line model. |
| Coupling layer | 20 µm nominal axial thickness, assumed index 1.460 at 587.56 nm | Models the seated interface. A local defect can change both transmission and refraction. |
| Corrective patch | 38 mm clear diameter, 1.050 mm axial center thickness, 2.013 mm at the rim | Provides the distance correction. The entrance follows the carrier's rear curvature. The exit has a 56.991705 mm base radius plus fourth- and sixth-order departures. |
| Pupil plane | 17.921 mm behind the patch exit vertex in the neutral model | Defines the calibrated distance correction and the receiver geometry. |
| Power | −2.000 D at the model pupil plane, approximately −2.020 D at the modeled rear vertex at 587.56 nm | Gives the same assembly's power at two specified planes. |
| Optical materials | Carrier index 1.586 with Abbe 30, patch index 1.414 with Abbe 50.4 | Sets refraction and its wavelength dependence. These are modeling inputs. |

The carrier's front vertex is the axial origin, with positive Z toward the receiver. At radius $r$ the patch exit profile is

$$
z(r)=z_0+\frac{cr^2}{1+\sqrt{1-c^2r^2}}+a_4(r/12)^4+a_6(r/12)^6,
$$

where all lengths in the equation use millimetres, $c$ is reciprocal radius, and $r$ runs to 19 mm. The current coefficients at the 12 mm normalization radius are **+0.426335 µm** for the fourth-order term and **+0.724019 µm** for the sixth-order term. These departures change the outer zones while preserving the curvature at the vertex. The data describe the patch when seated. Free-state geometry and tooling compensation depend on how the selected material actually deforms. [Lab prescription](../experiments/contrast-optimization/Engineering-Note.md) · [Radial coordinates](../experiments/contrast-optimization/radial-profile.csv) · [Fixture blueprint](../experiments/moderate-power-prototype/Bench-Blueprint.md)

## How the model evaluates an image

1. **Set the view.** The model defines object distance from the eye-rotation pivot, gaze eccentricity and azimuth, and pupil diameter. As gaze changes, the pupil plane rotates and its center moves relative to the lens.
2. **Aim and trace.** For each wavelength, iteratively aim rays through the surface intersections to the sampled pupil. Apply Snell refraction and accumulate optical path length. Check that the ray footprint remains inside the corrected aperture. A partially covered pupil may receive corrected light and carrier-only light, so those rows report coverage and leave the normal contrast score blank.
3. **Compute phase at the same receiver.** Subtract the benchmark receiver's optical-path curvature and convert the remaining path to pupil phase. Removing a common image translation isolates blur while retaining relative shifts between colors. The model can separately remove mean defocus or directional quadratic error to diagnose the source of a loss.
4. **Measure contrast.** Pupil autocorrelation gives a complex optical transfer function (OTF). Combine OTFs at 486.13, 587.56 and 656.27 nm with weights 0.25, 0.50 and 0.25 before taking the magnitude. That ordering preserves loss from wavelength-dependent image shifts. At 20 and 45 cycles per degree, take the weakest of four sampled directions and average the two values into a 0–1 score.
5. **Make a paired comparison.** Freeze the best overlay and test it on the same receiver and cases as the numerical spectacle lens. The refitted reference receives its own base-curve and surface search. Each optic retains its specified nominal position. Report the absolute scores, paired difference and geometric coverage together. [Model and fitting protocol](../experiments/contrast-optimization/Protocol.md) · [Score definition and audit](AUDIT.md#what-the-numbers-mean)

## What the experiments changed

| Investigation | What the model showed | Resulting design or test decision |
| --- | --- | --- |
| [Power, placement and rotating pupil](../experiments/rotating-pupil/README.md) | Centered power checks missed cases where oblique bundles crossed the patch boundary. Rear placement improved coverage in selected cases. | Move the pupil with gaze and track ray footprint as a separate outcome. |
| [Seating repeatability](../experiments/seating-tolerance/README.md) | Signed translation, rotation, curvature and wedge changes interacted in the earlier toric model. | Use fixture datums and image fiducials. Measure mounting repeatability before interpreting wash results. |
| [Through focus](../experiments/through-focus-analysis/README.md) · [Common receiver](../experiments/common-receiver/README.md) | The preferred refocus could change sign with the reference. A single correction that helped development cases made the worst new oblique view worse. | Score every optic at the shared setting, then sweep focus separately as a diagnostic. |
| [Aberration diagnostics](../experiments/aberration-diagnostics/README.md) · [Toric surface fitting](../experiments/constrained-surface-design/README.md) | Mean focus, astigmatism and relative color shift each contributed under selected conditions. Fitting for the minimum alone missed a directional loss in an early design. | Compare individual directions. The constrained toric study improved 13 of 16 out-of-fit cases relative to its own baseline. |
| [Carrier mismatch](../experiments/contact-and-assembly-tolerance/README.md) · [Bending models](../experiments/design-recovery/README.md) | A rigid patch on a mismatched carrier changed gap geometry and power. Motion of both patch faces with similar curvature changes preserved contrast better than equal axial displacement in the tested cases. | Keep the first carrier matched. Measure both faces and the interface in the seated state. |
| [Higher minus powers](../experiments/high-minus-feasibility/README.md) · [Reference comparison](../experiments/reusable-interface/README.md) | At −9 D sphere with −1 D cylinder, splitting power lowered the modeled patch edge from 5.46 to 2.47 mm before fitting, using a −7 D carrier. Some higher-power designs retained large near-view deficits versus the refitted numerical reference. | Use a moderate spherical prescription for the first build. Evaluate higher prescriptions as separate designs. |
| [Moderate-power placement](../experiments/moderate-power-prototype/README.md) · [Contrast optimization](../experiments/contrast-optimization/README.md) | Moving the stack recovered 330 mm centered contrast, but widened the off-axis footprint and reduced contrast in some oblique views. The 38 mm patch and new exit terms brought the final nominal pair to a worst gap of 0.00965 across 12 views omitted from the fit. | Preserve the near-focus spacing, use the revised exit face and check aperture and contrast together. |
| [Material and global tolerance](../experiments/contrast-optimization/README.md#manufacturing-inputs-that-still-matter) · [Local figure](../experiments/contrast-optimization/local-figure.md) | Sixteen narrow signed corners passed a numerical 0.030 loss screen versus the overlay's own nominal scores. The worst was 0.0292. Matching green-line power could still leave a color loss. A local 0.5 µm bump reduced one oblique score by 0.070 without changing central paraxial power. | Measure dispersion and mounted optical figure, and keep local figure separate from bulk power error. |
| [Rigid pose](../experiments/wearing-geometry/README.md) · [Thin-gap reflection](../experiments/interface-reflectometry/README.md) | Both lenses blurred at fixed focus under tilt. In one combined pose the patch also clipped earlier. At one green wavelength a 294 nm air gap matched direct contact in reflected intensity. | Use controlled pitch and gaze, keep coverage separate, and calibrate interface inspection under two wavelengths. |

The narrow corner tests used ±0.05 mm carrier radius, ±0.005 D exit power, ±0.20 µm normalized quartic coefficient and ±0.125 mm axial placement. They describe sensitivity in the specified model. A hardware tolerance needs a measured process and instrument uncertainty. The 12-view final comparison includes one earlier on-axis sentinel and 11 views new relative to the moderate-power study. The earlier toric and higher-minus numbers use their own prescriptions and references. [Final fit and verification](../experiments/contrast-optimization/Protocol.md)

## What is established and what needs measurement

| Evidence | Status |
| --- | --- |
| Nominal spherical geometry, ray paths, scored cases and reproducibility | Released. The archive replays compare archived results, separate FFT autocorrelation cross-checks the current OTF computation from the same ray inputs, and selected Optiland checks test intersections, refraction and optical path in earlier studies. |
| Physical comparison with a same-prescription spectacle lens | Pending. The current comparator is a numerical single-element lens, and the phase-based score has no direct visual-acuity conversion. |
| Seated profile and remount repeatability | Pending. The stress tests prescribe shape and pose. They give a way to connect measured changes in the mounted part to optical losses. |
| Washability, haze, scratch and coating behavior, adhesion and long-term stability | Pending. The reflectance study isolates a local film under ideal conditions. Whole-stack transmission, scatter, ghosts and wear need bench observations. |
| Coverage on arbitrary carrier shapes and strong prescriptions | Exploratory. The first physical build uses one matched plano carrier and the −2 D spherical patch. |

[Reproducibility checks](AUDIT.md) · [Measured-evidence plan](MEASUREMENT.md) · [Wash and reseat protocol](../experiments/reusable-interface/Bench-Plan.md)

## First physical comparison

Measure three optics in the same fixture with the same pupil stop and receiver. Start with a measured −2 D spectacle reference, a rigid witness with its profile recalculated for its measured material, and the flexible patch on the matched carrier. Repeat stationary and remount shots to establish the measurement floor, then record power, pupil coverage, fixed-focus and through-focus contrast, and the mounted surface or transmitted wavefront. Include opposing gaze directions and a controlled tilt sweep.

Use the rigid witness to separate design and fixture errors from problems introduced by the flexible part. Compare static, dry-reseat, and wash/dry/reseat samples at the same checkpoints. If power and pose recover but contrast fails in only one direction, inspect the relevant surface region and coupling layer. If both samples blur at the shared focus and recover through focus, measure how the required refocus changed before modifying the optical figure. [Detailed bench procedure](MEASUREMENT.md)
