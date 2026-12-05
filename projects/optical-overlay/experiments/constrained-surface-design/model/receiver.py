"""Use one independently specified paraxial receiver for all specimens."""
from dataclasses import replace
from itertools import product
import csv
import numpy as np
from scipy.optimize import brentq
from diagnose import (ROOT, TARGET, CASE, BUILD, Mount, Surface, aim, calibrate,
                      controls, lenses, opd, pupil_grid, PupilMTF, stack,
                      vertex_power, write_csv)

REAR_Z = 3.07
PIVOT_Z = 28.
PUPIL_Z = 16.
FREQUENCIES = np.array([20., 45.])
ANGLES = np.arange(4)*np.pi/4
DIRECTIONS = np.column_stack((np.cos(ANGLES), np.sin(ANGLES)))
FOCUS = np.arange(-40, 41)/100
PRIMARY = "400mm_17deg"
DESIGN_CASES = [
    (PRIMARY, 400, 17, 5),
    ("far_0deg", np.inf, 0, 5),
    ("400mm_0deg", 400, 0, 5),
    ("far_17deg", np.inf, 17, 5),
    ("250mm_24deg", 250, 24, 5),
    ("600mm_24deg", 600, 24, 5),
    ("400mm_30deg", 400, 30, 5),
    ("400mm_17deg_small_pupil", 400, 17, 3),
]


def target_curvature(distance):
    source_vergence = 0 if np.isinf(distance) else 1000/(distance-PIVOT_Z+REAR_Z)
    behind_lens = source_vergence-np.array(TARGET)
    return behind_lens/(1+(PUPIL_Z-REAR_Z)*behind_lens/1000)


def lens_family(overlay):
    specimens = {"overlay": overlay, **lenses(overlay)}
    specifications = []
    for radius, n, rear in product((65, 140), (1.49, 1.60), (2., REAR_Z)):
        front = Surface(rear-2.,1/radius,1/radius,1.,n)

        def back(cx,cy):
            return Surface(rear,cx,cy,n,1.)
        axes = tuple(brentq(lambda c: vertex_power([front,back(c,c)],i)-target,0,.06)
                     for i,target in enumerate(TARGET))
        specimens[f"R{radius}_n{n:.2f}_z{rear:.2f}"] = [front,back(*axes)]
    angle = np.linspace(0, 2*np.pi, 144, endpoint=False)
    points = (np.linspace(0, 19, 32)[:,None,None] *
              np.column_stack((np.cos(angle), np.sin(angle)))[None,:,:]).reshape(-1,2)
    for label,lens in specimens.items():
        minimum = min(np.min(b.geometry(points)[0]-a.geometry(points)[0])
                      for a,b in zip(lens,lens[1:]))
        assert minimum > 0, (label,minimum)
        raw = [*lens[:-1],lens[-1].surface.base] if label=="overlay" else lens
        powers = [vertex_power(raw,i) for i in range(2)]
        assert max(abs(np.array(powers)-TARGET)) < 1e-7
        specifications.append(dict(specimen=label, front_radius_mm=1/raw[0].cx,
                                   front_z_mm=raw[0].z, rear_z_mm=raw[-1].z,
                                   front_material_index=raw[0].n1,
                                   rear_rx_x_d=powers[0], rear_rx_y_d=powers[1],
                                   minimum_layer_thickness_mm=minimum))
    write_csv("reference_spec.csv",specifications)
    return specimens


def pupil_phase(lens, case, xy, name):
    if name=="overlay":
        trace,footprint = opd(lens,case,xy)
        coverage = float(np.mean(np.linalg.norm(footprint,axis=1) <= BUILD.diameter/2))
    else:
        trace,footprint = aim(lens,case,coordinates=xy,path=True)
        coverage = float(np.mean(np.linalg.norm(footprint,axis=1) <= 19))
    quadratic = np.sum(xy**2*target_curvature(case.distance),axis=1)/2000
    return trace-quadratic,coverage


def remove_tilt_and_measure(xy,w):
    x,y = xy.T
    design = np.column_stack((np.ones(len(x)),x,y,x*x/2000,x*y/1000,y*y/2000))
    coefficient = np.linalg.lstsq(design,w,rcond=None)[0]
    h = np.array([[coefficient[3],coefficient[4]],[coefficient[4],coefficient[5]]])
    plane = design[:,:3] @ np.linalg.lstsq(design[:,:3],w,rcond=None)[0]
    higher = w-design@coefficient
    return w-plane,h,float(np.std(higher)*1000)


def ray_phase_check(lens,case):
    # Eikonal derivative at the pupil must equal the transverse optical momentum.
    step = .004
    coords = np.array([[0.,0.],[step,0.],[-step,0.],[0.,step],[0.,-step]])
    path,_ = aim(lens,case,coordinates=coords,path=True)
    _, axes, _, rays, _ = aim(lens,case,coordinates=coords)
    gradient = np.array([path[1]-path[2],path[3]-path[4]])/(2*step)
    error = np.max(abs(gradient-rays[0]@axes))
    assert error < 5e-7, error
    return error, rays[0]@axes


def point_spread(w,metric,diameter,wavelength):
    # Centered PSF after removal of tilt, intensity relative to diffraction peak.
    p = np.zeros(metric.mask.shape,dtype=complex)
    p[metric.mask] = np.exp(1j*metric.phase*w)
    size = 1024
    image = np.fft.fftshift(abs(np.fft.fft2(p,s=(size,size)))**2)/metric.count**2
    pixel = wavelength*1e-6/((diameter/(metric.n-1))*size)*180/np.pi*60
    centre = size//2
    roi = np.arange(-48,49)
    return image[np.ix_(centre+roi,centre+roi)], roi*pixel


def run(specimens):
    summary, curves = [],[]
    psfs = {}
    ray_errors = []
    for name,distance,gaze,pupil in DESIGN_CASES:
        case = replace(CASE,distance=distance,field=gaze,pupil=pupil)
        for n in ((97,129) if name==PRIMARY else (97,)):
            xy,mask = pupil_grid(n,pupil)
            metric = PupilMTF(xy,mask,case.wavelength)
            cutoff = pupil/(case.wavelength*1e-6)*np.pi/180
            frac = FREQUENCIES/cutoff
            shifts = ((n-1)*frac[:,None,None]*DIRECTIONS[None,:,:]).reshape(-1,2)
            z = np.zeros(len(xy))
            ideal = 2/np.pi*(np.arccos(frac)-frac*np.sqrt(1-frac**2))
            ideal_scores = metric.samples(z,shifts)[0].reshape(2,4).min(axis=1)
            assert np.max(abs(ideal-ideal_scores)) < .005
            tilt = xy @ np.array([.003,-.002])
            assert np.max(abs(metric.samples(tilt,shifts)-metric.samples(z,shifts))) < 1e-12
            print(f"{name} n={n}: ideal {ideal_scores}",flush=True)
            for label,lens in specimens.items():
                wave,coverage = pupil_phase(lens,case,xy,label)
                row = dict(case=name,grid=n,specimen=label,coverage=coverage)
                if coverage < 1:
                    summary.append(dict(row,status="clipped"))
                    continue
                residual,h,higher = remove_tilt_and_measure(xy,wave)
                error,position = ray_phase_check(lens,case)
                ray_errors.append(error)
                values = np.linalg.eigvalsh(h)
                curve = metric.samples(residual,shifts,FOCUS).reshape(-1,2,4).min(axis=2)
                score = curve.mean(axis=1)
                k, zero = int(np.argmax(score)), len(FOCUS)//2
                status = "boundary" if k in (0,len(FOCUS)-1) else "ok"
                summary.append(dict(row,status=status,fixed=score[zero],best=score[k],
                                    best_d=FOCUS[k],fixed_20=curve[zero,0],fixed_45=curve[zero,1],
                                    best_20=curve[k,0],best_45=curve[k,1],
                                    h_xx_d=h[0,0],h_yy_d=h[1,1],h_xy_d=h[0,1],
                                    h_mean_d=values.mean(),h_meridional_difference_d=np.ptp(values),
                                    higher_rms_um=higher,chief_x_mrad=position[0]*1000,
                                    chief_y_mrad=position[1]*1000))
                if name==PRIMARY and n==129:
                    curves.extend(dict(specimen=label,added_curvature_d=d,mtf20=a,mtf45=b,score=s)
                                  for d,(a,b),s in zip(FOCUS,curve,score))
                    if label in ("overlay","legacy","matched_rear","distinct_meniscus"):
                        psf,axis = point_spread(residual,metric,pupil,case.wavelength)
                        psfs[label] = psf
                        psfs["axis_arcmin"] = axis
    write_csv("receiver_summary.csv",summary)
    write_csv("principal_sweep.csv",curves)
    np.savez_compressed(ROOT/"principal_psf.npz",**psfs)
    print(f"Max eikonal vs ray gradient error: {max(ray_errors):.3g}")
    principal = {(r["grid"],r["specimen"]):r for r in summary if r["case"]==PRIMARY}
    for field,limit in (("fixed",.005),("best",.005),("best_d",.0100001),
                        ("h_mean_d",.01),("h_meridional_difference_d",.01)):
        err = max(abs(principal[97,label][field]-principal[129,label][field]) for label in specimens)
        assert err < limit, (field,err)
        print(f"Grid max change in {field}: {err:.6g}")
    comparisons = []
    for name,_,_,_ in DESIGN_CASES:
        select = [r for r in summary if r["case"]==name and r["grid"]==(129 if name==PRIMARY else 97)]
        film = next(r for r in select if r["specimen"]=="overlay")
        if film["status"]!="ok":
            continue
        shifts = []
        for ref in select:
            if ref["specimen"]=="overlay" or ref["status"]!="ok":
                continue
            delta = film["best_d"]-ref["best_d"]
            shifts.append(delta)
            comparisons.append(dict(case=name,reference=ref["specimen"],
                                    overlay_minus_ref_best_focus_d=delta,
                                    overlay_minus_ref_fixed_mtf=film["fixed"]-ref["fixed"],
                                    overlay_minus_ref_best_mtf=film["best"]-ref["best"]))
        print(f"{name}: overlay focus {film['best_d']:+.2f}; relative focus range "
              f"[{min(shifts):+.2f}, {max(shifts):+.2f}] D")
    write_csv("paired_receiver.csv",comparisons)


def main():
    controls()
    with (ROOT/"legacy"/"mounting_surface_coefficients.csv").open() as f:
        coeff = next(r for r in csv.DictReader(f)
                     if r["rx"]=="minus2_cyl_minus1" and r["profile"]=="V4 freeform")
    values = np.array([float(coeff[k])/1000 for k in
                       ("a4_um","a6_um","xy4_aniso_um","xy4_cross_um")])
    overlay = stack(calibrate(BUILD,TARGET),values,CASE,Mount())
    run(lens_family(overlay))


if __name__ == "__main__":
    main()
