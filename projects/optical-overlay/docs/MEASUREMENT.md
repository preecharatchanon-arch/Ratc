# Bench measurement plan

The first goal is to distinguish an optical change caused by seating or carrier curvature from drift in the camera setup. Use one carrier with known curvature, one overlay and one reference lens with the same nominal prescription.

1. **Record the optical geometry.** Measure both principal powers, cylinder axis and prism with a lensmeter. Record the front and back carrier radii, lens thickness, lens-to-aperture distance and the position of the overlay. A camera and planar fiducials can estimate reseating pose. Measuring sag or gap on the curved assembly needs a calibrated method that resolves the expected surface differences.
2. **Measure repeatability before moving the sample.** Hold the target, camera, lighting, aperture and distance fixed. Record several images with the optic stationary. Save the raw images and camera settings. If using a screen as a target, check whether pixel aliasing or camera processing changes the score. Use a suitable bench target if those effects dominate.
3. **Separate focus shift from remaining blur.** Record center and oblique views at declared directions, such as 17° and 30°. Capture each condition once at a shared reference focus and again through focus. Compare with the reference optic under the same conditions. Keep optical power and prism alongside the contrast scores.
4. **Separate reseating from washing.** When samples are available, compare dry removal and reseating with removal, washing and reseating after drying. Match the cycle counts and post-seating measurement conditions. Record pose, power, contrast, visible bubbles, haze and ghost images for each sample and cycle.

If restoring the measured pose restores contrast, investigate registration. If the pose returns but power shifts, inspect the curvature and contact gap. Contrast loss with stable power and pose calls for a separate check for flare, scatter or ghosting. [Assembly data and model assumptions](../experiments/contact-and-assembly-tolerance/README.md) · [Original Thai measurement plan](../experiments/contact-and-assembly-tolerance/Measurement-Plan-TH.md)

## Alignment tool

Download the [offline alignment bench](../experiments/seating-tolerance/AlignmentBench.html) and open it in a browser. The Thai-language tool accepts camera images with planar fiducials, uses the first image as a reference and exports in-plane shift and rotation. Its synthetic-image check exercises the registration calculation. Real repeatability depends on camera stability, calibration and the fiducial measurements. Use a separate instrument for power and a calibrated method for curved-surface gap or sag.
