# Optics Bench 3D — detachable lens design screen

This is a numerical screening study, not a tested lens, an eye model, or a prescription tool. The simulated lens comparator is a smooth homogeneous meniscus with an 80 mm front radius, matched back-vertex power, and a toric rear surface when needed. It is not a measured freeform or custom spectacle lens.

## Reproduce

With Python, NumPy and SciPy installed, run `python bench3d.py`. This produces `field_sweep.csv` with 105 rows. The radii and shape coefficients are synthetic design inputs, not a fabrication-ready prescription.

## What was compared

- A +2.00 D spherical example and a -2.00 D sphere / -1.00 D cylinder example (principal meridians -2 and -3 D).
- Nominal carrier: front radius 80 mm, thickness 2 mm and index 1.586. Its rear curvature is set to make its paraxial equivalent power zero. Corrective material: assumed index 1.49, central thickness 0.55 mm. Nominal coupling layer: 0.02 mm at index 1.46. These are fixed simulation assumptions.
- All nominal profiles match the target **back-vertex** power in the paraxial calculation. Ray vergence at the pupil plane, 14 mm past the last surface vertex, differs because of propagation.
- 3D Snell ray tracing aims a circular, 37-ray pupil bundle through the stack. The source is at optical infinity. Field direction varies with a fixed pupil; the simulation does not rotate a physical eye or explicitly tilt the mounted frame.
- The front profile uses base curvature, correction curvature and radial fourth- and sixth-order terms. Departures are in micrometres at a radius of 12 mm. The imported paraxial design fourth-order coefficient was retuned only in paraxial curvature to match the common 3D ray tracing back-vertex benchmark, and was not chosen on the 3D ray tracing field cases.
- The multi-field candidates minimize differences from the simulated reference's power matrix plus a penalty on residual ray spread. An optimizer was fitted on predefined 0/10/20 degree cases for the 80 mm carrier; the multiple-carrier variant includes some 65 and 95 mm cases. The rows named `check_*` were not fitted. Radius stress assumes the film adopts the new base curvature; it does not predict whether a real film can do so. Decentration translates only the corrective profile relative to the carrier. Retention factors are imposed shape errors, not predicted material strain.
- `worst_meridian_delta_D` is the largest absolute eigenvalue of the local symmetric power-matrix difference against the simulated reference. `residual_mrad` is the angular RMS after removing the best-fitting linear relationship between pupil location and output ray slope, including prism and local curvature. `chief_ray_delta_prism_D` separately expresses the angle difference between the central outgoing rays as prism dioptres.
- This model does not compute physical MTF, scatter, chromatic dispersion, coating reflections, pupil accommodation, progressive prescriptions, or mounting mechanics. A numerically improved ray fit may still lose contrast after manufacture.

## Next physical study

Ask an optical lab to baseline two actual custom lenses at the targeted powers. Read sphere/cylinder/axis/prism at the reference point with a lensmeter. Use one carrier geometry and the same registration fixture for both a round or toric control and a corrected profile. Compare contrast transfer through focus at centre and off-axis, with alignment left fixed and with independent refocus. Use a common pupil stop, lighting, target distance and camera. Measure both orientations and retain per-run repeats. Record centring, angular registration, residual bubbles, haze and lensmeter readings before/after removal and washing. Mounting-repeatability results are needed before assuming any curvature-change scenario or extending to other carriers.

## Sources and suggested tools

- Ansys OpticStudio ophthalmic lens workflow: https://optics.ansys.com/hc/en-us/articles/42661793853587-Ophthalmic-lens-design
- Optiland documentation: https://optiland.readthedocs.io/en/stable/
- Atchison and Tame, off-axis power sensitivity to mounting error: https://pubmed.ncbi.nlm.nih.gov/8278198/
- Hartmann wavefront measurement of freeform lenses: https://opg.optica.org/ao/abstract.cfm?uri=ao-54-5-986
- Martin-Monier et al., conformal optics and deformation compensation: https://pmc.ncbi.nlm.nih.gov/articles/PMC13683382/
- ISO 21987 catalog entry for mounted lenses: https://www.iso.org/standard/65161.html
