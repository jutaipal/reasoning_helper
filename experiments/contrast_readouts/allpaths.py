"""Additional, post-selection tests with the same frozen graphs, hub and proposals."""
import match
from dataset import *
import ctypes as ct
# Point the scorer at the more stringent predicates within this separate process.
if __name__=='__main__':
    full=ct.CDLL(str(BASE/'allpaths.so'))
    full.fullscore.argtypes=match.lib.score.argtypes
    full.fullscore.restype=None
    match.lib.score=full.fullscore
    match.names=['coherent','isolated','all_ordered','both_needed','both_and_sign_needed']
    out=Path(sys.argv[1])
    (out/'paths').mkdir(exist_ok=True)
    for key in ['worm','fly']:
        match.analyse(key,out/'paths')
        with np.load(out/'paths'/(key+'_draws.npz')) as z,np.load(out/(key+'_draws.npz')) as ref:
            for k in ['changes','accepted']:np.testing.assert_array_equal(z[k],ref[k])
            assert (z['null'][...,0]<=ref['null'][...,7]).all()
            assert (z['null'][...,4]<=z['null'][...,3]).all()
            assert (z['null'][...,3]<=z['null'][...,2]).all()
            assert (z['null'][...,1]<=z['null'][...,4]).all()
