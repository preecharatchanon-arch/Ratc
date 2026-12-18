# A perimeter-mounted dry optical overlay

**18 December 2026 · Computational study**

The wet reference places a removable negative-power patch behind a curved carrier with a modeled standalone in-air power of +0.85 D, with a nominal 20 µm filled coupling layer. The dry alternative moves the attachment outside the corrected aperture. Three peripheral stops define a nominal 0.25 mm axial air space and carry the center of the optical patch free of contact. The computations prescribe the seated surfaces. The mount’s resistance to bowing and contact loss remains a physical question.

## Matched optical comparison

| Stack | Corrected zone | Green back-vertex power | Patch center / rim | Stack rim, excluding retainer |
| --- | ---: | ---: | ---: | ---: |
| Wet reference | 44.5 mm | −2.020164 D | 1.050 / 2.960 mm | 4.632 mm |
| Dry, same parts | 44.5 mm | −2.020477 D | 1.050 / 2.960 mm | 4.862 mm |
| Dry, power matched | 44.5 mm | −2.020164 D | 1.050 / 2.960 mm | 4.861 mm |
| Older wet control | 44.0 mm | −2.020164 D | 1.050 / 2.376 mm | 4.426 mm |
| Numerical spectacle | 44.5 mm | −2.020164 D | — | 2.217 mm |

The matched dry design adjusts the patch exit surface by about 0.21 µm at the rim. A near-axis ray fit and independently composed paraxial matrices agreed on center power. Changing the uniform air gap from 0.25 mm to 0.20 or 0.30 mm in the matched design moved center power by approximately ±0.000036 D. Tip, lateral shift and flexure remain separate tolerance problems. [Stack profiles](data/stack-profiles.csv) · [Uniform-gap check](data/gap-power-stress.csv)

The pairs use a common registered rear datum, target, 5 mm pupil and receiver geometry. The contrast score uses the three-wavelength optical transfer function. It takes the lowest MTF among four directions at each of 20 and 45 cycles per degree, then averages those two minima. Fixed refers to the common receiver setting. Peak is the maximum over the sampled focus sweep per optic and view. Numbers are from the 129-sample pupil grid.

| View | Older 44 mm wet, fixed / peak | 44.5 mm wet, fixed / peak | 44.5 mm dry, fixed / peak | Numerical spectacle, fixed / peak |
| --- | ---: | ---: | ---: | ---: |
| Axial near, 350 mm from pivot | 0.454 / 0.715 | 0.454 / 0.719 | 0.451 / 0.719 | 0.680 / 0.720 |
| 20° distance | 0.449 / 0.449 | 0.598 / 0.599 | 0.600 / 0.603 | 0.423 / 0.423 |
| 27.5° distance, held out | 0.366 / 0.384 | 0.498 / 0.513 | 0.500 / 0.517 | 0.346 / 0.346 |

Full sampled pupil coverage held on the 65- and 129-sample grids in each of these cases. The matched dry and wet scores differed by less than 0.004 in each 129-grid fixed and peak comparison. At 20° and 27.5°, lateral blue–red displacement was **0.463 / 0.664 arcmin** for dry and **0.471 / 0.673 arcmin** for wet. The green wavefront RMS and coverage are recorded separately. The axial near result exposes a fixed-focus shortfall even when peak scores are close. These few views characterize the paired geometries sampled here. [Pupil, wavefront and color data](data/registered-contrast.csv) · [Axial through-focus data](data/axial-through-focus.csv)

## Reflection cost

Idealized uncoated direct green transmission at normal incidence is **91.9% wet** and **84.8% dry**, using single-pass Fresnel transmission with no absorption or return paths. The normalized image contrast calculation treats the directly transmitted image. A separate two-reflection trace estimates ghost energy admitted by a 5 mm pupil in three distance views.

| Distance view | Wet | Dry, uncoated | Dry, treat carrier face only | Dry, treat patch face only | Dry, treat both facing surfaces | Numerical spectacle |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Axial | 0.110% | 0.822% | 0.360% | 0.534% | 0.169% | 0.108% |
| 20° | 0.107% | 0.824% | 0.360% | 0.535% | 0.168% | 0.105% |
| 27.5°, held out | 0.106% | 0.831% | 0.362% | 0.537% | 0.166% | 0.103% |

Each entry is a percentage of the admitted primary energy for the same case. “Treat” caps interface reflectance at **0.5%** without changing geometry. This is an assumed optical sensitivity case. The exploratory screen required two-bounce return below **0.25%** of primary and at least a halving relative to uncoated dry. Treating either facing surface alone missed the screen. The remaining strongest path after treating both involved the two outermost surfaces. The trace uses local unpolarized Fresnel averages and omits polarization history, coherence, higher-order bounces, diffraction, surface roughness and edge scatter. The maximum aggregate change between the 161 and 481 launch grids was 0.0263 percentage points. [Ghost data at both grids](data/ghost-budget.csv)

## Transfer to stronger prescriptions

This separate wet design study uses a common mating-surface geometry. Both assemblies use a modeled patch with a **1.050 mm center** and **2.367 mm rim**. Each purpose-designed carrier has a different standalone power. The mounted change is assembled back-vertex power minus standalone carrier power.

| Assembly | Carrier in air | Mounted change | Carrier rim | Complete rim | Same-power numerical spectacle rim |
| --- | ---: | ---: | ---: | ---: | ---: |
| −3.000 D | −1.000 D | −2.000 D | 2.457 mm | 4.844 mm | 2.772 mm |
| −5.008 D | −3.000 D | −2.008 D | 3.311 mm | 5.698 mm | 3.969 mm |

The table establishes power sharing for this modeled surface family. In the −5 D model at 30.2° with −6° mount pitch, the unmodified overlay’s fixed and peak scores were **0.021 / 0.032** versus **0.041 / 0.298** for the registered same-power numerical spectacle. Both optic models had full sampled pupil coverage in that view. Blue–red displacement was **6.317 arcmin** for the overlay and **3.773 arcmin** for the spectacle. A virtual footprint-radial cylinder correction only reached **0.083** peak in that pose. That diagnostic leaves off-axis imaging and physical pairing open for this family. Arbitrary carrier surfaces are outside the tested geometry. [Profile comparison](data/transfer-profiles.csv) · [Pose, color and virtual correction data](data/minus-five-azimuth.csv)

## First decisive bench test

Use the same optical pair wet and dry, plus a conventional lens matched by measured back-vertex power. Register each to the same rear datum, target and pupil. Set three vented edge stops outside the clear aperture, add in-plane location, and inspect clearance with the retainer relaxed and loaded. Repeat power and contrast after releasing and reseating, keeping fixed-focus captures and through-focus sweeps. Capture a bright point on a dark background through the registered pupil at the three distance angles, with an exposure bracket and a blank-fixture flare measurement. Measure direct transmission and check for touchdown, induced shape change, scatter and stray light. Subsequent removal, washing, drying and reseating need their own recorded repeats. [Broader measurement protocol](../../docs/MEASUREMENT.md)

## Data and reproducibility

The CSVs contain numerical outputs from the 18 December dry-gap, dry-ghost and field-azimuth studies. The files retain their source numeric precision and headers. The axial through-focus CSV selects the 129-grid axial traces from the full dry-gap sweep. The base optical engine was pinned to [its source commit](https://github.com/preecharatchanon-arch/Ratc/commit/7f0db1106fbea8d7bb92264e32c48df67d586f08). These files let readers verify the reported comparisons and rebuild the figure. The study-specific ray-trace drivers and physical measurements are outside this public result package.

From the project directory, use Python and Matplotlib to verify the plotted comparisons and rebuild the figure.

```sh
python experiments/dry-gap-bench/render_summary.py
```
