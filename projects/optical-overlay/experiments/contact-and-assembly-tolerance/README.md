# Contact geometry and assembly tolerance

This experiment asked whether a surface that performed well at nominal seating would retain that advantage when carrier curvature, patch shape and alignment varied. The simulations prescribe the assembled geometry. They do not solve for contact force, deformation during mounting or bubble formation.

For a rigid patch shaped for an 80 mm carrier, moving to an 82 mm front radius changes the modeled contact gap by about **59 µm** between center and edge. Filling that gap with an index-1.46 layer shifts the modeled central power by **−0.144 D** in the X meridian. The minimum contrast score across five views was **0.061**. It increased to **0.276** after retuning the exit surface for that carrier. The fully conformal model gave **0.278**. The air-filled case omits reflection losses and ghosting, so it isolates only the modeled refractive geometry.

Small errors also interacted. At the original scale, 6 of 16 signed combinations met the maximum score-loss rule of 0.020. At half scale, 14 passed. On a separate four-view follow-up, tightening only two power-error terms passed 12 of 16 combinations, while reducing all tested perturbations to 40% passed 16 of 16. The finer-grid replay reproduced the follow-up counts. These limited scenarios identify where to measure sensitivity, with material behavior and manufacturing tolerances still unresolved. [Audit](../../docs/AUDIT.md) · [Bench measurement plan](../../docs/MEASUREMENT.md)

[Protocol](Protocol.md) · [Figure](contact-and-assembly.png) · [Interface results](interface.csv) · [Carrier-specific compensation](carrier_specific_compensation.csv) · [Factor sweep](sweep.csv) · [Combined perturbations](revised_joint.csv)

```bash
export OPENBLAS_NUM_THREADS=1
python sensitivity.py
python contact_geometry.py
python interface.py
python followup.py
python compensate.py
python refine.py
python report.py
```
