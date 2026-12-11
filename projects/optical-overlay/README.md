# Removable Corrective Optical Overlay

A computational optics study of a removable corrective patch that sits behind a curved spectacle carrier. The current bench candidate is a **−2.00 D spherical design** with a **38 mm clear aperture** on a matched **80 mm plano carrier**. The patch is **1.050 mm thick on axis** and **2.013 mm at the rim**. The project has a dimensioned optical design and simulated results. A physical prototype and wash testing are pending.

[Lab handoff](experiments/contrast-optimization/Engineering-Note.md) · [Surface coordinates](experiments/contrast-optimization/radial-profile.csv) · [Results and code](experiments/contrast-optimization/README.md) · [Offline viewer](visual/prototype-viewer.html) · [Study map](docs/STUDY-MAP.md)

## Current optical design

![Paired simulated contrast differences before and after optimization, alongside the exit surface sag change](experiments/contrast-optimization/contrast-comparison.svg)

Refitting two shape coefficients on the patch’s exit surface improved its simulated distance contrast at **21° gaze from 0.341 to 0.405**. The centered score at 330 mm held near 0.67. Across 12 views excluded from this round’s fit, the optimized patch’s largest contrast shortfall was **0.00965** against a numerical spectacle lens refitted with the same optimization method. All 12 views retained full aperture coverage. The score summarizes contrast at two spatial frequencies across three wavelengths. [Paired results](experiments/contrast-optimization/refined-comparison.csv) · [Score definition and limitations](docs/AUDIT.md#what-the-numbers-mean)

The [offline viewer](visual/prototype-viewer.html) shows the current patch section and all 12 paired scores. On GitHub, select **Download raw file** and open the saved HTML in a browser. The figure above works directly on GitHub.

## Failure modes outside the nominal setup

- **Mounting and gaze.** At a 350 mm viewing distance, 9° of model pitch reduced straight-ahead contrast from 0.678 to 0.395. The refitted lens also lost contrast. In a separate combined pose, only 39.5% of the sampled 5 mm pupil still passed through the patch at 33° horizontal distance gaze. [Pose sweep and figure](experiments/wearing-geometry/README.md)
- **False clean contact.** A modeled 294 nm air gap reflects the same fraction as direct contact at 587.56 nm. At 486.13 nm the same gap reflects 6.19% instead of 0.329%. This makes a second inspection wavelength and a known-gap control important before interpreting wet and dry images. [Thin-gap calculations and figure](experiments/interface-reflectometry/README.md)

## First physical comparison

Compare a material-specific rigid optical sample and the flexible patch with a measured spherical spectacle lens of the same nominal correction. Use the same receiver and pupil stop for each sample. Measure centered and off-axis contrast at reference focus and through focus. Repeat after dry reseating before adding wash cycles. [Bench measurement plan](docs/MEASUREMENT.md)

The model gives a reason to measure away from the center. A prescribed 0.5 µm exit-surface bump reduced the modeled 25° contrast score from 0.341 to 0.271 while leaving central power and straight-ahead contrast unchanged for that case. Its effect depends on the bump’s shape and location. Physical surface figure, scatter, seating repeatability and wash durability remain unmeasured. [Local deformation test](experiments/contrast-optimization/local-figure.md)

## Research record

| Study | What it adds |
|---|---|
| [Earlier toric design](experiments/constrained-surface-design/README.md) | A −2 D sphere / −1 D cylinder design with 16 held-out viewing conditions. The [offline 3D explorer](visual/lens-explorer.html) visualizes this earlier model and its ray footprints. Download the HTML from GitHub and open it locally. |
| [Contact and assembly tolerance](experiments/contact-and-assembly-tolerance/README.md) | Filled-gap, conformal and carrier-specific correction scenarios. |
| [Higher minus powers](experiments/high-minus-feasibility/README.md) | Separate −5 D and −9 D feasibility studies. |
| [Reusable interface](experiments/reusable-interface/README.md) · [Design recovery](experiments/design-recovery/README.md) | Prescribed bending, contact sensitivity and near-focus experiments that informed the bench design. |
| [Study map](docs/STUDY-MAP.md) · [Figure guide](docs/FIGURES.md) · [Evidence ledger](docs/EVIDENCE.md) | Full sequence, figures and underlying data. |

## Reproduce

From this project directory, use Python 3.12 and the pinned dependencies. The archive check verifies the file manifest, local links and original ZIP archives.

```sh
python -m pip install -r requirements.txt
python tools/verify_archive.py
```

The [current experiment](experiments/contrast-optimization/README.md#reproduce) gives commands for validation, tolerance tests and figure generation. The [reproducibility audit](docs/AUDIT.md) covers the earlier read-only replays and selected Optiland checks. [Research sources](docs/RESEARCH.md) · [Original experiment packages](archives/)
