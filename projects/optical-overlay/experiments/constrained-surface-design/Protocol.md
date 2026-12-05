# Constrained surface design | Directional protection during optimization

Keep the original 38 mm carrier/film stack, d-line powers -2/-3 D, common-receiver study receiver, three-line spectrum and initial surface design MTF score. Fit only the four existing surface coefficients. Compare seating baseline, frozen initial surface design, and one new model-selected candidate. No physical work is needed.

Design set: initial surface design's eight training cells, its known 600 mm/30°/az20° failure (now a development case), plus 500/30/0, 650/29/45, 375/27/90, infinity/30/115, 480/29/145, 275/23/35, 550/21/100 (mm/deg/az; all 5 mm pupils). Before fitting, lock the untouched set below. All distances are from the pivot.

Use centered pupil phase and angular image shift sensitivities from exact 33-point rays around seating baseline. Fit MTF directly with the linearized optical paths and initial surface design's incoherent three-line summation. Parameter scale (3,2,2,2) µm, each normalized coefficient in [-1,1]. Sequential quadratic programming, three fixed starts (zero, half initial surface design, initial surface design). Optimize 55% worst score + 45% mean minus 0.002 times squared coefficient norm. Require improvement floor relative to seating baseline in each design cell: -0.004 for axial and -0.013 otherwise. Generate exact candidates at 0.75, 1.0 of eligible solver steps plus seating baseline. Make the final selection only by exact 49-point ray tracing with same floors, same objective, nominal thickness >=0.18 mm, positive gap, and target d-line power within 1e-6 D. Report predicted vs exact score for the selected fit cases.

Fresh holdout (distance mm, gaze deg, az deg, pupil mm):
(325,0,115,5), (575,0,115,5), (425,15,58,5), (275,22,102,5),
(525,24,15,5), (375,28,33,5), (675,30,12,5), (625,30,28,5),
(inf,28,48,5), (425,29,84,5), (525,31,108,5), (325,27,128,5),
(775,29,162,5), (475,32,150,6), (550,30,17,6), (350,25,64,3).

Use 97-point exact scoring for seating baseline/initial surface design/constrained surface design and +/− pose perturbations (dx=.10 mm, dy=-.10 mm, axis=.25°, and all signs reversed) on four preselected cells 7, 8, 10, 14. Validate the numerical grid at 129 on cells 7 and 10; tolerance .005. Nominal gate vs seating baseline: minimum improves >=.01, median >=.02, all paired drops <=.02, no coverage loss. Also report initial surface design comparison and known failure recovery separately. Report any failure without re-tuning on holdout. Check the final ray trace with Optiland when available, and keep that result separate from MTF. Synthetic geometry and material assumptions limit inference.
