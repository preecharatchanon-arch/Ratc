# Interface reflectometry screen

A removable patch can appear seated in a reflection image even when a thin layer of air remains. This study quantifies one mechanism of that failure and compares it with water-filled and coupling-fluid proxies. The calculation covers a single, locally flat interface inside the lens assembly.

![Calculated interface reflectance for thin gaps under narrow and broadband illumination](interface-reflectometry.svg)

## A false clean-contact result

At normal incidence the modeled carrier–patch interface has **0.3287%** reflectance at direct contact. A **293.78 nm** air gap gives the same value at **587.56 nm**, because light reflected from either side of the gap picks up a whole cycle of relative phase. The exact same gap gives **6.19%** at 486.13 nm and **2.91%** under an ideal flat 450–650 nm spectrum. At a 146.89 nm air gap, reflection at 587.56 nm reaches **14.69%**.

Water and coupling-index proxies reduce the index discontinuity and give much smaller signals. At each medium's first 587.56 nm reflection minimum matching direct contact, the calculated flat-spectrum values are **0.496%** with water and **0.285%** with the coupling proxy. At a 20 µm air separation the flat-spectrum local reflectance is **7.79%**, versus **0.84%** with water and **0.20%** for the coupling proxy. Low signal in a wet image can therefore accompany an unseated region in this model. A fixed intensity threshold cannot recover the gap thickness from a single narrowband image.

## Calculation

The model estimates the reflected and transmitted power of a lossless film between two semi-infinite media. The carrier, patch, and coupling use the baseline design indices 1.586, 1.414 and 1.460, respectively. Air uses 1.000 and the water proxy uses 1.333. All indices are held fixed across the spectrum for this sensitivity screen. The propagation angle comes from Snell's law. The phase accumulated by a round trip is $4\pi n h\cos\theta/\lambda$, where $h$ is the physical thickness and $\theta$ is the angle inside the gap. The Fresnel model sums repeated coherent reflections at each wavelength and averages the two polarizations by power.

Carrier-side incidence is 0°, 20° or 35°. This is a local interface angle rather than a gaze angle. The sweep uses 5 nm spacing from 0 to 1,000 nm, separate 2, 5 and 20 µm cases, and explicit first quarter-wave and half-wave points for each angle and medium. The flat-spectrum channel integrates reflectance uniformly over wavelength. Real source spectra, camera sensitivity, curvature, surface roughness, nearby ghost paths and absorption can alter the contrast. The results give local reflectance and no prediction of whole-lens MTF or inspection sensitivity.

Each sweep verifies energy conservation for the lossless system and agreement with the analytic two-media formula at zero thickness and normal incidence. It also verifies half-wave degeneracy and checks that halving the broadband wavelength resolution changes the mean reflectance by less than $10^{-5}$ as a fraction. [All calculations](gap-results.csv)

## What to test on the bench

Inspect a known-gap witness in two spectrally separated channels and under broad illumination before relying on images from the curved stack. Keep the illumination geometry and camera gain fixed and record dark and reference frames. Compare each channel with a zero-gap witness, then inspect the same assembly wet and after the prescribed drying interval. Record the location and size of suspect regions before measuring contrast and scatter. Calibrate against an independent thickness measurement if gap depth is to be inferred. [Bench plan](../../docs/MEASUREMENT.md)

Gully-Santiago, Jaffe and White used known-gap witnesses and spectral transmission to characterize bonded silicon optics. Their method motivates the spectral control. Their silicon sensitivity numbers do not apply to this visible polymer interface. The 2024 study on microscopic contact pressure reports fringes outside a nominal polymer–glass contact region, showing a separate experimental example where reflectance thresholding is ambiguous. [Applied Optics](https://doi.org/10.1364/AO.54.010177) · [JACS](https://doi.org/10.1021/jacs.4c01312) · [Water index reference](https://iapws.org/technical-guidance/release/Rindex)

## Reproduce

From the project directory with the pinned dependencies installed, run

```sh
python experiments/interface-reflectometry/gap_screen.py
python experiments/interface-reflectometry/plot.py
```
