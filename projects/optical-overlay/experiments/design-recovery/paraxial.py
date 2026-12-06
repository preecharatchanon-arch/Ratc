"""Check whether finite-conjugate paraxial transfer explains the near-focus offset."""
import numpy as np

from recovery import design, Mount, stack, write
from analyze import read
from reference_model import surfaces
from screen import WL, PUPIL_Z, REAR_Z, PIVOT_Z, grid, at_case, aimed_paths, specimens


def vergence(form, distance):
    """Propagate reduced slope per ray height to the nominal pupil plane."""
    value = np.zeros(2) if np.isinf(distance) else np.full(2, 1/(distance-PIVOT_Z+form[0].z))
    previous = form[0].z
    for surface in form:
        value /= 1+(surface.z-previous)*value/surface.n0
        vertex = getattr(surface, "base", surface)
        value -= (surface.n1-surface.n0)*np.array([vertex.cx,vertex.cy])
        previous = surface.z
    return 1000*value/(1+(PUPIL_Z-previous)*value)


def wave_fit(form, targets, distance, wavelength, pupil):
    view = (distance, 0, 0, pupil)
    case = at_case(view, wavelength)
    xy, *_ = grid(97, pupil, wavelength)
    path, inside, _ = aimed_paths(form,case,xy,True)
    assert inside.all()
    obj = 0 if np.isinf(distance) else 1000/(distance-PIVOT_Z+REAR_Z)
    after = obj-np.array(targets)
    common = after/(1+(PUPIL_Z-REAR_Z)*after/1000)
    x, y = xy.T
    basis = np.column_stack((np.ones(len(x)), x, y, x*x/2000, y*y/2000))
    fit = np.linalg.lstsq(basis,path-(xy**2 @ common)/2000,rcond=None)[0]
    return vergence(form,distance)-common, fit[3:]


def main():
    result = []
    near = (np.inf, 325., 500.)
    for record in read("reference_selection.csv"):
        sphere = int(record["sphere_d"])
        ref = next(s for s in specimens(sphere) if s.name == record["design"])
        coefficient = np.array([float(record[k]) for k in ("a4_um","a6_um","anisotropic_um","cross_um")])/1000
        tested = [(ref,surfaces(ref,ref.calibrate(),coefficient))]
        for arch in (0,2):
            specimen,_ = design(sphere,arch)
            tested.append((specimen,[stack(Mount(sphere,arch,2,0,0.,0.),i) for i in range(3)]))
        for specimen, stacks in tested:
            for wl,form in zip(WL,stacks,strict=True):
                for distance in near:
                    small, traced_small = wave_fit(form,specimen.targets,distance,wl,.5)
                    assert np.max(abs(small-traced_small)) < .0015
                    paraxial, traced = wave_fit(form,specimen.targets,distance,wl,5)
                    result.append(dict(sphere=sphere, design=specimen.name, distance_mm=distance,
                                       wavelength_nm=wl, paraxial_mean_d=np.mean(paraxial),
                                       traced_mean_d=np.mean(traced), differential_d=np.mean(traced-paraxial),
                                       traced_small_mean_d=np.mean(traced_small)))
    write("focus_diagnosis.csv", result)


if __name__ == "__main__":
    main()
