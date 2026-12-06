# Removable Corrective Optical Overlay

Can a removable prescription patch keep an image sharp when the wearer looks through it at an angle? This computational study compares two designs for a 38 mm patch on the back of a curved spectacle carrier, using −2.00 D sphere and −1.00 D cylinder. It then tests how sensitive the refined design is to changes in the carrier and contact layer.

[3D lens explorer](visual/lens-explorer.html) · [Study map](docs/STUDY-MAP.md) · [Evidence and reproduction](docs/AUDIT.md)

![Cross-section of the carrier, contact layer and patch alongside a map of the exit-surface change with two traced ray footprints](figures/lens-geometry.png)

The same carrier, 20 µm nominal contact layer, and patch entrance appear in both models. The largest sampled change on the exit surface is **14.26 µm** across the 38 mm aperture. The outlines mark where light for two held-out views crosses that surface. Those views show the largest gain and loss in the saved contrast scores. [Figure guide](docs/FIGURES.md)

To rotate the two stacks side by side, open the [3D lens explorer](visual/lens-explorer.html) on GitHub, choose **Download raw file**, and open the saved HTML in a browser. Select any of the 16 held-out conditions to compare where the rays cross each exit surface and how the scores change.

## First bench prototype

The [moderate-power blueprint](experiments/moderate-power-prototype/Bench-Blueprint.md) specifies a spherical −2 D bench specimen with a 38 mm removable patch and matched plano carrier. It includes the optical surface tables, lens-to-pupil spacing and a comparison plan for a rigid optical witness and flexible sample. The simulation recovered centered near contrast, with off-axis performance and physical reusability remaining open. [Prototype selection and checks](experiments/moderate-power-prototype/README.md)

The [optimized exit profile](experiments/contrast-optimization/Engineering-Note.md) is the next bench surface to test on that carrier. In simulation it reduced the worst gap to the refitted spectacle reference to 0.013 across 12 views excluded from this round's fit. [Off-axis comparison and stress results](experiments/contrast-optimization/README.md)

## What changed the design

The first surface optimization raised the minimum contrast score from **0.108 to 0.207** on its 12-case evaluation set, but one direction lost **0.046**. That exceeded the limit of 0.020 set for the study. The next design included a score floor for each direction during optimization. On **16 viewing conditions excluded from that fit**, the constrained design raised the minimum from **0.108 to 0.230** and the median from **0.362 to 0.396**. It improved 13 of the 16 cases, and the largest decrease was 0.012. [Initial design](experiments/surface-and-material-screen/README.md) · [Constrained design and held-out results](experiments/constrained-surface-design/README.md)

The mounting study found a separate problem. On a carrier with an 82 mm front radius, a rigid patch shaped for an 80 mm carrier leaves an uneven gap. Fully filling that gap with a simulated material of refractive index 1.46 shifted modeled central power by **−0.144 D** in the X meridian. Retuning the patch’s exit curvature for that carrier increased the five-case minimum score from **0.061 to 0.276**. Whether a real removable patch bends to follow the carrier or retains a gap is an open measurement question. [Contact models and compensation results](experiments/contact-and-assembly-tolerance/README.md)

## Scaling to stronger prescriptions

A separate [high-minus feasibility study](experiments/high-minus-feasibility/README.md) extends the rotating-pupil model to −5 D and −9 D sphere, each with −1 D cylinder. At −9 D, a thinner patch is possible by putting most of the power into a matched carrier. The study reports the trade between thickness and nominal contrast, plus the loss under a rigid mounting mismatch.

## Reusability and comparison with a spectacle lens

The [reusable interface study](experiments/reusable-interface/README.md) traces a fixed prescription as a patch is reseated on different modeled carriers. It compares bending both faces with bending just the contact face. It also tests the two overlay architectures against a separately fitted single-element spectacle-lens model. The [wash and reseat plan](experiments/reusable-interface/Bench-Plan.md) defines how to isolate handling, cleaning and measurement drift in physical samples.

The [design recovery study](experiments/design-recovery/README.md) separates finite-distance focus error from wider-field aberrations. It tests vertex spacing with recalibration and shows that a second bending model can preserve central power while losing off-axis contrast. The carrier-window sweep gives the first numerical matching targets for the bench comparison.

## How to read the evidence

The contrast score summarizes the **simulated modulation transfer function (MTF)**, which describes how much contrast an optical system preserves for details of a given size. The score uses 20 and 45 cycles per degree and three discrete wavelengths. The model traces light through prescribed surfaces into an idealized receiver. It separates contrast, lateral color and aperture coverage. Optiland cross-checked selected ray paths under shared geometry and material assumptions. The code replay checked the numerical results separately. [Metric definition, audit and run logs](docs/AUDIT.md)

The project contains computational results and a bench measurement plan. Physical contrast against a same-prescription custom lens, repeatability after reseating, and wash durability remain unmeasured. [Bench measurement plan](docs/MEASUREMENT.md)

## Research record

| Start here | What you’ll find |
|---|---|
| [Study map](docs/STUDY-MAP.md) | How the question changed from early ray tracing to surface optimization and contact tolerance. |
| [Figures and source tables](docs/FIGURES.md) | Geometry, optical comparisons and the data behind each figure. |
| [Bench measurement plan](docs/MEASUREMENT.md) | A same-prescription comparison, reseating controls and the camera alignment tool. |
| [Evidence ledger](docs/EVIDENCE.md) · [Research sources](docs/RESEARCH.md) | The original calculations, assumptions and references. |

## Reproduce

Run these commands from this project directory with Python 3.12. The replay commands read the frozen results without overwriting them.

```bash
python -m pip install -r requirements.txt
python tools/verify_archive.py
OPENBLAS_NUM_THREADS=1 python tools/replay.py held-out
```

The [audit](docs/AUDIT.md) also gives commands for replaying seating and assembly experiments and describes the optional Optiland checks. The [original packages](archives/) and [file manifest](MANIFEST.sha256) preserve the research record. The study names map to the identifiers preserved in the original run files.
