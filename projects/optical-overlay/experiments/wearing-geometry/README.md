# Wearing geometry stress test

The current −2 D overlay was optimized at one modeled position. This test freezes both that overlay and the independently refitted −2 D single lens, then applies the same motion to each. It asks how much absolute contrast survives, whether the overlay keeps up with the reference, and which viewing rays still pass through the 38 mm corrected zone.

![Simulated contrast versus rigid pitch and corrected pupil coverage versus gaze](wearing-geometry.svg)

## What failed

| Comparison at 129 grid points across the pupil | Overlay | Refitted reference |
| --- | ---: | ---: |
| Straight ahead, 350 mm, 5 mm pupil, neutral | 0.67843 | 0.68064 |
| Same view, 6° rigid pitch | 0.56816 | 0.58510 |
| Same view, 9° rigid pitch | 0.39456 | 0.42519 |
| Same view, combined pose | 0.39005 | 0.41770 |
| Opposite vertical distance gaze at 25°, combined pose | 0.29943 | 0.33420 |
| Vertical near gaze at 29°, 5.5 mm pupil, 9° pitch | 95.43% covered | 100% covered |

The 9° pitch costs **0.284** absolute contrast score at 350 mm even with the entire pupil covered. The reference also loses **0.255**. At the model's prescribed focus the paired loss is only 0.031, so the paired result by itself hides the absolute degradation. Subtracting mean defocus computationally increases the tilted overlay score to **0.672**. The neutral overlay under the same diagnostic scores **0.728**. A physical through-focus sweep can distinguish this focus shift from the contrast that remains lost at best focus.

The largest paired shortfall in the alignment matrix is **0.03477** under the combined pose at 25° distance gaze toward negative Y. Of 84 alignment cases, 81 have full coverage for both optics. In three cases the overlay clips and its image score is blank. The 1 mm shift and the +2 mm lever change individually produce small losses at the sampled aperture edge. The 9° pitch blocks about 4.6% of the sampled pupil in the near edge case.

At horizontal distance gaze with a 5 mm pupil, the neutral overlay stays clear at the 29° sample and covers **98.92%** at 31°. In the combined pose it already covers **94.78% at 29°** and falls to **39.54% at 33°**. The 38 mm reference covers **98.09% at 33°** in that pose, and a virtual 50 mm cut of the same reference retains full coverage in all 96 sweep cases. The sample angles are two degrees apart. The first clipped sample brackets the transition with the preceding fully clear sample.

## Method and boundaries

- The 12 poses include the neutral position, signed pitch, yaw, transverse shifts, lever perturbations and one combined scenario. Each is evaluated at seven views. The combined pose is +6° pitch, +3° yaw, +1 mm X and −1 mm Y translation, and +2 mm rotation lever. These are stress inputs for the model. Neither lens was fitted at these poses.
- Each optic rotates about its own rear vertex. Its existing nominal spacing is preserved. Rotations are right-handed and applied first about X, then about Y. The pupil target and incident light are transformed into the optic's coordinates for Snell tracing. The receiver focus and target distance stay fixed. Changing the nominal 12 mm pivot-to-pupil lever preserves the straight-ahead pupil position and changes how far the pupil moves for oblique gaze.
- The alignment matrix tests near and distance views. The separate aperture sweep uses distance gaze at 27–41° at two-degree increments in two meridians, with 3, 5 and 6 mm pupils. The reference first uses the same nominal virtual 38 mm diameter as the patch, and the aperture sweep also checks a 50 mm cut on the same numerical reference shape. The overlay must clear both the contact and exit boundaries. A reference ray must clear both lens faces.
- Coverage is the smallest geometric pass fraction over three wavelengths. The contrast score combines 20 and 45 cycles/degree in four directions at the common receiver. Clipped cases cannot be reduced to this score because rays outside the patch could still propagate through the carrier and contribute a second image. Coverage does not measure light transmission.
- This optical model contains no physical bend under mounting, accommodation, material absorption, haze, scatter or interfacial reflections. Its numerical reference is a separately optimized shape. The study isolates a spherical −2 D pair and does not establish a wear tolerance or a clinical field limit.

## Verification and reproduction

The neutral coordinate transform reproduces the original ray aim to within $2\times 10^{-9}$ for the recorded diagnostics on seven views per optic. Signed pitch reversal and 90° coordinate rotation preserve the spherical comparison to within $2\times 10^{-10}$ in the tested checks. The 97 and 129 grids agree on clipping status in the 84 alignment cases and 48 shared aperture cases. For the paired contrast scores common to both grids, the largest change in score difference is less than 0.00040. Coverage differs by at most 0.18 percentage points. The [CSV](pose-results.csv) contains the individual scores, blank clipped scores, coverage, fit residual terms and finite or infinite target distances.

From the project directory with the pinned dependencies installed, run

```sh
OPENBLAS_NUM_THREADS=1 python experiments/wearing-geometry/pose_screen.py
python experiments/wearing-geometry/plot.py
```

## Literature

Atchison and Tame combined measurements and ray tracing to quantify changes in off-axis spectacle power under tilt and decentration. The protocol carries that comparison to contrast at a common numerical receiver. [Ophthalmic and Physiological Optics](https://doi.org/10.1111/j.1475-1313.1993.tb00502.x)

Ohlendorf, Schaeffel and Wahl observed different horizontal and vertical eye centers of rotation. The ±2 mm lever perturbation checks sensitivity to this lever in the simplified receiver. Their corneal-apex distances do not directly specify a pupil-plane lever. [Ophthalmic and Physiological Optics](https://doi.org/10.1111/opo.12940)

Watson and Yellott identified illumination and other effects on pupil diameter. The aperture sweep spans three diameters so the corrected field does not depend on one pupil setting. A separate study on progressive lens calculations also illustrates how prescribed mounting geometry and its uncertainty can enter lens evaluation. [Pupil-size study](https://doi.org/10.1167/12.10.12) · [Progressive lens study](https://doi.org/10.1111/opo.13088)
