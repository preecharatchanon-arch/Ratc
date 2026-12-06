"""Recompute complex OTF samples by zero-padded FFT as a separate check."""
import numpy as np
from scipy.ndimage import map_coordinates

from optimize import HELD, WL, WEIGHTS, PICTURE, wave, write
from validation import read_local, frozen


def fft_score(stacks, condition, n):
    bands,tilts=[],[]
    for stack,wl in zip(stacks,WL,strict=True):
        error,tilt,metric,shifts=wave(stack,condition,wl,n)
        pupil=np.zeros((n,n),dtype=np.complex128)
        pupil[metric.mask]=np.exp(1j*metric.phase*error)
        size=2*n
        response=np.fft.ifft2(abs(np.fft.fft2(pupil,s=(size,size)))**2)/metric.count
        r=shifts[:,::-1].T
        transfer=map_coordinates(response.real,r,order=1,mode="grid-wrap",prefilter=False)
        transfer=transfer+1j*map_coordinates(response.imag,r,order=1,mode="grid-wrap",prefilter=False)
        bands.append(transfer)
        tilts.append(tilt)
    phase=2*np.pi*((np.array(tilts)-tilts[1]) @ PICTURE.T)
    return np.abs(WEIGHTS @ (np.array(bands)*np.exp(1j*phase))).reshape(2,4).min(axis=1).mean()


def main():
    stacks=frozen(read_local("selected.csv")[0])
    old={int(r["view"]):float(r["fixed"]) for r in read_local("evaluation.csv")
         if (r["design"],r["subset"],r["grid"],r["status"])==("selected","fresh","129","ok")}
    assert len(old)==len(HELD)
    rows=[]
    for i,v in enumerate(HELD):
        independently=fft_score(stacks,v,129)
        assert abs(old[i]-independently)<1e-11
        rows.append(dict(view=i,direct=old[i],fft=independently,difference=independently-old[i]))
    write("fft-check.csv",rows)


if __name__=="__main__":
    main()
