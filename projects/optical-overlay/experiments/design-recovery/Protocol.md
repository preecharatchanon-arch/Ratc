# Design recovery methods

The goal is fixed-focus contrast near the modeled spectacle reference, with stable correction when the overlay is reseated. The baseline uses the frozen four exit-surface designs from the reusable-interface study at −5 D and −9 D sphere, each with −1 D cylinder.

## Near focus

- Reevaluate the archived through-focus curves at the peak of the numerical spectacle reference for each view. Use that same receiver focus for both designs. Separately retain each design's own peak.
- Apply first-order vergence propagation through all interfaces and gaps. Compare the resulting two principal curvatures at the pupil with finite-pupil wavefront fits. Use a 0.5 mm pupil for the paraxial convergence check and 5 mm for the larger-pupil diagnostic. The 0.5 mm pupil is a numerical convergence control.
- In the optical offset screen, change vertex power by −0.15 to +0.15 D in 0.05 D steps at the original vertex plane. Separately change the radial fourth-order exit sag by −12 to +12 µm at 12 mm radius while preserving central power. All optics use the original fixed receiver and the same three wavelengths. Require at least +0.050 centered near-view gain and no paired decline greater than 0.020 in the eight compared views. This is a numerical screen and contains no wearer-specific prescription recommendation.
- In the geometry intervention, shift the complete overlay stack within ±3 mm relative to the fixed eye pivot. Adjust the last surface's two vertex curvatures to preserve the nominal green-line infinity correction at the pupil plane. Select one shift using only the reference's mean paraxial pupil vergence at 325 mm. Trace the fitted optics at the same fixed receiver as the reference. The independent challenge includes 305 and 365 mm near views, off-axis views and distance views. A centered improvement is insufficient on its own. Record losses, coverage, and power at the moved rear vertex as well as the invariant paraxial pupil correction.

- At each selected spacing, refit the four exit-surface terms with a regularized linearized monochromatic Hessian fit. Use 14 development views and rank trial steps by the median contrast when the paired floor is satisfied. If none meet the floor, retain the least-worst variant for diagnosis. Reevaluate at 97 and 129 points on the spacing views, with the 325 mm matching view labeled separately from the independent challenge.

## Bending

Compare the published equal-curvature response with an alternative deformation that adds the full entrance sag displacement to the exit at the same X,Y points. The latter keeps **axial thickness** exactly fixed. Both approaches share nominal centering, a 20 µm filled interface, index 1.46, full entrance conformance and the same 78/80/82 mm carriers. Test two grids and four views. For the equal-axial-displacement model also check signed offsets of 0.25, 0.50 and 1.00 mm at the finer grid. The two transformations represent kinematic bounds. They do not model thickness measured normal to the surface, elastic stress, slip, viscoelastic recovery or wash cycles.

## References

- [Jalie, Modern spectacle lens design](https://doi.org/10.1111/cxo.12930) discusses oblique astigmatism and mean oblique error in spectacle lenses.
- [Atchison and Charman, An accommodating schematic eye](https://doi.org/10.1111/opo.13406) gives a stronger reference for future receiver and accommodation cross-checks. The computations here still use the archived idealized receiver.
- [Reusable interface protocol](../reusable-interface/Protocol.md) defines the previous mount and numerical reference.
