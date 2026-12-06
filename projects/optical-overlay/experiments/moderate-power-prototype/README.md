# Moderate-power bench prototype

This study moves from high-minus feasibility to a specific laboratory specimen. The first target is a **−2.00 D spherical equivalent** with a removable 38 mm patch on a matched plano carrier. The package includes a cross-section, a full optical surface prescription, a radial coordinate table, and an experimental plan for a rigid witness and a flexible optical sample. [Open the bench blueprint](Bench-Blueprint.md)

![Dimensioned cross-section of the selected moderate-power bench prototype](bench-section.svg)

## What the comparisons showed

At the original bench spacing, a 30 mm aperture covered the eight primary views through 25° at both tested powers, but close centered contrast remained low. Repositioning the assembly and recalibrating its distance power recovered centered near contrast. That placement moved the wide-gaze ray bundles far enough off center that the −2 D prototype needed a 38 mm aperture to cover both 28–30° stress views. The selected patch is **1.05 mm thick at center and 2.00 mm at its edge**.

| View, −2 D model | Original placement | Blueprint placement | Fitted spectacle reference |
|---|---:|---:|---:|
| Infinity, centered, 5 mm pupil | 0.718 | 0.719 | 0.720 |
| 330 mm, centered, 5 mm pupil | 0.431 | 0.675 | 0.677 |
| Infinity, 21° gaze, 5 mm pupil | 0.413 | 0.341 | 0.420 |
| Infinity, 25° gaze, 5 mm pupil | 0.395 | 0.280 | 0.348 |

All values are three-wavelength fixed-receiver contrast scores at the 129-point grid. The −2 D candidate missed the requirement that no individual view lose more than 0.030. Its worst paired deficit across the eight primary views was 0.079. The −3 D candidate with the same architecture also missed the limit, with a worst paired deficit of 0.055. A rigid-like optical control and three fitted conventional-lens base curves were evaluated to distinguish optical geometry from assumed silicone-like index. The prototype supports a bench comparison. Equivalence to ordinary glasses remains untested. [Full aperture and reference comparison](aperture_summary.csv) · [Per-view results with the spacer](spacer_evaluation.csv)

## What to control on the bench

The first tolerance screen shows why the fixture and the optical form should be verified before wash cycling. A ±0.25 mm decenter passed in these one-at-a-time tests. Both signs of a 0.025 D exit-power error failed, and the sign of a small quartic figure error mattered. A 0.25 mm change in the carrier front radius could exceed the optical loss limit even with the carrier still plano in air.

At the full signed corners of a four-factor screen, **9 of 16** passed. At half the tested amplitudes, **16 of 16** passed, with a worst simulated loss of **0.0273** from the prototype's own nominal scores. The narrowed inputs were ±0.050 mm of carrier front radius, ±0.005 D of exit-power error, ±0.20 µm of the quartic coefficient normalized at 12 mm, and ±0.125 mm of placement. These are model inputs for one design and four test views. Their scale motivates measuring the specimen and its reference before using them as a lab acceptance band. [One-factor results](tolerance_summary.csv) · [Combined corners](corner_summary.csv)

The 97-to-129 grid check retained the same coverage statuses in all 260 matched cases. Among scored pairs, the largest score difference was 0.00083. The verification script also checks the calculated lens power and regenerates the radial profile from the nominal optical surface definitions for comparison. [Grid audit](grid-checks.csv)

## Bench sequence

1. Check the carrier, pupil stop, receiver and a rigid optical witness with measured geometry.
2. Compare the flexible sample against a same-prescription custom lens at matched focus and through focus.
3. Record surface shape, seating position and scatter before and after dry reseating and wash/reseat cycles.
4. Use the error pattern to determine whether to change the optical profile, matching radius or attachment layer.

This prototype is a bench test article. A physical build, optical equivalence, fit for wear and wash durability have yet to be established. [Blueprint and test setup](Bench-Blueprint.md) · [Protocol and reproduction commands](Protocol.md)
