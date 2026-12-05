# Optics Bench mounting sensitivity study — mounting sensitivity and bench alignment gauge

This package includes a numerical design screen and a printable **dry registration gauge**, with no physical test measurements. The dummy is an opaque printer part for positioning tests only. This is not a wearable device or a prescription tool.

## Numerical screen

Run `python tolerance.py` with NumPy and SciPy in the same folder. The baseline coefficients are loaded from the included rotating-pupil study CSV. The screen uses the rear-mounted 38 mm spherical or toric overlay from rotating-pupil study, and evaluates a small freeform extension with two fourth-order nonradial terms. Both preserve nominal near-axis power. Eleven cases were used to fit the extension. The remaining field and stress cases are deterministic, simulated checks, not physical manufacturing distributions.

`mounting_tolerances.csv` gives 144 cases. The reference is a simulated meniscus. Wavefront difference is evaluated at the corresponding coordinates of the rotating pupil. The output MTF is the worst of four directions at one third of the diffraction cutoff, after removing piston and tilt, against a phase-conjugate relay of the reference. Refocused MTF also removes an isotropic quadratic term. This is a **phase-only** MTF; transmission, scatter, surface roughness, ghosting, film mechanics, frame tilt and visual performance are outside its scope. A common gap increase and a smooth linear wedge are not models of bubbles. One-axis retention models an imposed change in corrective curvature, not a measured material strain. XY shift is of the corrective profile. Aperture coverage uses the corrective entrance. Prism estimates are differences relative to the simulated reference, not absolute or binocular measurements.

The named 'challenge' case is 24° gaze, 45° azimuth, 5 mm pupil, 0.5 mm pupil-position offset. Factor cases change one assembly input at a time. 'combined rotating-pupil study' uses 0.5 mm X offset, 2° optical-axis rotation and 1% change in one corrective curvature. 'keyed example' uses 0.20/0.10 mm XY offset, 0.75°, 0.5% shape change and 6 µm edge wedge. These are scenarios for screening, not guaranteed tolerances or predictions of how well the printed fixture will work.

## Physical alignment gauge

- `alignment_fixture.scad`: adjustable OpenSCAD source, millimetres. Use `part="holder"` or `part="dummy"` for export.
- `bench_holder.stl`: 38.4 mm clear window, three seating pads, bench mounting ears, an asymmetrical keyway. Nominal diametral clearance is 0.40 mm, and nominal total key-width clearance is 0.36 mm. These are print trial dimensions and should be checked against actual printer dimensions.
- `bench_dummy.stl`: 42 mm diameter dummy rim with one alignment tab and nine fiducial recesses.
- `alignment_log.csv`: blank measurement template for 20 dry insertion cycles.
- `read_alignment.py`: accepts image pixel coordinates for four outer cardinal fiducials and returns the measured XY displacement and angle relative to the first complete row. It also reports apparent scale and aspect changes as diagnostics for fixed-camera alignment.

Fix the camera facing the bench holder directly and leave holder and camera stationary. Mark the four cardinal fiducials on the dummy. Capture an initial seated image, then remove and reinstall the dummy repeatedly, seating it with the same gentle force. Enter each fiducial's image x/y coordinates in the CSV. Run `python read_alignment.py alignment_log.csv alignment_results.csv`. Repeat one image marking on an unchanged dummy to estimate measurement error. Lock camera position, check measured print dimensions, and note that the test identifies **repeatability relative to the first installation**, not absolute alignment to an optical axis. Wash and reattachment are separate later tests for a manufactured optical sample. The rigid plastic gauge measures registration; it does not measure optical form, gap thickness, or absolute prescription.

Engineering order: design hard seating points and a keyed axis, control the pressure applied through the flexible lip, verify seating/rotation on the dummy, then measure curvature, contrast and prism on a lab sample. The simulated 0.75° example is a first target to investigate, not a clinical tolerance.

## Sources

- Qiu, Pan & Feng, freeform spectacle lenses and eye rotation: https://doi.org/10.1364/OL.583052
- MIT precision engineering, repeatable constraints: https://pergatory.mit.edu/kinematiccouplings/html/about/kinematic.html
