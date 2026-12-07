# Moderate-power bench prototype

The [current lab handoff](../contrast-optimization/Engineering-Note.md) gives the optimized exit surface. Use this page for the carrier, datum and fixture geometry. Its exit coefficients and edge thickness describe the original specimen.

**Specimen:** removable, rear-mounted, spherical corrective patch on a matched plano carrier. The target is a −2.00 D equivalent correction at the model's distance pupil plane. Use the assembly as an optical laboratory specimen. Fit and verification for a person would require separate professional assessment.

![Dimensioned cross-section of the carrier, modeled coupling layer and corrective patch](bench-section.svg)

## Nominal optical geometry

All axial coordinates in the fabrication profile are in millimetres from the front vertex of the carrier. Positive Z points toward the bench receiver. The clear optical diameter is **38.00 mm**. Mechanical edge allowance, a tab or any retaining features belong outside this aperture and need an independent lab drawing.

| Item | Nominal value | How it is used |
|---|---:|---|
| Carrier front radius | 80.000 mm | Front spherical surface |
| Carrier rear radius | 79.261 mm | Rear spherical surface, chosen for a plano carrier in air in the green-line model |
| Carrier center thickness | 2.000 mm | From front vertex to rear vertex |
| Seated coupling layer | 0.020 mm axial | Assumed filled layer of index 1.460, with matching nominal curvatures on either side |
| Patch contact radius | 79.261 mm | Spherical entrance face |
| Patch center / rim thickness | 1.050 / 1.997 mm | Nominal axial thicknesses at the center and at 19 mm radius |
| Patch exit base radius | 56.992 mm | The two departure terms below modify this base |
| Exit departure at normalized radius 12 mm | (a_4=-3.050508) µm, (a_6=+1.044552) µm | Polynomial coefficients, not the edge departure at 19 mm |
| Patch exit vertex to pupil-stop plane | 17.921 mm | Bench spacing measured from the patch exit vertex |
| Assembled modeled rear-vertex power | −2.020 D | Green-line value at the moved rear vertex. Equivalent to −2.000 D in the nominal reference-plane model at distance |

The rotationally symmetric profile is `z(r) = z_vertex + c·r² / (1 + sqrt(1 − c²·r²)) + a4·(r/12)^4 + a6·(r/12)^6`, where `c = 1/R`, all lengths are in mm and `r` runs to 19 mm. Use the full coefficients and sampled coordinates for the optical drawing. The profile lists the nominal **seated** surfaces. Separate metrology is needed for the free patch before deciding any tool-shape compensation. [Surface prescription](surface-prescription.csv) · [Radial sag table](radial-profile.csv)

## Optical and mechanical prototypes

| Build | Purpose |
|---|---|
| Rigid optical witness | Commission a laboratory optical witness using a characterized material and have its surface prescription recalculated for that material. It tests the carrier, fixture and optical measurement before introducing a flexible interface. The model includes a rigid-like optical control with a separate prescription. |
| Flexible optical sample | Ask an optics laboratory to replicate the profile in a characterized transparent elastomer. Request measured dispersion, molded surface figure, haze and shape recovery. The modeled index is 1.414 at 587.56 nm with assumed Abbe 50.4. A vendor's molding-grade optical silicone is a candidate for characterization. The model does not establish adhesion, optical finish or washability for any commercial grade. |
| Same-prescription reference | Obtain a conventional spherical spectacle lens with measured power and geometry. Set the receiver once with this lens at each declared comparison distance. Capture both samples at the same receiver focus and then record a through-focus series separately. |
| Wash / reseat witness | Retain separate samples for static, dry reseat and cleaned/reseated arms. Add a liquid-only reapplication arm if the attachment method requires liquid. Test bare carrier and attached patch before and after handling. |

### Fixture and metrology

- Hold the carrier by its perimeter in an adjustable cell outside the clear aperture. Use three repeatable perimeter supports, a lateral datum and an external orientation mark; protect the optical faces from contact with the fixture. Register the patch to the carrier with two visible fiducials outside the clear region or with removable marks on a sacrificial bench witness.
- Put the stop and camera on a common rail. Record the stop-to-exit-vertex spacing with the carrier installed. For the corrected-geometry test set **17.921 mm** from the modeled exit vertex. Use independently verified geometry if the lab sample differs from the model.
- Use positions at nominal and ±0.25 mm as an initial mounting diagnostic. Record actual dimensions and lensmeter power with the patch seated. The narrower combined screen used ±0.050 mm carrier front radius, ±0.005 D exit-power error, ±0.20 µm in the 12 mm-normalized quartic coefficient and ±0.125 mm axial placement. The first prototype uses these as sensitivity and metrology targets. The corner results do not establish manufacturing tolerances or uniform surface-sag limits.
- Measure surface sag on the free and seated patch. Verify the metrology resolves the micrometre-scale errors suggested by the screening data. A transmission wavefront measurement, or fixed-focus and through-focus contrast over multiple views, can help separate refocus from residual distortion.
- Compare results at center, at 17°, and through at least two directions near the designed field limit. Record repeated camera shots and remounts. Track pupil coverage, power, fixed-focus contrast, peak through-focus contrast, haze and ghosting separately.
- Record dry reseat and wash/reseat at checkpoints 1, 5, 10 and 25. Keep sample identifiers, failed seating attempts, bubbles, residue and any coating changes in the record. Use one material-approved cleaning method, agreed with the laboratory in advance. Do not infer long-term durability from this pilot.

The outer patch can use a washable attachment design only after the rigid witness establishes that the optical geometry and bench are repeatable. A poor rigid comparison calls for rechecking the optical design before testing flexible materials. A strong rigid comparison followed by flexible mounting losses directs the next iteration to material and contact mechanics. [Detailed wash study](../reusable-interface/Bench-Plan.md)

[Dow optical silicone classes and typical data](https://www.dow.com/documents/11/11-3884-01-dow-optical-silicones-presentation.pdf) · [Hydrotac handling comparison](https://optx2020.com/faqs/)
