# Reusable optical interface

Can a removable corrective lens bend enough to seat on different carriers and still behave like a conventional custom lens? This experiment tests both parts of the question for −5 D and −9 D sphere, each with −1 D cylinder. The optics use the existing 38 mm aperture and three-wavelength contrast model. The bend responses are prescribed, and no physical samples are involved.

![Worst contrast loss versus how closely the two patch faces bend together, alongside the worst paired differences from a fitted spectacle lens model](comparison.svg)

## Both faces of the patch matter

Each simulated patch was calibrated once on an 80 mm carrier and then moved to an otherwise equivalent 78 or 82 mm carrier. Its mounting geometry changed according to how much of the carrier’s **rear curvature change** reached the patch entrance and exit. In the co-bending case, the entrance and exit receive the same absolute curvature increment in each meridian. The toric difference and fitted polynomial terms stay fixed. The model still reports any change in the thickness profile caused by the actual sag equations.

| Prescribed response, −9 D full-power patch | Worst principal-power error | Largest contrast loss |
|---|---:|---:|
| Neither face bends, coupling index 1.46 | 0.153 D | 0.365 |
| Entrance conforms, exit stays fixed, coupling index 1.46 | 0.161 D | 0.389 |
| Entrance conforms, exit follows 95% of the change | 0.0094 D | 0.013 |
| Both faces follow the same curvature increment, coupling index 1.46 | 0.0014 D | 0.004 |

These are the largest errors across both radius offsets and five tested views at 129 pupil samples per axis. The 95% and 100% exit responses passed the screen for all four designs with index 1.46. The 90% response failed the contrast limit for all four, even though power stayed within the 0.05 D screen. This brackets a numerical design requirement for the tested cases. It does not define a material property. The contrast loss is paired against the same design on its matched carrier. An index-matched layer can suppress refraction at one interface, while a changing curvature can still shift power at the other interfaces. With the entrance fully conforming, changing the coupling index alone cannot make up for a fixed exit surface. The 320 paired 97- and 129-point traces differed by at most 0.00118 in the fixed score. [Sensitivity summary](interface_summary.csv) · [Sweep rows](interface_sweep.csv.gz) · [Fine-grid rows](fine_checks.csv.gz)

There is a simple reason to test bending in this form. Ignoring thickness for a first-order explanation, a surface of curvature `c` has power `(n_after − n_before) × c`. If the entrance and exit of the patch move together, the two contributions from the patch index cancel in the curvature increment. The remaining change approaches what the corresponding carrier rear surface already contributed. The exact trace retains finite layer thickness, actual ray intersections and pupil sampling. A real patch would still need to achieve this curvature response with sufficiently low local distortion.

## Average contrast can hide a weak distance

The reference is a separately fitted single-element toric spectacle lens selected by development performance from three base curves. Both architectures used the same calibration plane, nominal prescription, modeling assumptions and four-coefficient exit-surface fitting family. The reference still represents a restricted model rather than a measured commercial lens.

| Design | Median score relative to modeled reference | Worst paired difference |
|---|---:|---:|
| −5 D full patch | 148% | −0.181 |
| −5 D split power | 149% | −0.179 |
| −9 D full patch | 101% | −0.152 |
| −9 D split power | 94% | −0.127 |

All 12 new views were scored in every comparison. All four designs missed the screen of at most 0.030 paired loss. Each worst case was the same centered 325 mm view with a 5 mm pupil. For the −5 D full patch, the score there went from 0.387 at the fixed receiver to 0.686 at a common −0.10 D receiver shift. The reference went from 0.568 to 0.613 at its own −0.04 D shift. This refocus is shared across wavelengths. It isolates a focus-position contribution in that simulation. It gives no evidence that a wearer will compensate for the shift or that the same shift improves every view. [Paired results](reference_evaluation.csv) · [Reference summary](reference_summary.csv) · [Through-focus data](near_focus.csv.gz)

## What a physical sample would need to show

The design worth investigating is a precurved corrective element that can flex while retaining its differential shape, coupled to a washable interface that seats the part repeatably. A carrier matched to the patch gives a controlled baseline. Splitting the power reduces the patch edge at high minus power but requires a powered carrier. The pilot starts at −5 D and tests that interaction before the −9 D stress case.

The bench comparison measures both optical faces, prescription, through-focus contrast and scatter before and after washing and reseating. Physical shape recovery, coating compatibility, contact uniformity and wash durability remain open. [Bench plan](Bench-Plan.md) · [Protocol, viewing conditions and sources](Protocol.md)

## Reproduce

Run from this experiment directory after installing the [project dependencies](../../requirements.txt).

```sh
OPENBLAS_NUM_THREADS=1 python interface_model.py
OPENBLAS_NUM_THREADS=1 python reference_model.py
OPENBLAS_NUM_THREADS=1 python focus_check.py
python analyze.py
```
