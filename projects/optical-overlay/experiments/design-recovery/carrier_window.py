"""Test tighter carrier matching under the equal-axial-sag deformation."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product

from recovery import bend_trial, write

RADIUS_OFFSETS = (-1.,-.5,-.25,.25,.5,1.)


def main():
    tasks = [(s,a,d,"equal_sag",129) for s,a,d in product((-5,-9),(0,2),RADIUS_OFFSETS)]
    with ProcessPoolExecutor(max_workers=5) as pool:
        outputs=list(pool.map(bend_trial,tasks))
    write("carrier_window.csv",[r for rows in outputs for r in rows])


if __name__=="__main__":
    main()
