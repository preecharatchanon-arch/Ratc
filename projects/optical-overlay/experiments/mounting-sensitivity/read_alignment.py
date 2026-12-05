"""Convert marked fiducial pixel coordinates into dry-insertion shifts and rotation."""
import argparse
import csv
from pathlib import Path
import math
import numpy as np

MARKS = ('left', 'right', 'top', 'bottom')
FIELDS = [f'{mark}_{coord}_px' for mark in MARKS for coord in ('x','y')]

def geometry(row):
    pts = np.array([[float(row[f'{mark}_x_px']),-float(row[f'{mark}_y_px'])] for mark in MARKS])
    if not np.all(np.isfinite(pts)):
        raise ValueError('Fiducials must be finite.')
    l,r,u,b=pts
    h,v=r-l,u-b
    sh,sv=np.linalg.norm(h),np.linalg.norm(v)
    if min(sh,sv)<1:
        raise ValueError('Fiducials overlap.')
    directions=h/sh+np.array([v[1],-v[0]])/sv
    if np.linalg.norm(directions)<1e-6:
        raise ValueError('Check fiducial identities.')
    return pts.mean(axis=0), math.atan2(directions[1],directions[0]), (sh+sv)/48., (sh/sv)

def measure(rows):
    ref_center,ref_angle,pixels_per_mm,ref_aspect=geometry(rows[0])
    for row in rows:
        ctr,a,scale,aspect=geometry(row)
        deg=math.degrees((a-ref_angle+math.pi)%(2*math.pi)-math.pi)
        dx,dy=(ctr-ref_center)/pixels_per_mm
        yield dict(cycle=row['cycle'],dx_mm=dx,dy_mm=dy,radial_shift_mm=math.hypot(dx,dy),
                   rotation_delta_deg=deg,magnification_change_pct=(scale/pixels_per_mm-1)*100,
                   fiducial_aspect_change_pct=(aspect/ref_aspect-1)*100)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('input',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    with args.input.open() as f:
        rows=[r for r in csv.DictReader(f) if all(r[k].strip() for k in FIELDS)]
    if not rows:
        raise SystemExit('Fill all four fiducial coordinates in at least one row.')
    results=list(measure(rows))
    with args.output.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)

if __name__=='__main__':
    main()
