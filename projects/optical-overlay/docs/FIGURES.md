# Figure guide

Each figure links to its source tables. Compare paired results within the same study, since earlier experiments used different optical references and contrast metrics.

## Start here

![Summary: seating baseline and constrained surface design held-out MTF scores, and R82 gap-filled, power-adjusted, and conformal cases](../figures/research-overview.svg)

The left panel compares the baseline and constrained surfaces under 16 held-out views. The right panel reports the minimum score over five assembly cases on the R82 carrier. Run `python figures/build_overview.py` from the project directory to regenerate the overview. [Held-out decision table](../experiments/constrained-surface-design/decision.csv) · [Interface data](../experiments/contact-and-assembly-tolerance/interface.csv) · [Compensation data](../experiments/contact-and-assembly-tolerance/carrier_specific_compensation.csv)

## Design and assembly

![constrained surface design scores and paired differences for 16 held-out viewing cases](../experiments/constrained-surface-design/held-out-contrast.png)

**Direction-constrained surface design.** The right panel compares each design with the baseline in the same viewing case. The dashed line marks the allowed paired loss of 0.020. Both surface designs use the same evaluation cases. [Protocol](../experiments/constrained-surface-design/Protocol.md) · [Per-case data](../experiments/constrained-surface-design/validation.csv)

![assembly tolerance study single-factor sensitivities, combined perturbations, gaps and axial MTF](../experiments/contact-and-assembly-tolerance/contact-and-assembly.png)

**Assembly sensitivity.** The panels quantify prescribed surface and mounting errors, combined signed perturbations, spherical gap geometry and axial phase-based MTF. The air-filled control omits reflection and ghosting. [Protocol](../experiments/contact-and-assembly-tolerance/Protocol.md) · [Results](../experiments/contact-and-assembly-tolerance/README.md) · [Measurement plan in Thai](../experiments/contact-and-assembly-tolerance/Measurement-Plan-TH.md)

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

The paraxial and seating experiments also include interactive offline pages. [Paraxial optical bench](../experiments/paraxial-design/OpticsBench.html) · [Alignment bench](../experiments/seating-tolerance/AlignmentBench.html)

The 3D ray-tracing, aperture, and mounting figures can be regenerated with `python figures/build_early_figures.py` from this project directory.
