# Contrast optimization protocol

Keep the −2 D spherical, 38 mm bench design. Compare plano carriers with front radii 65, 80, 100 and 130 mm. Recalibrate the overlay for each carrier and determine axial spacing using the preceding study's 375 mm paraxial match. This step preserves the model's green-line infinity correction at the pupil. Retain the material and contact assumptions. Test a two-term and a three-term rotationally symmetric exit correction, normalized at 12 mm. The highest allowed perturbations of the fourth-, sixth- and eighth-order coefficients are 7, 3 and 1.2 µm.

Fit against each development view's paired contrast from the archived numerical spectacle lens. Linearize the ray-traced wavefront and wavelength-dependent tilt around each nominal geometry on a 33-point pupil grid. Compute the three-wavelength complex OTF and the worst of four orientations at 20 and 45 cycles per degree. Fit a smooth worst-gap objective with a mean-gap and coefficient penalty. Use three fixed starts. Independently trace fractions of the best fitted step on a 65-point grid. Require geometric spacing and full development coverage, and verify the axial vertex power is invariant to the aspheric changes. Select by the worst then median paired gap across the ten development views.

The baseline conventional lens uses index 1.49, Abbe 57, and a separately fitted single-element 85 mm base curve from the moderate-power study. As a check on the comparison, give the conventional lens the same new optimizer and radial terms and screen three base curves, 85, 120 and 170 mm. This second optimization maximizes absolute development contrast using the same views and a soft minimum. It keeps the conventional optic's plane and prescription. The original fitted spectacle optic is one candidate, and final selection ranks candidates by the exact development minimum then median. The two reference lenses are computational proxies.

## Verification

- Freeze designs before tracing the 12 comparison tuples listed in the source. They are all excluded from this round's fit. The infinity-axis 6 mm pupil case also appears in the prior prototype results, so it is a repeated sentinel. The other 11 are new relative to the moderate-power study. Replay the preceding set of ten views separately.
- Compare exact intersections and modeled scores at 97 and 129 samples per pupil axis. Report status and paired gaps. Require all views covered and no simulated paired loss above 0.030 to pass a specified numerical reference.
- Check the direct complex OTF sum against a separate zero-padded FFT autocorrelation on the twelve 129-point comparisons. The check shares rays, sampling and interpolation conventions and only tests the OTF calculation.
- Apply 16 signed simultaneous corners of ±0.05 mm carrier radius, ±0.005 D vertex power, ±0.20 µm normalized quartic coefficient and ±0.125 mm placement at five predeclared views. Compare to the same design's nominal scores. These test repeatability of the model within those perturbations.
- Vary the assumed green-line index by ±0.003 and Abbe number by ±5 in the model's three-line dispersion approximation. Repeat after restoring green-line vertex power exactly, leaving the aspheric coefficients fixed. Separate +/−0.75 mm whole-stack displacement probes leave vertex power unchanged. These checks distinguish measured resin characterization requirements from geometry and fixture tolerances.

## References

- [Jalie, Modern spectacle lens design](https://doi.org/10.1111/cxo.12930) describes why focal error and astigmatism should be evaluated off-axis and how base curve affects them.
- [Qiu, Pan and Feng, differentiable ray tracing for freeform spectacles](https://doi.org/10.1364/OL.583052) motivates a field-wide numerical fit. This study uses finite-difference wavefront sensitivities and a local surrogate.
- [Moderate-power prototype](../moderate-power-prototype/README.md) specifies the original assembly, material assumptions and bench measurement sequence.
