# Optimized exit surface for the −2 D bench specimen

This is the current nominal optical specification for a removable spherical **−2.00 D bench specimen**. The correction is defined at the model’s distance pupil plane. A physical sample still needs material characterization, fabrication and measurement.

| Assembly parameter | Nominal value |
|---|---:|
| Clear optical aperture | 38.000 mm |
| Plano carrier front / rear radius | 80.000 / 79.261 mm |
| Carrier axial thickness at center | 2.000 mm |
| Modeled coupling layer at center | 0.020 mm, index 1.460 |
| Patch entrance radius / axial thickness at center | 79.261 / 1.050 mm |
| Patch exit vertex to model pupil-stop plane | 17.921 mm |
| Modeled green-line rear-vertex power | −2.020 D |

The carrier’s front vertex defines the axial datum. Positive axial coordinates point toward the receiver. Use the optimized column and radial profile for the exit face. The original blueprint provides the assembly and fixture geometry.

| Exit surface parameter | Original blueprint | Optimized bench surface |
|---|---:|---:|
| Base radius | 56.991705 mm | 56.991705 mm |
| Fourth-order coefficient at normalized radius 12 mm | −3.050508 µm | +0.426335 µm |
| Sixth-order coefficient at normalized radius 12 mm | +1.044552 µm | +0.724019 µm |
| Exit vertex from the carrier front vertex | 3.070 mm | 3.070 mm |
| Axial edge thickness at 19 mm radius | 1.997 mm | 2.013 mm |

Use the original coordinate and sign convention. Add the fourth- and sixth-order departures to the spherical base sag, multiplying the coefficients in millimetres by (r/12)⁴ and (r/12)⁶. The radial export defines both exit profiles over the full aperture. The values describe the nominal **seated** shape. Tool compensation and the free-state shape require actual material and mold measurements. [Radial profiles](radial-profile.csv) · [Original bench blueprint and coordinate convention](../moderate-power-prototype/Bench-Blueprint.md)

## First lab measurements

1. Measure the green-line index and visible dispersion for the selected material before cutting a compensated tool. The modeled values 1.414 and 50.4 are assumptions. The simulated material sweep found that recalibrating the exit radius could restore central power while a change in dispersion still reduced contrast.
2. Make a rigid optical witness for the carrier and fixture. Derive its own sag profile using the actual witness material. Using the silicone profile in a different-index witness changes the optical comparison.
3. Use a measured −2 D spherical spectacle reference and capture center and off-axis images with the same receiver and pupil. Repeat the contrast analysis at fixed receiver focus and through focus. Include both sides at 20–25° distance gaze and a centered view at approximately 330 mm from the modeled rotation pivot. Record lens power, alignment, actual stop spacing, haze and ghosting independently.
4. Characterize the flexible sample before cycling. Measure both faces and the contact state when seated. Repeat after dry reseating, then compare with the wash/reseat checkpoints. Track coating damage, surface recovery and retained adhesion. [Wash and reseat protocol](../reusable-interface/Bench-Plan.md)

[Measurement sequence and controls](../../docs/MEASUREMENT.md) · [Latest optical and tolerance results](README.md) · [Local shape-error simulation](local-figure.md)
