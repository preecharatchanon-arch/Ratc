# Removable Corrective Optical Overlay

Can a removable lens approach the image quality of a conventional spectacle lens while seating repeatably on a compatible carrier? This project models the optical stack and identifies what a physical comparison needs to establish.

**Current milestone · −2 D bench design, computational evidence.** The reference uses a +0.85 D carrier and a 44.5 mm corrected zone. The latest study models a perimeter-mounted alternative that holds a 0.25 mm air gap across the optical opening. That geometry retained the wet reference’s modeled contrast in the three paired views tested. The gap introduced additional reflection and lowered calculated direct transmission. Retainer loading, reseating, cleaning and real image quality remain physical test requirements.

[Latest study and data](experiments/dry-gap-bench/README.md) · [Physical measurement plan](docs/MEASUREMENT.md) · [Study map](docs/STUDY-MAP.md)

![Modeled axial near contrast through focus for the 44.5 mm assemblies and numerical spectacle lens, alongside two-bounce ghost energy ranges across three distance views.](figures/dry-gap-bench.svg)

## What the model establishes

| Engineering question | Result |
| --- | --- |
| Can the wet optic be reused with an air gap? | Moving the unchanged patch into the dry position changed green back-vertex power by about **−0.00031 D**. The power-matched comparison makes a small curvature adjustment. The simulated patch is about **1.05 mm** thick at the center and **2.96 mm** at the rim in both versions. |
| What happens at fixed focus? | At the 350 mm axial near view the dry assembly scored **0.451**, the wet assembly **0.454**, and the numerical spectacle **0.680**. With a focus sweep their respective peaks reached **0.719**, **0.719** and **0.720**. [All three paired views](experiments/dry-gap-bench/data/registered-contrast.csv) |
| What does the air gap cost? | Calculated direct green transmission fell from **91.9% to 84.8%** at normal incidence for uncoated surfaces. Modeled pupil-admitted two-bounce energy was **0.822–0.831%** of primary energy in the uncoated dry stack. Both facing surfaces would need reflection control to clear the tested exploratory screen. [Reflection assumptions and results](experiments/dry-gap-bench/README.md#reflection-cost) |
| Does the concept transfer to stronger powers? | A separate wet model used one patch with two purpose-designed carriers and reached **−3.000 D** and **−5.008 D**. In a tilted −5 D view its peak contrast was **0.032** against **0.298** for the matched numerical spectacle, with full modeled pupil coverage. [Power split and limits](experiments/dry-gap-bench/README.md#transfer-to-stronger-prescriptions) |

These simulations support an instrumented bench comparison. Optical performance after remounting and washing, adhesion, commercial comparisons and suitability for wear remain unverified.

## Project guide

| Resource | Contents |
| --- | --- |
| [Latest study](experiments/dry-gap-bench/README.md) | Matched controls, contrast and reflection data, power transfer, and the first dry-vs-wet bench comparison. |
| [Study map](docs/STUDY-MAP.md) · [Evidence ledger](docs/EVIDENCE.md) | Development from ray tracing and pupil geometry through contact, mounting and higher-power design. |
| [Earlier 38 mm study](experiments/contrast-optimization/README.md) · [Engineering report](docs/ENGINEERING.md) | Original −2 D spherical design on a plano carrier, with its own paired views and archived geometry. |
| [38 mm viewer](visual/prototype-viewer.html) · [Toric 3D explorer](visual/lens-explorer.html) | Earlier designs shown in standalone HTML. Download the files and open them locally. |
| [Audit](docs/AUDIT.md) · [Original experiment packages](archives/) · [Research sources](docs/RESEARCH.md) | Replay instructions for the earlier studies, provenance and literature. |

Run the archive verifier from this directory to check file hashes, documentation links and archived evidence correspondence. The [latest study](experiments/dry-gap-bench/README.md#data-and-reproducibility) has separate instructions for rebuilding the summary figure from its CSVs.

```sh
python tools/verify_archive.py
```
