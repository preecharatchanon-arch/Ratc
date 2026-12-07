# Reproducibility and evidence audit

This is a computational design study. The archive contains model inputs, code, outputs, logs, and related literature. Physical measurements remain pending.

## Audit results

| Check | Scope | Result |
|---|---|---|
| Original archive consistency | Every member of the ten original experiment ZIP files | All 175 members passed ZIP integrity checks. All 72 archived CSV, NPZ and log members also matched a published study file byte for byte, including files renamed for the public release. |
| Seating screen replay | 768 signed perturbation cases | The regenerated CSV matched the archived CSV byte for byte. |
| Held-out surface-design replay | Baseline, initial design and constrained design on the same 16 recorded viewing conditions at 97 grid points per pupil axis | All 48 three-line MTF scores matched the frozen CSV at the stored numerical precision in this environment. The constrained design improved 13/16 cases against the baseline. Its worst paired change was −0.01194. All 16 cases had full modeled aperture coverage. The replay loads the selected coefficients and curvatures directly from the released design table. |
| R82 interface replay | Three gap models and the power-adjusted case, each scored in the same five conditions | All 20 contrast scores matched the archived numbers in this environment. The reported −0.144 D is a computed back-vertex power shift in the X meridian relative to the R80 nominal design. |
| Combined assembly perturbation replay | All 32 signed scenarios × four test conditions at 97 grid points per axis | Reducing all input amplitudes to 40% gave 16/16 passes at the 0.020 score-loss rule (worst loss 0.01687). Targeting only two power modes gave 12/16 (worst loss 0.02504). The archived table refined a subset of scenarios after a 65-point sweep. This audit uses the finer grid throughout and compares the 12 rows already archived at that resolution. |

The run summaries are available for [seating baseline](audit/seating-replay.json), [constrained surface design](audit/held-out-replay.json), and [assembly tolerance study](audit/assembly-replay.json). The retained scripts read the historical results without changing them. The replays use the archived algorithms and parameters inside the pinned Python environment. They test computational repeatability. The diffraction calculation and the physical assembly remain outside this replay’s independent validation.

## What the numbers mean

The constrained design and assembly studies use refractive rays to compute geometric optical paths in an idealized rotating pupil, then use phase-based pupil autocorrelation to compute an optical transfer function (OTF). The receiver focus is locked for the reported main tests. The score uses wavelengths 486.13, 587.56 and 656.27 nm, with weights 0.25, 0.50 and 0.25. At each of 20 and 45 cycles per degree at the pupil, it sums the **complex** OTFs before computing magnitude. This preserves the loss of contrast due to wavelength-dependent image shifts. It takes the minimum across four sampled orientations at each frequency and averages the two minima.

- The score ranges from 0 to 1. A change of 0.02 is an absolute model-score change, with no direct conversion to perceived sharpness or a clinical acuity threshold.
- Viewing distances in the later screens are measured from the **modeled rotation pivot**. An R82 carrier has an 82 mm **front** radius. These reference choices affect the interpretation of power and field results.
- The constrained design's 16 "held-out" conditions are exact numerical tuples omitted from its final design set. The designer used earlier rounds to choose which conditions to study. The archive documents the fit and evaluation lists. These are simulated out-of-fit scenarios, with no population sampling or clinical preregistration implied.
- For the central case, the modeled prescription is −2 D sphere / −1 D cylinder with two central meridional powers of −2 and −3 D. The carrier and coupling indices and their dispersion are model assumptions. Three discrete lines with assigned weights approximate a spectrum. There is no measured source spectrum, coating transmission, pupil apodization, or accommodation response in the quoted scores.
- Optiland checked 52 selected ray paths for the constrained surface design geometry (four conditions, 13 rays each) using the same sag and refractive-index assumptions. This tests ray intersections, refraction and optical path. The project computes the diffraction score separately. The comparison does not establish the physical accuracy implied by the small numerical residuals.
- The assembly study's filled-gap and fully conformal cases are prescribed geometries. The calculation includes the optical effects of shape and refractive indices under those assumptions. Reflection losses, ghosts, bubbles, scatter, contact mechanics and material durability are outside that comparison. The explored corner counts are scenario counts, with no probability of manufacture or reuse inferred.
- Geometric spot sizes, comparator-relative phase scores and three-line MTF scores use different definitions. The overview figure therefore uses separate panels for held-out and assembly outcomes with separate case sets.

## Files a reviewer can inspect

| Claim or check | Inputs and evidence |
|---|---|
| Constrained design and held-out comparison | [Protocol](../experiments/constrained-surface-design/Protocol.md) · [Frozen design](../experiments/constrained-surface-design/selected_surface.csv) · [Per-case results](../experiments/constrained-surface-design/validation.csv) · [Ray cross-check](../experiments/constrained-surface-design/optiland_crosscheck.csv) |
| Assembly sensitivity, material assumptions and R82 comparison | [Protocol](../experiments/contact-and-assembly-tolerance/Protocol.md) · [Interface data](../experiments/contact-and-assembly-tolerance/interface.csv) · [Compensation data](../experiments/contact-and-assembly-tolerance/carrier_specific_compensation.csv) · [Combined signed inputs](../experiments/contact-and-assembly-tolerance/revised_joint_settings.csv) |
| Remaining physical questions | [No-print measurement plan](../experiments/contact-and-assembly-tolerance/Measurement-Plan-TH.md) · [Research sources](RESEARCH.md) |

Reproduce from the optical-overlay project directory with Python 3.12. The fixed environment is in [requirements.txt](../requirements.txt). All commands refer to model tests. The assembly replay uses four workers by default and accepts the `OPTICS_WORKERS` environment variable.

```bash
python -m pip install -r requirements.txt
python tools/verify_archive.py
OPENBLAS_NUM_THREADS=1 python tools/replay.py seating
OPENBLAS_NUM_THREADS=1 python tools/replay.py held-out
OPENBLAS_NUM_THREADS=1 python tools/replay.py assembly
```

See the [figure guide](FIGURES.md) for commands to regenerate the overview, geometry figure and explorer.

## Scope of the public record

The current −2 D bench candidate is documented with its nominal seated surface, code, viewing cases, unfavorable results, input assumptions and measurement plan. The comparison uses a separately optimized **numerical** spectacle lens. The quoted score is a fixed-receiver simulation metric. Physical sharpness, release from the carrier, biological comfort, long-term reusability and cleaning durability require separate measurements. The archive includes several prescriptions and optical references. Use each experiment’s own comparator and score definition.

A future bench data release should use anonymous sample identifiers and include the measurement setup, calibration, uncertainty, raw traces and failed remounts. Keep personal contact details, participant information, private correspondence and proprietary fabrication files outside the public evidence record. Name a lab or collaborator in connection with the project only after their role and permission are confirmed.

## Optional Optiland cross-check

Three studies include a separate ray cross-check. Install Optiland 0.6.3 into the same Python environment to rerun it. The scripts write a new cross-check CSV in their study directory. Use a disposable copy to preserve the archived checksums.

```bash
python -m pip install -r requirements.txt optiland==0.6.3
(cd experiments/constrained-surface-design && OPENBLAS_NUM_THREADS=1 python optiland_check.py)
```

The same command applies in the aberration and initial surface-design study directories. [Aberration diagnostics](../experiments/aberration-diagnostics/README.md) · [Initial surface design](../experiments/surface-and-material-screen/README.md) · [Constrained surface design](../experiments/constrained-surface-design/README.md)

The bench plan describes how to choose a same-prescription reference and measure focus, power and contrast before and after reseating and washing. [Bench measurement plan](MEASUREMENT.md) [OpticStudio diffraction-method notes](https://optics.ansys.com/hc/en-us/articles/42661795535251-What-is-the-difference-between-the-FFT-and-Huygens-PSF)
