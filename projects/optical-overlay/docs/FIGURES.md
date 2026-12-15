# Figure guide

Each figure links to its source tables. Compare paired results within the same study, since earlier experiments used different optical references and contrast metrics.

## Current spherical assembly

![Seated −2 D stack with a magnified detail of the modeled coupling layer](../figures/nominal-section.svg)

The carrier faces use the released spherical radii. The contact and exit faces use the [optimized radial coordinates](../experiments/contrast-optimization/radial-profile.csv). The axes have different physical scales. The center inset magnifies the 20 µm nominal axial coupling layer, and the main section ends at the 19 mm clear radius. Run `python figures/draw_nominal_section.py` from the project directory to regenerate the figure. [Engineering report](ENGINEERING.md)

## Earlier toric geometry and ray footprints

The [geometry figure](../figures/lens-geometry.png) shows the nominal stack in cross-section and maps the axial sag difference of the two exit surfaces in micrometres. Positive values mean the constrained surface sits farther toward the modeled receiver. The change is largest near the edge. The first three interfaces share the baseline geometry.

The [3D lens explorer](../visual/lens-explorer.html) displays the nominal stacks in two synchronized, rotatable models, with the carrier cropped to the patch aperture. It uses equal axis scales by default. The axial scale toggle exaggerates Z by a factor of five. Each 3D outline shows where 96 pupil rim rays and the chief ray intersect its design’s exit surface at 587.56 nm. The difference map displays the constrained-design footprint and uses the same X–Y coordinate system as the static figure. The 16 selectable paired scores come directly from the held-out table and summarize three simulated wavelengths. The case selection preserves the original viewing conditions and does not rerun the optimizer.

[Surface coefficients](../experiments/constrained-surface-design/selected_surface.csv) · [Per-case scores](../experiments/constrained-surface-design/validation.csv) · [Surface sampling and ray-trace generator](../visual/build_visuals.py)

From the project directory, run `OPENBLAS_NUM_THREADS=1 python visual/build_visuals.py` to regenerate the static figure and the offline HTML.

## Summary results

![Summary: seating baseline and constrained surface design held-out MTF scores, and R82 gap-filled, power-adjusted, and conformal cases](../figures/research-overview.svg)

The left panel compares the baseline and constrained surfaces under 16 held-out views. The right panel reports the minimum score over five assembly cases on the R82 carrier. Run `python figures/build_overview.py` from the project directory to regenerate the overview. [Held-out decision table](../experiments/constrained-surface-design/decision.csv) · [Interface data](../experiments/contact-and-assembly-tolerance/interface.csv) · [Compensation data](../experiments/contact-and-assembly-tolerance/carrier_specific_compensation.csv)

## Design and assembly

![constrained surface design scores and paired differences for 16 held-out viewing cases](../experiments/constrained-surface-design/held-out-contrast.png)

**Direction-constrained surface design.** The right panel compares each design with the baseline in the same viewing case. The dashed line marks the allowed paired loss of 0.020. Both surface designs use the same evaluation cases. [Protocol](../experiments/constrained-surface-design/Protocol.md) · [Per-case data](../experiments/constrained-surface-design/validation.csv)

![assembly tolerance study single-factor sensitivities, combined perturbations, gaps and axial MTF](../experiments/contact-and-assembly-tolerance/contact-and-assembly.png)

**Assembly sensitivity.** The panels quantify prescribed surface and mounting errors, combined signed perturbations, spherical gap geometry and axial phase-based MTF. The air-filled control omits reflection and ghosting. [Protocol](../experiments/contact-and-assembly-tolerance/Protocol.md) · [Results](../experiments/contact-and-assembly-tolerance/README.md) · [Measurement plan in Thai](../experiments/contact-and-assembly-tolerance/Measurement-Plan-TH.md)

## Higher minus powers

The [high-minus comparison](../experiments/high-minus-feasibility/high-minus-comparison.svg) shows how patch edge thickness and worst-view simulated contrast change from −2 D to −9 D sphere with the cylinder held at −1 D. Solid lines show each architecture before fitting. In the contrast panel, triangles show the fitted candidates. [Study and source tables](../experiments/high-minus-feasibility/README.md)

## Reusability and spectacle-lens comparison

The [reusable interface figure](../experiments/reusable-interface/comparison.svg) shows the contrast penalty as the exit responds less to curvature changes, and the worst paired losses against a fitted numerical reference. [Interface summary](../experiments/reusable-interface/interface_summary.csv) · [Paired reference summary](../experiments/reusable-interface/reference_summary.csv)

## Near-focus recovery and bending

The [method comparison](../experiments/design-recovery/method-comparison.svg) shows the change in fixed-receiver contrast after moving the stack and recalibrating its distance power at the pupil. It also compares the worst loss from two prescribed deformation modes. [Study and source data](../experiments/design-recovery/README.md)

## Moderate-power prototype

The [original bench cross-section](../experiments/moderate-power-prototype/bench-section.svg) records the carrier and fixture geometry from the initial −2 D placement study. Its exit coefficients precede the contrast refit shown in the current assembly above. [Blueprint](../experiments/moderate-power-prototype/Bench-Blueprint.md) · [Original surface prescription](../experiments/moderate-power-prototype/surface-prescription.csv)

## Off-axis contrast optimization

The [paired contrast figure](../experiments/contrast-optimization/contrast-comparison.svg) shows each −2 D patch’s score minus the refitted spectacle lens score for each of 12 views. The right panel gives the change in axial sag across the clear aperture. [Source data](../experiments/contrast-optimization/evaluation.csv) · [Radial profiles](../experiments/contrast-optimization/radial-profile.csv)

The [offline viewer for the current −2 D design](../visual/prototype-viewer.html) adds a cross-section and a selectable score comparison for all 12 views. Both figures use the saved evaluation and radial profiles. Run `python visual/build_prototype_viewer.py` from the project directory to regenerate the standalone HTML.

## Mounting and inspection

The [wearing geometry figure](../experiments/wearing-geometry/wearing-geometry.svg) shows near contrast as the whole optic tilts and the geometric coverage of the 38 mm patch at increasing distance gaze. The aperture comparison uses 38 and 50 mm numerical reference cuts. The [contact inspection figure](../experiments/interface-reflectometry/interface-reflectometry.svg) shows how phase changes reflected intensity at a local thin gap. [Pose and aperture data](../experiments/wearing-geometry/pose-results.csv) · [Reflectance data](../experiments/interface-reflectometry/gap-results.csv)

## Earlier studies

| Study | Figure | Evidence |
|---|---|---|
| 3D ray tracing | [3D field and reference comparisons](../experiments/three-dimensional-ray-tracing/comparison.png) | [Field sweep](../experiments/three-dimensional-ray-tracing/field_sweep.csv) |
| Rotating pupil | [Rotating-pupil comparison](../experiments/rotating-pupil/comparison.png) | [Relative wavefront](../experiments/rotating-pupil/relative_wavefront.csv) · [Aperture extension](../experiments/rotating-pupil/rear_aperture_extension.csv) |
| Mounting sensitivity | [Mounting sensitivity](../experiments/mounting-sensitivity/mount_sensitivity.png) | [Tolerance cases](../experiments/mounting-sensitivity/mounting_tolerances.csv) |
| Through-focus analysis | [Through-focus and reference dependence](../experiments/through-focus-analysis/through-focus.png) | [Focus sweeps](../experiments/through-focus-analysis/through_focus.csv) · [MTF versus frequency](../experiments/through-focus-analysis/mtf_frequency.csv) |
| Common receiver | [Common-receiver refocus and point images](../experiments/common-receiver/common-receiver.png) | [Receiver summary](../experiments/common-receiver/receiver_summary.csv) · [PSF arrays](../experiments/common-receiver/principal_psf.npz) |
| Aberration diagnostics | [Defocus, cylinder, and color-dependent shift](../experiments/aberration-diagnostics/aberration-and-color.png) | [Ablation](../experiments/aberration-diagnostics/ablation.csv) · [Overlay color](../experiments/aberration-diagnostics/dispersion.csv) · [Reference color](../experiments/aberration-diagnostics/reference_dispersion.csv) |
| Initial surface design | [Three-wavelength contrast and the failed holdout criterion](../experiments/surface-and-material-screen/surface-material-screen.png) | [Held-out results](../experiments/surface-and-material-screen/held.csv) · [Decision log](../experiments/surface-and-material-screen/decision.log) |

The [paraxial optical bench](../experiments/paraxial-design/OpticsBench.html) is an introductory Thai-language simulator for power and focus. For the photo-based alignment tool, see the [bench measurement plan](MEASUREMENT.md#alignment-tool).

The 3D ray-tracing, aperture, and mounting figures can be regenerated with `python figures/build_early_figures.py` from this project directory.
