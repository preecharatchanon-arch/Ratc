"""Render the current spherical bench design from released CSV files."""
import csv
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "experiments" / "contrast-optimization"
OUTPUT = ROOT / "visual" / "prototype-viewer.html"


def read(name):
    with (STUDY / name).open(newline="") as stream:
        return list(csv.DictReader(stream))


def svg_path(radius, values, x, y):
    return " ".join(f'{command}{x(r):.3f} {y(z):.3f}'
                    for command, r, z in zip("M" + "L" * (len(radius) - 1), radius, values, strict=True))


def surfaces():
    rows = read("radial-profile.csv")
    radius = [float(row["r_mm"]) for row in rows]
    assert radius[0] == 0 and radius[-1] == 19
    contact = [float(row["contact_z_mm"]) for row in rows]
    before = [float(row["prior_exit_z_mm"]) for row in rows]
    after = [float(row["optimized_exit_z_mm"]) for row in rows]
    difference = [float(row["change_um"]) for row in rows]
    assert all(abs((b - a) * 1000 - d) < 1e-8 for a, b, d in zip(before, after, difference))
    # Section axes use different physical scales. The sag plot reads the actual differences directly.
    signed = [-r for r in reversed(radius[1:])] + radius
    mirrored = lambda values: list(reversed(values[1:])) + values
    left_x = lambda r: 180 + r * 7.35
    left_y = lambda z: 173 - (z - 2) * 31
    right_x = lambda r: 41 + r * 14.7
    right_y = lambda z: 172 - z * 8.25
    entrance = svg_path(signed, mirrored(contact), left_x, left_y)
    old = svg_path(signed, mirrored(before), left_x, left_y)
    new = svg_path(signed, mirrored(after), left_x, left_y)
    fill = new + " " + svg_path(list(reversed(signed)), list(reversed(mirrored(contact))),
                                left_x, left_y).replace("M", "L", 1) + " Z"
    curve = svg_path(radius, difference, right_x, right_y)
    return {
        "SECTION": f'<path d="{fill}" fill="#deeee9"/>'
                   f'<path d="{entrance}" class="contact"/><path d="{old}" class="original"/>'
                   f'<path d="{new}" class="optimized"/>',
        "SAG": f'<path d="{curve}" class="optimized"/>'
               f'<circle cx="{right_x(radius[-1]):.3f}" cy="{right_y(difference[-1]):.3f}" r="4" fill="#096b60"/>',
        "EDGE_CHANGE": f"{difference[-1]:+.1f}",
        "EDGE_THICKNESS": f'{float(rows[-1]["optimized_axial_thickness_mm"]):.3f}',
    }


def evaluation():
    cases = {}
    for row in read("evaluation.csv"):
        if row["grid"] == "129" and row["subset"] == "fresh":
            key = int(row["view"])
            assert row["design"] not in cases.setdefault(key, {})
            cases[key][row["design"]] = row

    options, table_rows, gaps = [], [], []
    fields = ("distance_mm", "gaze_deg", "azimuth_deg", "pupil_mm")
    for index, values in sorted(cases.items()):
        original, optimized, reference = (values[key] for key in ("blueprint", "selected", "reoptimized_reference"))
        assert all(row["status"] == "ok" and float(row["coverage"]) == 1 for row in (original, optimized, reference))
        assert len({tuple(row[key] for key in fields) for row in (original, optimized, reference)}) == 1
        scores = [float(row["fixed"]) for row in (original, optimized, reference)]
        gap = scores[1] - scores[2]
        gaps.append(gap)
        distance, gaze, azimuth, pupil = [float(reference[key]) for key in fields]
        location = "Infinity" if distance == float("inf") else f"{distance:g} mm"
        label = f"{location} · {gaze:g}° gaze · {pupil:g} mm pupil"
        options.append(f'<option value="{index}">{index + 1}. {escape(label)}</option>')
        line = [str(index + 1), location, f"{gaze:g}°", f"{pupil:g} mm",
                *(f"{score:.3f}" for score in scores), f"{gap:+.5f}"]
        table_rows.append(f'<tr id="case-{index}" data-condition="{escape(label, quote=True)}" '
                          f'data-azimuth="{azimuth:g}" data-scores="{",".join(map(str, scores))}">'
                          + f'<th scope="row">{line[0]}</th>'
                          + "".join(f"<td>{escape(value)}</td>" for value in line[1:]) + "</tr>")

    audit = next(row for row in read("refined-comparison.csv") if row["grid"] == "129" and row["subset"] == "fresh")
    assert len(cases) == int(audit["total"]) == int(audit["compared"]) == 12
    worst = min(range(len(gaps)), key=gaps.__getitem__)
    assert worst == int(audit["worst_view"]) and abs(gaps[worst] - float(audit["worst_gap"])) < 1e-12
    return dict(OPTIONS="".join(options), TABLE_ROWS="\n".join(table_rows),
                WORST_INDEX=str(worst), WORST_GAP=f"{-gaps[worst]:.5f}")


def main():
    template = Path(__file__).with_name("prototype-viewer.template.html").read_text()
    for key, value in (surfaces() | evaluation()).items():
        marker = f"@@{key}@@"
        assert template.count(marker) == 1
        template = template.replace(marker, value)
    assert "@@" not in template
    OUTPUT.write_text(template)


if __name__ == "__main__":
    main()
