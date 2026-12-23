"""Build the English release archives and static Pages site from a verified build."""

import base64
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "hardware/v96"
REPLAY = ROOT / "hardware/v95"
SITE = ROOT / "docs"
PREFIX = "NovaCAS-9.6-Beta"
TAG = "v9.6.0-beta.1"
OUT = ROOT / "build/release" / TAG
ARCHIVE = "NVCALC NVPLUS NVCAS NVOPS NVTOOLS NVPANEL NVPRO NVPOLY NVREAL NVROOTS NVEXT1 NVINTS".split()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def manifest(files):
    return "".join(
        f"{digest(data)}  {name}\n" for name, data in sorted(files.items())
    ).encode()


def pack(kind, files):
    base = PREFIX + "-" + kind
    path = OUT / (base + ".zip")
    files["LICENSE.txt"] = (ROOT / "LICENSE").read_bytes()
    files["SHA256SUMS"] = manifest(files)
    with ZipFile(path, "w") as z:
        for name, data in sorted(files.items()):
            info = ZipInfo(base + "/" + name, (2026, 12, 22, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, data, ZIP_DEFLATED, compresslevel=9)
    with ZipFile(path) as z:
        assert z.testzip() is None
        assert {p.split("/", 1)[1]: z.read(p) for p in z.namelist()} == files
    return dict(name=path.name, size=path.stat().st_size, sha=digest(path.read_bytes()))


def calculator(kind):
    if kind not in ("install", "upgrade"):
        raise ValueError(kind)
    verified = {
        row["name"]: row for row in json.loads((EVIDENCE / "verified.json").read_text())
    }
    checksums = {
        name: h
        for h, name in (
            line.split()
            for line in (ROOT / "CALCULATOR.sha256").read_text().splitlines()
        )
    }
    files = {}
    archive = [s + ".8xv" for s in ARCHIVE]
    ram = ["NVSLOTS.8xv", "NVMATH.8xv", "NOVACAS.8xp"]
    assert set(verified) == {Path(f).stem for f in archive + ram}
    for version in ("v94", "v941", "v95", "v951"):
        older = json.loads((ROOT / "hardware" / version / "verified.json").read_text())[
            "sha256"
        ]
        assert older["NVSLOTS.8xv"] == checksums["NVSLOTS.8xv"]
        assert set(archive + ram) <= older.keys()
    if kind == "upgrade":
        ram.remove("NVSLOTS.8xv")
    for name in archive + ram:
        b = (ROOT / name).read_bytes()
        record = verified[Path(name).stem]
        assert digest(b) == checksums[name], name
        assert digest(b[72:-2]) == record["sha256"], name
        assert len(b) - 74 == record["bytes"] and b[59] == record["type"]
        assert (
            b[:8] == b"**TI83F*" and b[60:68].rstrip(b"\0").decode() == record["name"]
        )
        assert int.from_bytes(b[-2:], "little") == sum(b[55:-2]) % 65536
        assert b[69] == 128 * record["archive"] == (128 if name in archive else 0)
        folder = "01-Archive/" if name in archive else "02-RAM/"
        files[folder + name] = b
    totals = {"install": (15, 132770, 13354), "upgrade": (14, 132770, 13132)}
    assert (
        len(files),
        *(
            sum(len(v) - 74 for n, v in files.items() if n.startswith(prefix))
            for prefix in ("01-", "02-")
        ),
    ) == totals[kind]
    guide = (ROOT / "INSTALL.md").read_text()
    purpose = {
        "install": "First install. This package includes a blank NVSLOTS file.",
        "upgrade": "Upgrade from 9.4, 9.4.1, 9.5 or 9.5.1. Keep your NVSLOTS in RAM.",
    }[kind]
    assert ", ".join(ARCHIVE) in guide
    text = (
        "NovaCAS 9.6 Beta | Monochrome TI-84 Plus\n"
        + purpose
        + "\n\nTransfer checklist (in order)\n\n"
        + "\n".join(files)
        + "\n\n"
        + guide[guide.index("## Before you start") :]
        + f"\nInstallation guide\nhttps://github.com/ricolalemon/NovaCAS/blob/{TAG}/INSTALL.md\n"
    )
    files["START-HERE.txt"] = (
        text.replace(chr(96), "").replace("## ", "").replace("**", "").encode()
    )
    return pack(kind, files)


def integrals():
    examples = json.loads((ROOT / "preview/integrals.json").read_text())
    receipts = json.loads((EVIDENCE / "screens.json").read_text())
    assert len(examples) == len(receipts) == 17
    for i, (example, receipt) in enumerate(zip(examples, receipts), 1):
        assert example["id"] == receipt["id"]
        shots = []
        for suffix, h in [("input", receipt["input"]), *enumerate(receipt["results"])]:
            b = (EVIDENCE / f"case-{i:02d}-{suffix}.bin").read_bytes()
            assert len(b) == 768 and digest(b) == h
            shots.append(base64.b64encode(b).decode())
        example["shots"] = shots
    return examples


def recordings():
    frames = []
    for i, row in enumerate(json.loads((REPLAY / "frames.json").read_text())["rows"]):
        b = (REPLAY / f"J{i:03d}.bin").read_bytes()
        assert len(b) == 768 and i == row["i"] and digest(b) == row["sha256"]
        frames.append(
            [row["key"], row["expr"], row["answer"], base64.b64encode(b).decode()]
        )
    assert len(frames) == 89 and sum(bool(f[2]) for f in frames) == 6
    return frames


def main():
    if not __debug__:
        raise RuntimeError("Release checks require Python assertions")
    OUT.mkdir(parents=True, exist_ok=True)
    SITE.mkdir(exist_ok=True)
    demo = (ROOT / "NovaCAS.html").read_bytes()
    notices = (ROOT / "THIRD-PARTY-NOTICES.txt").read_bytes()
    packages = {
        "install": calculator("install"),
        "upgrade": calculator("upgrade"),
        "offline": pack(
            "offline",
            {
                "NovaCAS.html": demo,
                "THIRD-PARTY-NOTICES.txt": notices,
                "START-HERE.txt": (ROOT / "preview/offline.txt").read_bytes(),
            },
        ),
    }
    (OUT / "SHA256SUMS").write_bytes(
        manifest({p["name"]: (OUT / p["name"]).read_bytes() for p in packages.values()})
    )
    page = (ROOT / "preview/site.html").read_text()
    page = page.replace("@TAG@", TAG)
    page = page.replace("@INTEGRALS@", json.dumps(integrals(), separators=(",", ":")))
    page = page.replace("@FRAMES@", json.dumps(recordings(), separators=(",", ":")))
    page = page.replace("@PACKS@", json.dumps(packages, separators=(",", ":")))
    for kind, p in packages.items():
        page = page.replace("@" + kind + "_name@", p["name"])
        page = page.replace("@" + kind + "_size@", f"{p['size'] / 1024:.1f} KiB")
    assert not any(
        token in page for token in ("@legacy_", "@TAG@", "@PACKS@", "@INTEGRALS@")
    )
    (SITE / "index.html").write_text(page)
    (SITE / ".nojekyll").write_bytes(b"")
    (SITE / "NovaCAS.html").write_bytes(demo)
    (SITE / "THIRD-PARTY-NOTICES.txt").write_bytes(notices)
    (SITE / "LICENSE.txt").write_bytes((ROOT / "LICENSE").read_bytes())


if __name__ == "__main__":
    main()
