# Removable Corrective Optical Overlay

**Computational optics study · Research record through 5 December 2026**

Can a removable overlay on a curved spectacle carrier preserve image contrast across viewing directions? This project models a refractive patch and its contact layer, tests where contrast is lost, and checks whether changes to the optical surface recover it.

![Simulated contrast on held-out viewing cases and sensitivity to a filled contact gap](figures/research-overview.svg)

[Figure guide](docs/FIGURES.md) · [Evidence ledger](docs/EVIDENCE.md) · [Reproducibility audit](docs/AUDIT.md) · [Research sources](docs/RESEARCH.md) · [แผนวัดภาษาไทย](experiments/contact-and-assembly-tolerance/Measurement-Plan-TH.md)

## Findings

| Question | Result in the model | Evidence |
|---|---|---|
| Can a surface change improve the weakest views? | For −2 D sphere and −1 D cylinder, the minimum contrast score rose from **0.108 to 0.230** across 16 held-out viewing conditions, while the median rose from **0.362 to 0.396**. The largest paired drop was **0.012**. | [Held-out results](experiments/constrained-surface-design/validation.csv) |
| Does a curvature mismatch matter when the gap is filled? | On the modeled R82 carrier, an index-1.46 filled gap shifted central X-meridian power by **−0.144 D** relative to nominal. Matching the corrective power to that carrier raised the five-condition minimum score from **0.061 to 0.276**. | [Interface results](experiments/contact-and-assembly-tolerance/interface.csv) · [Compensation](experiments/contact-and-assembly-tolerance/carrier_specific_compensation.csv) |
| What has been checked? | The audit replayed **768** seating scenarios, **48** held-out scores, and **20** interface scores. Optiland cross-checked **52** ray paths using the same sag and material assumptions. | [Audit and run commands](docs/AUDIT.md) · [Ray cross-check](experiments/constrained-surface-design/optiland_crosscheck.csv) |

The reported score summarizes the simulated modulation transfer function (MTF) at 20 and 45 cycles per degree using three discrete wavelengths. Physical performance, wash durability, and comparison to a real same-prescription lens remain to be measured. [Metric definition and limits](docs/AUDIT.md#what-the-numbers-mean)

## Experiments

| Study | Material |
|---|---|
| Paraxial lens design | [Offline optical bench](experiments/paraxial-design/OpticsBench.html) |
| Three-dimensional ray tracing | [Field sweep and synthetic comparator](experiments/three-dimensional-ray-tracing/README.md) |
| Rotating pupil and aperture | [Viewing direction, distance, and coverage](experiments/rotating-pupil/README.md) |
| Mounting sensitivity | [Mounting perturbations and registration fixture](experiments/mounting-sensitivity/README.md) |
| Seating tolerance | [Signed perturbations and offline alignment bench](experiments/seating-tolerance/README.md) |
| Through-focus analysis | [Focus sweeps and dependence on the comparator](experiments/through-focus-analysis/README.md) |
| Common receiver | [Comparison under one receiver specification](experiments/common-receiver/README.md) |
| Aberration diagnostics | [Defocus, meridional power, and lateral color](experiments/aberration-diagnostics/README.md) |
| Initial surface and material screen | [Candidate surfaces and failed holdout criterion](experiments/surface-and-material-screen/README.md) |
| Constrained surface design | [Directional constraints and held-out comparison](experiments/constrained-surface-design/README.md) |
| Contact and assembly tolerance | [Contact-gap models and interacting perturbations](experiments/contact-and-assembly-tolerance/README.md) |

## Reproduce

From this project directory, use Python 3.12 and install the pinned [requirements](requirements.txt). Historical commands may overwrite their own result tables, so run those commands in a working copy if you need the frozen outputs.

```bash
python -m pip install -r requirements.txt
python tools/verify_archive.py
OPENBLAS_NUM_THREADS=1 python tools/replay.py held-out
OPENBLAS_NUM_THREADS=1 python tools/replay.py assembly
python figures/build_overview.py
```

[Original experiment packages](archives/) preserve the original filenames and bytes for provenance. Raw data and code retain the identifiers needed to trace or replay saved results. The visible project organization follows the research questions. The [file manifest](MANIFEST.sha256) records the GitHub edition.
