# Initial surface and material screen

The candidate set varied the corrective surface, the carrier model, or both. The higher-Abbe candidate also changed carrier geometry and required a power recalibration. This comparison cannot isolate the effect of dispersion alone.

The selected surface-only candidate raised the 12-case held-out minimum from **0.108 to 0.207**. One direction dropped by **0.046**, exceeding the permitted drop of 0.020, and the median gain narrowly missed the predefined target. The candidate did not pass the combined criteria. The follow-up study introduced per-direction score floors during optimization and used a fresh set of viewing conditions.

[Protocol](Protocol.md) · [Figure](surface-material-screen.png) · [Candidate parameters](candidates.csv) · [Development results](training.csv) · [Held-out results](held.csv) · [Decision log](decision.log)

```bash
OPENBLAS_NUM_THREADS=1 python redesign.py
python plot.py
python summarize.py
```

To rerun the separate ray trace, follow the [Optiland setup](../../docs/AUDIT.md#optional-optiland-cross-check).
