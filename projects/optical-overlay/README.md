# Removable Corrective Optical Overlay

A computational optics study of a removable refractive patch on a curved spectacle carrier. The central question is how much image contrast the patch can preserve when the eye looks away from the optical center and when the patch and carrier differ in curvature. The main design comparison uses −2.00 D sphere and −1.00 D cylinder on a 38 mm rear-mounted patch.

![Two simulated results: held-out contrast gains and the effect of compensating a filled contact gap](figures/research-overview.svg)

*The panels use separate test sets. The left compares two surface designs on the same 16 viewing conditions. The right compares three modeled assemblies on the same five viewing conditions for an 82 mm carrier front radius.* [Figure guide and source tables](docs/FIGURES.md)

## What changed the design

The first surface optimization raised the minimum contrast score from **0.108 to 0.207** on its 12-case evaluation set, but one direction lost **0.046**. That exceeded the limit of 0.020 set for the study. The next design included a score floor for each direction during optimization. On **16 new viewing conditions excluded from that fit**, the constrained design raised the minimum from **0.108 to 0.230** and the median from **0.362 to 0.396**. It improved 13 of the 16 cases, and the largest decrease was 0.012. [Initial design](experiments/surface-and-material-screen/README.md) · [Constrained design and held-out results](experiments/constrained-surface-design/README.md)

The mounting study found a separate problem. On a carrier with an 82 mm front radius, a rigid patch shaped for an 80 mm carrier leaves an uneven gap. Fully filling that gap with a simulated material of refractive index 1.46 shifted modeled central power by **−0.144 D** in the X meridian. Retuning the patch’s exit curvature for that carrier increased the five-case minimum score from **0.061 to 0.276**. Whether a real removable patch bends to follow the carrier or retains a gap is an open measurement question. [Contact models and compensation results](experiments/contact-and-assembly-tolerance/README.md)

## How to read the evidence

The contrast score summarizes the **simulated modulation transfer function (MTF)** at 20 and 45 cycles per degree over three discrete wavelengths. The model traces light through prescribed surfaces into an idealized receiver. It separates contrast, lateral color and aperture coverage. Optiland cross-checked selected ray paths under shared geometry and material assumptions. The code replay checked the numerical results separately. [Metric definition, audit and run logs](docs/AUDIT.md)

The project contains computational results and a bench measurement plan. Physical contrast against a same-prescription custom lens, repeatability after reseating, and wash durability remain unmeasured. [Bench measurement plan](docs/MEASUREMENT.md)

## Research record

- **Model setup and alignment.** [Paraxial bench](experiments/paraxial-design/OpticsBench.html), [3D ray tracing](experiments/three-dimensional-ray-tracing/README.md), [rotating pupil](experiments/rotating-pupil/README.md), [mounting sensitivity](experiments/mounting-sensitivity/README.md), and [seating tolerance](experiments/seating-tolerance/README.md).
- **What caused blur.** [Through-focus analysis](experiments/through-focus-analysis/README.md), [common-receiver comparison](experiments/common-receiver/README.md), and [aberration and lateral-color tests](experiments/aberration-diagnostics/README.md).
- **Design decisions.** [Surface and material screening](experiments/surface-and-material-screen/README.md), [direction-constrained surface design](experiments/constrained-surface-design/README.md), and [contact and assembly tolerance](experiments/contact-and-assembly-tolerance/README.md).

[Evidence ledger](docs/EVIDENCE.md) · [Figures and underlying data](docs/FIGURES.md) · [Research sources](docs/RESEARCH.md)

## Reproduce

Run these commands from this project directory with Python 3.12. The replay commands read the frozen results without overwriting them.

```bash
python -m pip install -r requirements.txt
python tools/verify_archive.py
OPENBLAS_NUM_THREADS=1 python tools/replay.py held-out
```

The audit also gives commands for replaying seating and assembly experiments. The [original packages](archives/) and [file manifest](MANIFEST.sha256) preserve the research record. The public pages use study names. Internal identifiers retained in saved files link results to their original inputs.
