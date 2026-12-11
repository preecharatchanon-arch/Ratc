"""Calculate Fresnel interference in a local, parallel carrier-to-patch gap."""
import csv
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
CARRIER_INDEX = 1.586
PATCH_INDEX = 1.414
MEDIA = {"air": 1.000, "water": 1.333, "coupling": 1.460}
GREEN_NM = 587.56
BLUE_NM = 486.13
BAND_NM = np.linspace(450., 650., 1001)
ANGLES_DEG = (0, 20, 35)


def response(gap_nm, wavelength_nm, angle_deg, gap_index):
    """Unpolarized reflectance and transmittance of a lossless film between half-spaces."""
    indices = np.array([CARRIER_INDEX, gap_index, PATCH_INDEX])
    cosine = np.sqrt(1 - (CARRIER_INDEX * np.sin(np.deg2rad(angle_deg)) / indices)**2)
    if not np.isfinite(cosine).all():
        raise ValueError("This screen covers propagating waves only.")
    phase = 2 * np.pi * gap_index * cosine[1] * np.asarray(gap_nm) / wavelength_nm
    results = []
    for admittance in (indices * cosine, indices / cosine):
        left, film, right = admittance
        r01 = (left - film) / (left + film)
        r12 = (film - right) / (film + right)
        phase_round_trip = np.exp(2j * phase)
        denominator = 1 + r01 * r12 * phase_round_trip
        reflected = (r01 + r12 * phase_round_trip) / denominator
        transmitted = ((1 + r01) * (1 + r12) * np.exp(1j * phase) / denominator)
        results.append([abs(reflected)**2, right / left * abs(transmitted)**2])
    return np.mean(results, axis=0)


def cases():
    for medium, index in MEDIA.items():
        for angle in ANGLES_DEG:
            propagation = np.sqrt(index**2 - (CARRIER_INDEX * np.sin(np.deg2rad(angle)))**2)
            period = GREEN_NM / (2 * propagation)
            grid = np.unique([*np.arange(0., 1001., 5.), 2_000., 5_000., 20_000.,
                              period / 2, period])
            direct, _ = response(0, GREEN_NM, angle, index)
            null, _ = response(period, GREEN_NM, angle, index)
            np.testing.assert_allclose(null, direct, atol=1e-13, rtol=0)
            if angle == 0:
                analytic = ((CARRIER_INDEX - PATCH_INDEX) / (CARRIER_INDEX + PATCH_INDEX))**2
                np.testing.assert_allclose(direct, analytic, atol=1e-13, rtol=0)
            spectra, transmission = response(grid[:, None], BAND_NM, angle, index)
            np.testing.assert_allclose(spectra + transmission, 1., atol=2e-14, rtol=0)
            broadband = np.trapezoid(spectra, BAND_NM, axis=1) / np.ptp(BAND_NM)
            sampled_wavelengths = BAND_NM[::2]
            coarse = np.trapezoid(spectra[:, ::2], sampled_wavelengths, axis=1) / np.ptp(BAND_NM)
            assert np.max(abs(coarse - broadband)) < 1e-5
            green, _ = response(grid, GREEN_NM, angle, index)
            blue, _ = response(grid, BLUE_NM, angle, index)
            for i, thickness in enumerate(grid):
                if thickness == period:
                    point = "green_null"
                elif thickness == period / 2:
                    point = "green_quarter_wave"
                else:
                    point = "sweep"
                yield dict(medium=medium, gap_index=index, carrier_incidence_deg=angle,
                           gap_nm=thickness, point=point, direct_contact_r=direct,
                           reflectance_green=green[i], reflectance_blue=blue[i],
                           reflectance_flat_band=broadband[i])


def main():
    rows = list(cases())
    with (ROOT / "gap-results.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Calculated {len(rows)} reflectance cases and verified energy and interference identities.")


if __name__ == "__main__":
    main()
