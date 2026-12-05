# Common-receiver comparison

This study placed the modeled overlay and comparison lenses in front of the same idealized receiver to see whether the earlier focus result depended on subtracting a reference wavefront. Under the 400 mm, 17° condition, the overlay scored **0.669** at the fixed receiver setting and **0.705** at its best refocus. Differences in optimal focus across the 11 comparison shapes still spanned both signs.

A single compensation chosen on four development conditions reduced the minimum score on three separate wide-angle conditions from **0.361 to 0.293**. The result gives a reason to evaluate multiple gaze directions before changing the surface.

[Protocol](Protocol.md) · [Figure](common-receiver.png) · [Receiver summary](receiver_summary.csv) · [Constant-offset test](constant_offset.csv) · [Modeled comparators](reference_spec.csv)

```bash
OPENBLAS_NUM_THREADS=1 python receiver.py
OPENBLAS_NUM_THREADS=1 python common_offset.py
python plot_receiver.py
```
