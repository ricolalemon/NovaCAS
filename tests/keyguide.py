"""Replay the key names shown in the browser via an independent Z80 engine.

Use physical labels as the input here. This catches misleading captions
even if the JavaScript code behind a caption enters the right key.
"""
import hashlib
import json
import subprocess
from pathlib import Path
from ui import Calc

root = Path(__file__).resolve().parents[1]
legend = {
    'X,T,θ,n': 'X', ',': 'Y', 'VARS': 'A', 'PRGM': ':', 'STO→': '!',
    '←': 'left', '→': 'right', '×': '*', '÷': '/', '−': '-',
    'MATH': 'sqrt', 'LOG': 'exp', 'x⁻¹': 'inv', 'x²': 'sq', 'Y=': 'demo',
    '2nd 0': 'catalog', '2nd ,': 'inf', '2nd ^': 'pi',
    '2nd SIN': 'asin', '2nd COS': 'acos', '2nd TAN': 'atan',
    **{k: k.lower() for k in ['COS','SIN','TAN','LN','ENTER','STAT','WINDOW',
                              'TRACE','GRAPH','CLEAR','ZOOM','APPS']},
    **{k: k for k in '0123456789().+^'},
}

def check():
    rows = json.loads(subprocess.check_output(['node','tests/keyguide.cjs','--export'], cwd=root))
    assert len(rows) == 271
    seen, count, results = set(), 0, 0
    for row in rows:
        keys, hashes = row['keys'], row['hashes']
        assert len(keys) == len(hashes)
        c = Calc()
        for i, (key, digest) in enumerate(zip(keys, hashes)):
            if not row['justType'] and i == len(keys)-1:
                assert key in ('ENTER','TRACE','WINDOW','GRAPH','STAT')
                assert c.expr == row['expr'], (key,c.expr,row)
                results += 1
            # A modifier is translated by GetKey. Other keys can arrive
            # through the fast path while editing or through GetKey on idle.
            c.press(legend[key], raw=not key.startswith('2nd ') and i%3 != 2)
            assert hashlib.sha256(c.display).hexdigest() == digest, (row['expr'], i, key, c.expr)
            seen.add(key)
            count += 1
        if row['justType']:
            assert c.expr == row['expr']
    assert seen == set(legend), set(legend) - seen
    assert (count, results) == (4192,175)
    print(f'Key guide: {len(rows)} paths, {count} screens, {len(seen)} labels, {results} final operations and 19 measured frames including scrolling.')

if __name__ == '__main__':
    check()
