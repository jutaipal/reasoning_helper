"""Replay unchanged parent shuffles and score alternative sign choices jointly."""
from dataset import *
import match
import ctypes as ct

if __name__=='__main__':
    out=Path(sys.argv[1])
    g=build('fly')
    nt=g['nt']
    signs=(nt=='acetylcholine').astype('i')-(nt=='gaba').astype('i')
    glu=(nt=='glutamate').astype('i')
    tag=np.column_stack((signs,signs*(g['conf']>=4),signs-glu,signs+glu)).astype('i')
    full=ct.CDLL(str(BASE/'sensitivity.so'))
    full.alt.argtypes=match.lib.score.argtypes+[match.A]
    full.alt.restype=None
    match.lib.score=lambda *args:full.alt(*args,tag)
    match.names=['balance','assigned','high','glu_minus','glu_plus']
    loc=out/'signs'
    loc.mkdir(exist_ok=True)
    match.analyse('fly',loc)
    with np.load(loc/'fly_draws.npz') as z,np.load(out/'fly_draws.npz') as ref:
        for k in ['changes','accepted']:np.testing.assert_array_equal(z[k],ref[k])
        np.testing.assert_array_equal(z['null'][...,:2],ref['null'][...,[2,4]])
        np.testing.assert_array_equal(z['observed'][0],[324,19,17,50,76])
