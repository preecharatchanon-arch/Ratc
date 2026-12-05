# Figure guide

The figures cover numerical work on a removable corrective patch. Each caption identifies the result, its comparator and the data behind it. Values from different phases of the project should be compared only where the optical reference and score definitions match.

## Start here

![Summary: seating baseline and constrained surface design held-out MTF scores, and R82 gap-filled, power-adjusted, and conformal cases](../figures/research-overview.svg)

The left panel uses the same 16 held-out viewing cases for seating baseline and constrained surface design. The right panel shows the minimum across five separate assembly tolerance study viewing cases on the R82 carrier. Rebuild the figure with `python figures/build_overview.py` from the repository root. [constrained surface design decision data](../experiments/constrained-surface-design/decision.csv) · [assembly tolerance study interface data](../experiments/contact-and-assembly-tolerance/interface.csv) · [assembly tolerance study compensation data](../experiments/contact-and-assembly-tolerance/carrier_specific_compensation.csv)

## Design and assembly

![constrained surface design scores and paired differences for 16 held-out viewing cases](../experiments/constrained-surface-design/held-out-contrast.png)

**Direction-constrained surface design.** The right panel compares each design with seating baseline in the same viewing case. The dashed line bounds tolerable paired loss for this numerical screen. Both surface designs use the same evaluation cases. [Protocol](../experiments/constrained-surface-design/Protocol.md) · [Per-case data](../experiments/constrained-surface-design/validation.csv)

![assembly tolerance study single-factor sensitivities, combined perturbations, gaps and axial MTF](../experiments/contact-and-assembly-tolerance/contact-and-assembly.png)

**Assembly sensitivity.** The panels quantify prescribed surface and mounting errors, combined signed perturbations, spherical gap geometry and axial phase-based MTF. The air-filled control omits reflection and ghosting. [Protocol](../experiments/contact-and-assembly-tolerance/Protocol.md) · [Results](../experiments/contact-and-assembly-tolerance/README.md) · [Measurement plan in Thai](../experiments/contact-and-assembly-tolerance/Measurement-Plan-TH.md)

## Earlier studies

| Study | Figure | Evidence |
|---|---|---|
| 3D ray tracing | [3D field and reference comparisons](../experiments/three-dimensional-ray-tracing/comparison.png) | [Field sweep](../experiments/three-dimensional-ray-tracing/field_sweep.csv) |
| rotating-pupil study | [Rotating-pupil comparison](../experiments/rotating-pupil/comparison.png) | [Relative wavefront](../experiments/rotating-pupil/relative_wavefront.csv) · [Aperture extension](../experiments/rotating-pupil/rear_aperture_extension.csv) |
| mounting sensitivity study | [Mounting sensitivity](../experiments/mounting-sensitivity/mount_sensitivity.png) | [Tolerance cases](../experiments/mounting-sensitivity/mounting_tolerances.csv) |
| through-focus study | [Through-focus and reference dependence](../experiments/through-focus-analysis/through-focus.png) | [Focus sweeps](../experiments/through-focus-analysis/through_focus.csv) · [MTF versus frequency](../experiments/through-focus-analysis/mtf_frequency.csv) |
| common-receiver study | [Common-receiver refocus and point images](../experiments/common-receiver/common-receiver.png) | [Receiver summary](../experiments/common-receiver/receiver_summary.csv) · [PSF arrays](../experiments/common-receiver/principal_psf.npz) |
| aberration study | [Defocus, cylinder, and color-dependent shift](../experiments/aberration-diagnostics/aberration-and-color.png) | [Ablation](../experiments/aberration-diagnostics/ablation.csv) · [Overlay color](../experiments/aberration-diagnostics/dispersion.csv) · [Reference color](../experiments/aberration-diagnostics/reference_dispersion.csv) |
| initial surface design | [Broadband surface design and the failed holdout gate](../experiments/surface-and-material-screen/surface-material-screen.png) | [Held-out results](../experiments/surface-and-material-screen/held.csv) · [Decision log](../experiments/surface-and-material-screen/decision.log) |

The paraxial and seating experiments also include interactive offline pages. [paraxial design optical bench](../experiments/paraxial-design/OpticsBench.html) · [seating baseline alignment bench](../experiments/seating-tolerance/AlignmentBench.html)

The 3D ray-tracing, aperture, and mounting figures can be regenerated with `python figures/build_early_figures.py` from this project directory.
