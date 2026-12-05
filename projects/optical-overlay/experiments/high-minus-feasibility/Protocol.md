# High-minus feasibility protocol

## Questions

1. Does the architecture used for the −2 D study retain thin edges at −5 D and −9 D?
2. Does changing the nominal index or assigning most of the power to the carrier improve contrast as well as thickness?
3. Is a four-coefficient exit-surface adjustment sufficient to recover the worst directions?

Every assembly is fit to −2, −5 or −9 D in X and one additional minus diopter in Y. The comparison uses back-vertex powers at 587.56 nm. It shares a circular 38 mm clear aperture, a 1.05 mm central corrective element, the 3.07 mm vertex plane and the established eye-pivot geometry. It checks pupil coverage at both corrective surfaces. The traces represent centered, nominal seating. The ray aimer keeps the archived 0.2 µm geometric convergence criterion and allows up to 64 iterations. Several high-minus rays exceeded the archived 12-iteration cap. A trace failure is recorded separately from an aperture miss.

| Architecture | What differs |
|---|---|
| Full-correction patch | The 80 mm front-radius carrier is plano when modeled alone. A patch with assumed index 1.49 and Abbe number 57 supplies the correction. |
| High-index patch | The same carrier receives a patch with assumed index 1.67 and Abbe number 32. It is an optical material model. Flexibility and availability in this application are unknown. |
| Powered carrier and patch | The same carrier front radius is retained. Its back curvature is solved so the carrier alone provides nominal sphere −3 D or −7 D for the −5 D or −9 D assembly. The weaker patch supplies the residual sphere and cylinder after the complete stack is recalibrated. |
| Reference family | Three single-element toric menisci use assumed index 1.67 and Abbe number 32, front surface power +2, +4 or +6 D, the same central thickness, and the same back-vertex power and plane as the overlay. They are simple numerical references. Actual custom spectacle lenses may use different centering, geometry, materials and freeform surfaces. |

## Measures and cases

- Sample both corrective surfaces across the aperture and report minimum thickness, maximum edge thickness and stack extent. The shape sensitivity check prescribes loss of 1% of the exit curvature departure from the entrance curvature in both meridians. It measures modeled vertex-power sensitivity to an imposed change. It does not predict how a polymer bends, flows or seats.
- Use the published three-line spectral weights, retain relative image displacement between wavelengths and summarize contrast at 20 and 45 cycles per degree. For each prescription, the common receiver uses the paraxial principal curvatures expected at the on-axis pupil after propagation from the matched vertex plane. The receiver has no anatomical high-myopia model. At oblique gaze it retains the same reference pupil-phase convention as the earlier bench.
- Evaluate the 10 main viewing conditions up to 30° on a 97-point pupil grid, including near and far views and three azimuths at 25° and 30°. Report 32° and 35° as separate 6 mm pupil stress probes. Repeat the 17° and 30° diagonal near views at 129 points. Exclude incomplete pupil paths from MTF summaries and record the reason.
- As a diagnostic, fit each wavelength’s mean curvature or full quadratic aberration at the pupil and subtract the fitted terms. Separately align the wavelength image centers in software. None of these removals imply that one physical optic can deliver that correction across all views.

## Freeform trial

Fit two rotationally symmetric polynomial coefficients and two nonradial quartic coefficients at the exit surface. The shape keeps the center power fixed. Use a linearized least-squares fit to the wavefront Hessian on seven development tuples with a 500 mm object distance. Test fractions of 0, 0.25, 0.5 and 1 of the fitted step with exact rays and spectral contrast. Rank valid candidates by the average of minimum and median contrast in development, with positive layer spacing, at least 0.8 mm patch thickness, and a maximum allowed axial loss of 0.020 relative to the architecture’s own baseline. These thresholds screen the model.

Evaluate each selected surface on the 10 main viewing conditions omitted from its fit. A prospective model pass requires full coverage, improvement in the minimum, and no paired loss greater than 0.020. Inspect the paired changes and report failures. The simple meniscus family remains a separate reference, and any physical comparator must be measured.

## Assembly and aperture stress

Compare each fitted low-index design on its matched carrier and on carriers with front radii 2 mm shorter or longer. Recalculate the carrier rear curvature at its assigned stand-alone power. Keep the patch rigid and preserve the minimum nominal gap by lifting it only where necessary. Fill the interface with assumed index 1.46. Score the same five axial, mid-gaze and wide-gaze conditions in every mount. In a separate control, retune the two exit curvatures to restore the original green-line axial powers on each mismatched carrier while keeping the freeform coefficients fixed. This recovery represents separately calibrated geometry for each carrier.

Repeat the 17°, 30°, 32° and 35° cases at 97 and 129 pupil grid points on the nominal fitted designs. The 32° and 35° probes use 6 mm pupils and assess only their stated directions. The calculations exclude micromechanical contact, scattering, wear and repeated reseating.

## Sources

- [Jalie, Modern spectacle lens design](https://doi.org/10.1111/cxo.12930) describes off-axis errors as the eye rotates and motivates assessing multiple viewing angles.
- [Atchison, Optical models for human myopic eyes](https://doi.org/10.1016/j.visres.2006.01.004) motivates a separate eye-model cross-check before interpreting high-minus field performance.
- [Mitsui Chemicals ophthalmic material data](https://ap.mitsuichemicals.com/content/dam/mitsuichemicals/sites/mcap/documents/sites/default/files/media/document/2018/mr_brochure_en.pdf) show the index and dispersion range of high-index ophthalmic resins. The study uses approximate d-line inputs and makes no assumption about a peelable formulation.
