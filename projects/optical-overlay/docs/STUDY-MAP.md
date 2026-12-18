# Study map

The project started by asking where a removable patch could sit on a curved spectacle carrier and still deliver the intended power. The simulations then exposed three failure modes. Oblique rays can miss the patch, contrast can fall in particular gaze directions, and a mismatch in carrier curvature can change optical power.

The [18 December bench study](../experiments/dry-gap-bench/README.md) covers the 44.5 mm wet reference, the dry perimeter mount, the reflection budget and the shared-patch power study. The [engineering report](ENGINEERING.md) documents the earlier 38 mm spherical design and its model pipeline.

## Establish the optical geometry

| Study | What changed | What it established and where it stops |
|---|---|---|
| [Paraxial design](../experiments/paraxial-design/) | The first model treated rays close to the optical axis. | Established how curvature, spacing and index set near-axis power. Off-axis clarity still required a three-dimensional model. The offline HTML is a teaching tool. |
| [Three-dimensional ray tracing](../experiments/three-dimensional-ray-tracing/) | Compared front and rear mounting and traced rays at oblique angles. | Screened placement, residual ray spread and approximate power matching against a modeled meniscus. The pupil stayed fixed and the study did not calculate image contrast. |
| [Rotating pupil](../experiments/rotating-pupil/) | Moved the pupil with gaze and tested patch diameters. | Mapped where the full ray bundle remained within the patch aperture and identified off-axis clipping as a design constraint. The wavefront comparison depended on its modeled reference. |
| [Mounting sensitivity](../experiments/mounting-sensitivity/) | Added one-at-a-time errors in seating and shape. | Identified errors worth testing together and specified a dry registration fixture. The error sizes were prescribed. |
| [Seating tolerance](../experiments/seating-tolerance/) | Combined signed seating errors over 768 conditions. | Found that the tighter registration settings retained more modeled phase-only contrast in the tested cases. The camera tool can track in-plane reseating, while actual seating repeatability remains unmeasured. |

## Find the source of contrast loss

| Study | What changed | What it established and where it stops |
|---|---|---|
| [Through-focus analysis](../experiments/through-focus-analysis/) | Swept focus and varied the comparison lens. | The sign of the best focus adjustment depended on the comparator. This motivated sending each optic to the same receiver. |
| [Common receiver](../experiments/common-receiver/) | Formed images with the same idealized receiver for both optics. | A single focus correction selected on the development views made the worst test view worse. The result pointed toward direction-specific correction. |
| [Aberration diagnostics](../experiments/aberration-diagnostics/) | Removed defocus and astigmatic wavefront terms and aligned the different wavelength images in software. | Both the quadratic wavefront terms and lateral color reduced modeled contrast. The removals quantified losses under the model and did not implement a physical correction. |

## Change the design and stress the assembly

| Study | What changed | What it established and where it stops |
|---|---|---|
| [Initial surface and material screen](../experiments/surface-and-material-screen/) | Varied the exit-surface shape and screened a carrier/material alternative. | One surface improved the minimum score but failed the allowable loss in an individual direction. The alternate carrier changed multiple properties, leaving the isolated material effect unresolved. |
| [Direction-constrained surface design](../experiments/constrained-surface-design/) | Added individual score floors during fitting and evaluated 16 fresh numerical viewing conditions. | Improved the minimum score and kept the worst paired loss within 0.020. The [lens comparison](../figures/lens-geometry.png) shows the actual surface difference and traced ray footprints for this experiment. |
| [Contact and assembly tolerance](../experiments/contact-and-assembly-tolerance/) | Prescribed rigid, gap-filled and conformal assemblies and tested carrier-specific compensation. | Carrier mismatch changed central power and contrast in the model. Compensation recovered much of the gap-filled contrast loss for the tested carrier. Material conformance, scatter and wash durability carry forward to the [measurement plan](MEASUREMENT.md). |
| [High-minus feasibility](../experiments/high-minus-feasibility/README.md) | Recalibrated the bench to −5 D and −9 D and fitted separate exit surfaces. | A powered carrier reduced patch edge thickness. Fitting recovered nominal contrast, and the mounting stress tests checked how much of that gain survived a carrier mismatch. |
| [Reusable interface](../experiments/reusable-interface/README.md) | Varied the curvature response of each patch face and compared the frozen optics with a separately fitted spectacle lens model. | Co-bending reduced sensitivity to carrier radius. All designs still lost contrast at the closest centered comparison view with the receiver fixed. Wash and reseat durability requires physical testing. |
| [Design recovery](../experiments/design-recovery/README.md) | Matched finite-distance vergence by changing lens spacing, then compared two prescribed bend models. | Spacing recovered centered near contrast but needed an off-axis refit. Equal axial displacement retained central power and could still lose contrast across the field. |
| [Moderate-power prototype](../experiments/moderate-power-prototype/README.md) | Compared −2 D and −3 D spherical patches, three apertures and a recalibrated bench spacing. | Selected a dimensioned −2 D laboratory specimen. The model improved centered near contrast and quantified which off-axis views still miss the numerical reference. |
| [Off-axis contrast optimization](../experiments/contrast-optimization/README.md) | Fitted three-wavelength contrast directly and refitted the numerical spectacle reference with the same optimizer. | Two exit-surface coefficients brought the moderate-power overlay within the numerical paired-loss margin. Material dispersion and physical mounting remain bench tests. |
| [Wearing geometry](../experiments/wearing-geometry/README.md) | Applied matched rigid poses to the frozen optics and swept the corrected pupil across the patch edge. | Both lenses lost absolute near contrast with tilt. The overlay clipped earlier than the equally cropped reference in several tested poses. |
| [Interface reflectometry](../experiments/interface-reflectometry/README.md) | Calculated thin-film reflectance by gap thickness, fill, wavelength and local incidence. | One green-wavelength air gap gave the same reflectance as ideal contact. The modeled blue channel separated them. A known-gap witness can check the proposed inspection method. |

For original inputs and results, see the [evidence ledger](EVIDENCE.md) and [archives](../archives/).
