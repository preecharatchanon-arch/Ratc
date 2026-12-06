# Optimized exit surface for the −2 D bench specimen

This profile changes the exit face of the existing test specimen. It retains the 80 mm plano carrier, 79.261 mm contact surface, nominal 20 µm coupling layer, and 38 mm optical aperture. The patch remains 1.050 mm thick on axis. Keep the exit vertex **17.921 mm** from the model pupil-stop plane when reproducing the bench setup. The modeled green-line power remains **−2.020 D** at the rear vertex, which preserves the modeled distance correction at the pupil.

| Exit surface parameter | Original blueprint | Optimized bench surface |
|---|---:|---:|
| Base radius | 56.991705 mm | 56.991705 mm |
| Fourth-order coefficient at normalized radius 12 mm | −3.050508 µm | +0.426335 µm |
| Sixth-order coefficient at normalized radius 12 mm | +1.044552 µm | +0.724019 µm |
| Exit vertex from the carrier front vertex | 3.070 mm | 3.070 mm |
| Axial edge thickness at 19 mm radius | 1.997 mm | 2.013 mm |

Use the original coordinate and sign convention. Add the fourth- and sixth-order departures to the spherical base sag, multiplying the coefficients in millimetres by (r/12)⁴ and (r/12)⁶. The radial export defines both exit profiles over the full aperture. The values describe the nominal **seated** shape. Tool compensation and the free-state shape require actual material and mold measurements. [Radial profiles](radial-profile.csv) · [Original bench blueprint and coordinate convention](../moderate-power-prototype/Bench-Blueprint.md)

## What to measure

1. Measure the green-line index and visible dispersion for the selected material before cutting a compensated tool. The modeled values 1.414 and 50.4 are assumptions. Calibrating the exit radius can restore central power when index varies. The same calibration leaves wavelength dependence unresolved.
2. Make a rigid optical witness for the carrier and fixture. Derive its own sag profile using the actual witness material. Using the silicone profile in a different-index witness changes the optical comparison.
3. Use a measured −2 D spherical spectacle reference and capture center and off-axis images with the same receiver and pupil. Repeat the contrast analysis at fixed receiver focus and through focus. Include a distance view around 20–25° and a near view around 330 mm. Record lens power, alignment, actual stop spacing, haze and ghosting independently.
4. Characterize the flexible sample before cycling. Measure both faces and the contact state when seated. Then compare dry reseating with wash/reseat checkpoints. Track coating damage, surface recovery and retained adhesion. [Wash and reseat protocol](../reusable-interface/Bench-Plan.md)
