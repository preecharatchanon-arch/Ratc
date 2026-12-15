# Removable Corrective Optical Overlay

Can a removable patch provide distance correction on a curved spectacle carrier and keep its optical performance after reseating? This project traces the light through both parts, compares the image with a same-prescription numerical lens, and shows which changes at the interface or in the mounted shape can defeat the correction.

**Current result.** The selected **−2.00 D spherical** bench design has a **38 mm corrected aperture** on an **80 mm front-radius plano carrier**. At nominal alignment, the largest contrast shortfall against a separately refitted numerical spectacle lens was **0.00965** on a 0–1 score across **12 views excluded from the final fit**. Both optics had full modeled pupil coverage in those views. Fabrication and physical comparison remain pending. [Paired results](experiments/contrast-optimization/refined-comparison.csv)

[Engineering report](docs/ENGINEERING.md) · [Lab handoff and optical prescription](experiments/contrast-optimization/Engineering-Note.md) · [Physical measurement plan](docs/MEASUREMENT.md) · [Study map](docs/STUDY-MAP.md)

## The current optical stack

![Nominal seated cross-section of the plano carrier and optimized patch, with a magnified inset for the 20 micrometre coupling layer](figures/nominal-section.svg)

The corrective patch sits behind the carrier. The model uses a filled **20 µm axial coupling layer** and a seated patch **1.050 mm thick at the center** and **2.013 mm at the rim**. Two aspheric terms on the patch face toward the pupil improved 21° distance contrast from **0.341 to 0.405** while holding the 330 mm centered score near **0.67**. The cross-section uses separate axial and transverse scales. [Surface coordinates](experiments/contrast-optimization/radial-profile.csv) · [Optimization results](experiments/contrast-optimization/README.md)

## Where the design loses performance

| Simulated stress | What happened | What the bench will measure |
| --- | --- | --- |
| 9° pitch at 350 mm | Overlay contrast fell from **0.678 to 0.395**. The modeled reference also fell from **0.681 to 0.425**. | Absolute contrast and the paired gap, at a common focus and through focus. [Pose sweep](experiments/wearing-geometry/README.md) |
| Combined pose at 33° distance gaze | **39.5%** of the overlay's sampled 5 mm pupil stayed within the corrected zone, versus **98.1%** for the numerical reference with the same 38 mm aperture. | The corrected pupil footprint, separately from image contrast. [Aperture sweep](experiments/wearing-geometry/README.md) |
| A local 0.5 µm bump on the exit face | At one 25° view the score fell from **0.341 to 0.271** while paraxial central power remained unchanged. | The mounted surface or transmitted wavefront and contrast in opposing gaze directions. [Local shape screen](experiments/contrast-optimization/local-figure.md) |
| A modeled 294 nm air gap | Reflection matched direct contact at 587.56 nm. At 486.13 nm the same gap reflected **6.19%**, versus **0.329%** for direct contact. | Spectral inspection with a known-gap witness, before and after drying. [Interface calculation](experiments/interface-reflectometry/README.md) |

## Results, viewers and verification

| Start here | What it contains |
| --- | --- |
| [Engineering report](docs/ENGINEERING.md) | The optical stack, forward model, design decisions, limits and first physical experiment. |
| [Study map](docs/STUDY-MAP.md) · [Evidence ledger](docs/EVIDENCE.md) | The full experiment sequence from paraxial power through −5/−9 D feasibility, assembly stress tests and contact inspection. |
| [Figure guide](docs/FIGURES.md) · [Current −2 D viewer](visual/prototype-viewer.html) | The current paired scores and patch section. The [separate 3D explorer](visual/lens-explorer.html) shows the earlier toric design. Download the HTML and open it locally. |
| [Audit](docs/AUDIT.md) · [Original experiment packages](archives/) · [Research sources](docs/RESEARCH.md) | Numerical replays, provenance, score definitions and literature. |

From this directory use Python 3.12 with the pinned dependencies to verify file hashes, local links and archive correspondence. To replay numerical results, follow the commands in each study or the [audit](docs/AUDIT.md).

```sh
python -m pip install -r requirements.txt
python tools/verify_archive.py
```
