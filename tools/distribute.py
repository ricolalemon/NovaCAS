"""Build the English release archives and static Pages site from a verified build."""
import base64
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / 'hardware/v951'
REPLAY = ROOT / 'hardware/v95'
OUT = ROOT / 'build/release'
SITE = ROOT / 'docs'
PREFIX = 'NovaCAS-9.5.1-Beta'
TAG = 'v9.5.1-beta.1'
ARCHIVE = 'NVPLUS NVTOOLS NVPANEL NVINTS NVPOLY NVROOTS NVCALC NVOPS NVEXT1 NVCAS NVREAL NVPRO'.split()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def manifest(files):
    return ''.join(f'{digest(data)}  {name}\n' for name, data in sorted(files.items())).encode()


def pack(kind, files):
    base = PREFIX + '-' + kind
    path = OUT / (base + '.zip')
    files['LICENSE.txt'] = (ROOT / 'LICENSE').read_bytes()
    files['SHA256SUMS'] = manifest(files)
    with ZipFile(path, 'w') as z:
        for name, data in sorted(files.items()):
            info = ZipInfo(base + '/' + name, (2026, 12, 20, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, data, ZIP_DEFLATED, compresslevel=9)
    with ZipFile(path) as z:
        assert z.testzip() is None
        assert {p.split('/', 1)[1]: z.read(p) for p in z.namelist()} == files
    return dict(name=path.name, size=path.stat().st_size, sha=digest(path.read_bytes()))


def calculator(kind):
    verified = json.loads((EVIDENCE / 'verified.json').read_text())['sha256']
    files = {}
    archive = [s + '.8xv' for s in ARCHIVE]
    ram = ['NVSLOTS.8xv', 'NVMATH.8xv', 'NOVACAS.8xp']
    assert set(archive + ram) | {'NVPOWER.8xp'} == set(verified)
    old = json.loads((REPLAY / 'verified.json').read_text())['sha256']
    assert set(old) == set(archive + ram)
    assert {n for n in old if old[n] != verified[n]} == {'NVMATH.8xv','NOVACAS.8xp'}
    if kind == 'upgrade':
        archive = []
    if kind != 'install':
        ram.pop(0)
    for name in archive + ram:
        b = (ROOT / name).read_bytes()
        assert digest(b) == verified[name], name
        assert b[60:68].rstrip(b'\0').decode() == Path(name).stem
        assert int.from_bytes(b[-2:], 'little') == sum(b[55:-2]) % 65536
        assert b[69] == (128 if name in archive else 0)
        folder = '01-Archive/' if name in archive else '02-RAM/'
        files[folder + name] = b
    totals = {'install': (15, 122660, 13354), 'upgrade': (2, 0, 13132),
              'upgrade-from-9.4': (14, 122660, 13132)}
    assert (len(files), *(sum(len(v)-74 for n,v in files.items() if n.startswith(prefix))
                           for prefix in ('01-', '02-'))) == totals[kind]
    guide = (ROOT / 'INSTALL.md').read_text()
    purpose = {'install': 'First installation. NVSLOTS starts empty.',
               'upgrade': 'Upgrade from 9.5 Beta. Keep NVSLOTS and all 12 archive modules.',
               'upgrade-from-9.4': 'Upgrade from 9.4 or 9.4.1. Keep NVSLOTS in RAM.'}[kind]
    transfer = ('Send both files in 02-RAM to RAM. Leave the archive modules in place.'
                if kind == 'upgrade' else
                'Send 01-Archive to Archive, then 02-RAM to RAM.')
    instructions = guide.split('## Before you start')[1].split('## Transfer the files')[0]
    launch = guide.split('## Launch')[1].split('## Troubleshooting')[0]
    text = ('NovaCAS 9.5.1 Beta | Monochrome TI-84 Plus\n' + purpose +
            '\n\nBefore you start' + instructions + transfer +
            ' Wait until all files arrive before launching NovaCAS.\n\nTransfer order\n\n' +
            '\n'.join(files) + '\n\nLaunch' + launch +
            f'Installation help and recovery\nhttps://github.com/ricolalemon/NovaCAS/blob/{TAG}/INSTALL.md\n')
    files['START-HERE.txt'] = text.replace(chr(96), '').encode()
    return pack(kind, files)


def recordings():
    frames = []
    for i, row in enumerate(json.loads((REPLAY / 'frames.json').read_text())['rows']):
        b = (REPLAY / f'J{i:03d}.bin').read_bytes()
        assert len(b) == 768 and i == row['i'] and digest(b) == row['sha256']
        frames.append([row['key'], row['expr'], row['answer'], base64.b64encode(b).decode()])
    assert len(frames) == 89 and sum(bool(f[2]) for f in frames) == 6
    return frames


def main():
    if not __debug__:
        raise RuntimeError('Release checks require Python assertions')
    OUT.mkdir(parents=True, exist_ok=True)
    SITE.mkdir(exist_ok=True)
    demo = (ROOT / 'NovaCAS.html').read_bytes()
    notices = (ROOT / 'THIRD-PARTY-NOTICES.txt').read_bytes()
    packages = {
        'install': calculator('install'),
        'upgrade': calculator('upgrade'),
        'legacy': calculator('upgrade-from-9.4'),
        'offline': pack('offline', {
            'NovaCAS.html': demo,
            'THIRD-PARTY-NOTICES.txt': notices,
            'START-HERE.txt': (ROOT / 'preview/offline.txt').read_bytes()
        })
    }
    (OUT / 'SHA256SUMS').write_bytes(manifest({p['name']: (OUT / p['name']).read_bytes()
                                             for p in packages.values()}))
    page = (ROOT / 'preview/site.html').read_text()
    page = page.replace('@TAG@', TAG)
    page = page.replace('@FRAMES@', json.dumps(recordings(), separators=(',', ':')))
    page = page.replace('@PACKS@', json.dumps(packages, separators=(',', ':')))
    for kind, p in packages.items():
        page = page.replace('@'+kind+'_name@', p['name'])
        page = page.replace('@'+kind+'_size@', f"{p['size']/1024:.1f} KiB")
    (SITE / 'index.html').write_text(page)
    (SITE / '.nojekyll').write_bytes(b'')
    (SITE / 'NovaCAS.html').write_bytes(demo)
    (SITE / 'THIRD-PARTY-NOTICES.txt').write_bytes(notices)
    (SITE / 'LICENSE.txt').write_bytes((ROOT / 'LICENSE').read_bytes())


if __name__ == '__main__':
    main()
