# Optics Bench rotating-pupil study — rotating-pupil simulation

Numerical comparison of detachable optical overlays on a curved spectacle carrier.
No physical samples, human testing, or measured custom-lens equivalence.

## Reproduce

Install Python, NumPy and SciPy, then run:

```sh
python design.py
python relative_wavefront.py
python extension.py
```

- `rotating_pupil_results.csv`: 408 geometric screening cases (two prescriptions, six builds, two profiles, 17 cases). Rows with clipped bundles describe optical properties of the *extended ideal surface*, not mixed corrected/uncorrected imaging. Other invalid rows explain why they could not be traced.
- `relative_wavefront.csv`: full-pupil phase comparisons on a separate 65 × 65 grid. Only cases passing the denser aperture test receive a score.
- `rear_aperture_extension.csv`: focuses on 38, 40 and 42 mm inside-mounted contact configurations at 30–35 degrees, with two prescriptions.
- `comparison.png`: selected numerical results. Complete scenario settings are in CSV and source.

## What changed from 3D ray tracing

The beam is aimed at a pupil that rotates with gaze about an assumed axis pivot, 12 mm behind the nominal pupil. The lens is single-vision. Light is traced through four refracting surfaces using vector Snell refraction. The aperture is checked at the entrance surface of the corrective optic, oriented in the aperture plane's plan-view. The carrier starts at z = 0 mm and its rear vertex is at z = 2 mm. Near objects are represented by a point source 400 mm from the rotation pivot. A and B compare +2 D and -2 D sphere/-1 D cylinder. The nominal back-vertex powers were independently checked against the paraxial calculation.

The phase comparison uses exact geometric optical path length to corresponding positions in the rotated pupil. It subtracts the simulated reference wavefront, removes piston and tilt, and uses a Fourier model to measure relative phase-only contrast transfer at one third of the circular pupil's theoretical cutoff. The ideal pupil is about 0.589 at this frequency. The optional refocus version removes the best-fitting isotropic quadratic phase term. This is an ideal relay phase-conjugated to the synthetic reference; its MTF is **not** a clinical visual performance or a measured relative MTF of a commercial lens. Prism is reported separately because the phase analysis removes tilt. Amplitude and scatter are not part of the phase score. The Fresnel column separately estimates straight-on reflection at the two internal surfaces, with no coatings, multiply reflected rays, or ghosts.

The materials are illustrative Cauchy dispersions specified by (n_d,V_d): optic (1.49,57), carrier (1.586,30), coupling layer (1.46,50). The wavelengths are 486.13, 587.56 and 656.27 nm. The smooth computational comparator is a homogeneous meniscus with prescribed back-vertex powers, not a digitized premium or bespoke lens. The 1% and 5% perturbations scale one component of corrective curvature, not measured strain. The transverse offsets and axial rotation are applied to the corrective profile. They do not predict how a real mount will deform. No other frame tilt, adhesive flexure or eye shape was simulated. A material or clearance change requires a fresh fit and bench confirmation.

## Bench prototype

Start with a precurved inner corrective insert for one matched carrier. Use an asymmetric key to fix the cylinder axis, defined rim stops to set the lateral position, and light retention away from the optical aperture. Compare a removable clear coupling layer with a calibrated fixed air gap on separate fixtures. The air-gap case can be a mechanical control while the contact version isolates whether reducing internal reflections is worth the added bonding difficulty. Do not infer that the assumed 0.02 mm coupling layer is already a manufacturable washable material.

Set up a camera or test optic on a pivot with a known pupil stop, targets at near and far distances, and fixed white illumination. Measure actual lensmeter power and image contrast through a real reference lens of the same nominal prescription. Record settings, slot alignment, bubbles, haze, and optical clearance. Compare centre, horizontal and diagonal gaze. Use independent installation repeats and split removal-only versus removal-wash-reapply tests. The preregistered comparison should include the worst measured repeats and a baseline-instrument repeatability check. All figures here describe simulation; dimensions are engineering examples, not a wearable release or prescription.

## References

- Qiu, Pan & Feng, eye rotation in freeform spectacle design: https://doi.org/10.1364/OL.583052
- Slocum group, alignment by kinematic constraints: https://pergatory.mit.edu/kinematiccouplings/html/about/kinematic.html
- Curvature, adhesion and contact of flexible sheets: https://pmc.ncbi.nlm.nih.gov/articles/PMC10115424/
- Internal reflectance and optical coupling: https://doi.org/10.1002/j.2637-496X.2013.tb00631.x
