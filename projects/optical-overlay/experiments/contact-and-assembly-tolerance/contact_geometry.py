"""Geometric limits for fitting a nominal film against differently curved bases."""
import numpy as np
from sensitivity import LEVELS, V10, vary, shape, save, vertex_power


def sag(r, radius):
    return r*r/(radius+np.sqrt(radius*radius-r*r))


def matrix_power(raw,axis):
    total=np.eye(2)
    for i,s in enumerate(raw):
        if i:
            total=np.array([[1,(s.z-raw[i-1].z)/s.n0],[0,1]])@total
        c=s.cx if axis==0 else s.cy
        total=np.array([[1,0],[-c*(s.n1-s.n0),1]])@total
    return -1000*total[1,0]/total[0,0]


def surfaces(p):
    s=shape(p)
    return s[:3]+[s[3].surface.base]


def main():
    r=np.linspace(0,19,2001)
    base=surfaces(V10)
    r0=1/base[1].cx
    rows=[]
    for dr in sorted([0,*LEVELS["radius"],*(-np.array(LEVELS["radius"]))]):
        p,_=vary(radius=dr)
        a=surfaces(p)
        rr=1/a[1].cx
        h=.02+sag(r,r0)-sag(r,rr)
        lift=.02-np.min(h)
        arc=np.arcsin(r[-1]/rr)*rr
        arc0=np.arcsin(r[-1]/r0)*r0
        calibrated,_=vary(radius_cal=dr)
        uncal=[matrix_power(a,i) for i in (0,1)]
        calraw=surfaces(calibrated)
        cal=[matrix_power(calraw,i) for i in (0,1)]
        for j in (0,1):
            assert abs(uncal[j]-vertex_power(a,j))<1e-10
            assert abs(cal[j]-vertex_power(calraw,j))<1e-10
        rows.append(dict(delta_front_radius_mm=dr,actual_contact_radius_mm=rr,
                         edge_mismatch_um=1000*(h[-1]-h[0]),
                         center_anchored_min_gap_um=1000*min(h),
                         lift_for_20um_clearance_um=1000*lift,
                         floated_center_gap_um=1000*(h[0]+lift),
                         floated_edge_gap_um=1000*(h[-1]+lift),
                         edge_arc_length_change_pct=100*(arc/arc0-1),
                         frozen_power_x_d=uncal[0],frozen_power_y_d=uncal[1],
                         calibrated_power_x_d=cal[0],calibrated_power_y_d=cal[1]))
    save("contact_geometry.csv",rows)


if __name__=="__main__":
    main()
