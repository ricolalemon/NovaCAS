"""Inspect shipping ZIPs and overlay the upgrade on every supported release."""

from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "tools"))
from distribute import OUT, PREFIX, ARCHIVE, TAG


def checksums(text):
    return {name: h for h, name in (row.split() for row in text.splitlines())}


def load(kind):
    base = PREFIX + "-" + kind
    with ZipFile(OUT / (base + ".zip")) as z:
        assert z.testzip() is None
        assert all(n.startswith(base + "/") for n in z.namelist())
        files = {n[len(base) + 1 :]: z.read(n) for n in z.namelist()}
        assert len(files) == len(z.namelist())
    assert checksums(files.pop("SHA256SUMS").decode()) == {
        k: sha256(v).hexdigest() for k, v in files.items()
    }
    return files


sums = checksums((OUT / "SHA256SUMS").read_text())
assert set(sums) == {
    PREFIX + "-" + kind + ".zip" for kind in ("install", "upgrade", "offline")
}
for name, h in sums.items():
    assert sha256((OUT / name).read_bytes()).hexdigest() == h
expected = checksums((root / "CALCULATOR.sha256").read_text())
expected.pop("NVPOWER.8xp", None)
for kind in ("install", "upgrade"):
    files = load(kind)
    order = ["01-Archive/" + n + ".8xv" for n in ARCHIVE]
    if kind == "install":
        order.append("02-RAM/NVSLOTS.8xv")
    order.extend(["02-RAM/NVMATH.8xv", "02-RAM/NOVACAS.8xp"])
    assert set(files) == set(order) | {"LICENSE.txt", "START-HERE.txt"}
    instructions = files["START-HERE.txt"].decode()
    assert TAG in instructions and "132,770" in instructions
    assert [
        line for line in instructions.splitlines() if line.startswith(("01-", "02-"))
    ] == order
    image = {Path(k).name: sha256(files[k]).hexdigest() for k in order}
    if kind == "install":
        assert image == expected
    else:
        for release in ("v94", "v941", "v95", "v951"):
            before = json.loads(
                (root / "hardware" / release / "verified.json").read_text()
            )["sha256"]
            before = {k: v for k, v in before.items() if k in expected}
            assert set(before) == set(expected)
            assert before | image == expected
            before["NVSLOTS.8xv"] = "saved definitions"
            assert (before | image)["NVSLOTS.8xv"] == "saved definitions"
assert (
    load("offline")["NovaCAS.html"]
    == (root / "docs/NovaCAS.html").read_bytes()
    == (root / "NovaCAS.html").read_bytes()
)
print(
    "Verified fresh install, four upgrade paths, saved functions, simulator and checksums."
)
