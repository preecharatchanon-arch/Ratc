# Seating tolerance and alignment bench

This screen tested whether lateral shift, axis rotation, imposed curvature change and a smooth gap wedge can degrade contrast when they occur together. The 768 signed corner cases use matched views and compare each perturbed overlay with its nominal seating condition.

For the −2 D sphere / −1 D cylinder model, the loose, initial keyed, fine and tight settings retained at least 90% of the nominal relative MTF in **0, 75, 91 and 96 of 96 cases**, respectively. These counts describe the tested signs and viewing conditions. They do not estimate seating success in use. The tight settings used ±0.10 mm horizontal displacement, ±0.25° rotation, ±0.2% imposed corrective curvature and ±3 µm gap wedge at the edge.

- [Signed perturbation data](seating_budget.csv)
- [Offline alignment bench](AlignmentBench.html) uses camera images and planar fiducials to estimate movement relative to the first photo. The synthetic check does not establish repeatability with a real camera.

Run `python budget.py` from this directory to regenerate the table. The [read-only replay](../../docs/AUDIT.md) compares regenerated results with the archived CSV.
