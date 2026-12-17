"""Verify the immutable, historical package behind the v8.0 frames."""
from hashlib import sha256
def verify_release(root,folder,version):
    assert len(version)==12
    # All modules are independent of the v9 loader and its dictionary.
    original=folder/'original'
    assert {p.name.removesuffix('.raw') for p in original.glob('*.raw')}==set(version)
    for name,digest in version.items():
        assert sha256((original/(name+'.raw')).read_bytes()).hexdigest()==digest,name
    assert sha256((root/'NOVACAS.8xp').read_bytes()).hexdigest()!=version['NOVACAS.8xp']
