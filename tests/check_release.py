"""Offline NovaCAS 9.5.1 Beta release audit. Run against a fresh, built, trusted copy.
Usage: python3 check_release.py /path/to/built/copy [--gate] > report.json
No device access. With --gate, a failed check also exits with status 1.
"""
from fractions import Fraction
from pathlib import Path
import hashlib
import json
import subprocess
import sys

if not __debug__:
    raise RuntimeError('Run without -O')
root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root / 'tests'))
from machine import run, extract, PKG
from keyguide import Calc, legend

def sha(data):
    return hashlib.sha256(data).hexdigest()

def atom(value):
    return str(value) if value >= 0 else f'({value})'

def formula(base, exp):
    return f'{atom(base)}^{atom(exp)}'

def as_text(expr):
    return ' '.join(run(expr))

rows = []
for base in range(-3,4):
    for exp in range(-2,5):
        # Match the 9.4.1 convention 0^0 = undefined.
        expected = ('UNDEFINED IN REALS' if base == 0 and exp <= 0
                    else 'Y=' + str(Fraction(base)**exp))
        direct = f'SIMP({formula(base,exp)})'
        single = f'AT({atom(base)}^X:X:{exp})'
        double = f'AT(X^Y:X:{base}:Y:{exp})'
        row = {'base':base, 'exponent':exp, 'expected':expected}
        for entry, expr in [('direct',direct),('single',single),('double',double)]:
            row[entry] = {'input':expr,'output':as_text(expr)}
        rows.append(row)
mismatches = {k:sum(r[k]['output']!=r['expected'] for r in rows)
              for k in ('direct','single','double')}

cases = ['SIMP(0^2)','AT(0^X:X:2)','SIMP((-1)^2)','AT((-1)^X:X:2)',
         'AT(X^Y:X:-1:Y:2)','AT(DER(X*ABS(X)):X:0)','LIM(X*ABS(X)/X:0)',
         'AT(DER(ABS(X)):X:0)','X^0-1','SCAN(X^0-1)','SIMP(0^0)',
         'AT((X^2-1)/(X-1):X:1)','INT(1/X:-1:1)','LIM(SIN(X)/X:0)']
# Reuse the released keyguide test's front end in memory, changing its
# list of exercises only. No modification to the HTML, CPU or firmware.
driver = (root/'tests/keyguide.cjs').read_text()
head, match, _ = driver.partition('for(const i of [4,8,12,')
assert match
driver = head + 'for (const s of ' + json.dumps(cases) + ') collect(s);console.log(JSON.stringify(inputs));'
frames = json.loads(subprocess.check_output(['node','-'], input=driver, text=True, cwd=root))
assert [row['expr'] for row in frames] == cases
for row in frames:
    c = Calc()
    assert len(row['keys']) == len(row['hashes'])
    for caption, h in zip(row['keys'], row['hashes']):
        c.press(legend[caption])
        assert sha(c.display) == h, (row['expr'], caption)
    assert c.expr == row['expr'] and row['keys'][-1] == 'ENTER'
    row['z80_output'] = extract(c.m)
    assert row['z80_output'] == run(c.expr)
    row['frame_count'] = len(row['hashes'])
    row['last_lcd_sha256'] = row.pop('hashes')[-1]
    row.pop('justType')
answers={row['expr']:row['z80_output'] for row in frames}
checks = {
    'powers_direct': mismatches['direct']==0,
    'powers_single': mismatches['single']==0,
    'powers_double': mismatches['double']==0,
    'product_derivative': answers['AT(DER(X*ABS(X)):X:0)']==['Y=0'],
    'difference_quotient': answers['LIM(X*ABS(X)/X:0)']==['LIM=0'],
    'abs_corner_excluded': answers['AT(DER(ABS(X)):X:0)']==['UNDEFINED IN REALS'],
    'zero_power_domain': all(any(mark in ''.join(answers[expr]) for mark in ('X<>0','X!=0'))
                             for expr in ('X^0-1','SCAN(X^0-1)')),
    'zero_to_zero': answers['SIMP(0^0)']==['UNDEFINED IN REALS'],
    'removable_hole': answers['AT((X^2-1)/(X-1):X:1)']==['UNDEFINED IN REALS'],
    'improper_interval_flagged':answers['INT(1/X:-1:1)']==['CHECK INTERVAL'],
    'sinc_limit': answers['LIM(SIN(X)/X:0)']==['LIM=1'],
}
print(json.dumps({'program_sha256':sha(PKG),'preview_sha256':sha((root/'NovaCAS.html').read_bytes()),
                  'passed':all(checks.values()),'checks':checks,'pairs':len(rows),'mismatches':mismatches,'key_sequences':len(frames),
                  'compared_frames':sum(row['frame_count'] for row in frames),
                  'replay':frames,'powers':rows},ensure_ascii=False,indent=2))

if '--gate' in sys.argv[2:] and not all(checks.values()):
    sys.exit(1)
