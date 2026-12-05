# Direction-constrained surface design

The initial redesign improved several wide-angle cases but made one direction substantially worse. This experiment added a lower bound on the score in each development direction before evaluating the resulting surfaces on 16 numerical viewing cases excluded from the fit. The earlier failure condition was moved into development.

| Metric on the 16 evaluation cases | Baseline | Constrained design |
|---|---:|---:|
| Minimum three-wavelength MTF score | 0.1084 | 0.2301 |
| Median score | 0.3622 | 0.3963 |
| Largest paired score loss from baseline | — | 0.01194 |

The constrained design improved 13 of 16 cases, kept all 16 fully covered in the nominal seating model, and passed the loss limit of 0.020. Across four viewing cases and two opposite seating perturbations, it also scored higher than the baseline in each of the eight comparisons. Those perturbations are prescribed stress cases. The Optiland check reproduced selected ray paths under the same design geometry. [Reproducibility audit](../../docs/AUDIT.md)

[Protocol](Protocol.md) · [Figure](held-out-contrast.png) · [Selected surface](selected_surface.csv) · [Per-case results](validation.csv) · [Decision table](decision.csv) · [Optiland results](optiland_crosscheck.csv)

```bash
OPENBLAS_NUM_THREADS=1 python robust.py
python plot.py
```

To rerun the separate ray trace, follow the [Optiland setup](../../docs/AUDIT.md#optional-optiland-cross-check).
