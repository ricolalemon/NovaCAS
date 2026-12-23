"""Run the measured keys and compare every input and answer with the TI-84 Plus."""

import hashlib
import json

from compare90 import KEY_PRINT
from machine import ROOT, extract
from ui import Calc, KEYS


def check():
    folder = ROOT / "hardware/v96"
    problems = json.loads((ROOT / "preview/integrals.json").read_text())
    receipts = json.loads((folder / "screens.json").read_text())
    assert len(receipts) == len(problems) == 17
    legend = {KEY_PRINT.get(key, key.upper()): key for key in KEYS}
    count = 0
    for sequence in ((14, 16, 1, 3, 10, 15), (17, 2, 4, 5, 6, 7, 8, 9, 11, 12, 13)):
        calc = Calc()
        for i in sequence:
            problem, receipt = problems[i - 1], receipts[i - 1]
            assert problem["id"] == receipt["id"]
            assert receipt["keys"][-1] == "ENTER"
            for key in receipt["keys"][:-1]:
                calc.press(legend[key])
            assert calc.expr == problem["input"], i
            for suffix, expected in [
                ("input", receipt["input"]),
                *enumerate(receipt["results"]),
            ]:
                if suffix != "input":
                    calc.press("enter" if suffix == 0 else "down")
                    assert extract(calc.m), i
                    count += 1
                bits = (folder / f"case-{i:02d}-{suffix}.bin").read_bytes()
                assert hashlib.sha256(bits).hexdigest() == expected
                assert bits == calc.display, (i, suffix)
        assert calc.press("mode").done
    assert count == 18
    print("Matched 17 input and 18 result screens from a TI-84 Plus.")


if __name__ == "__main__":
    check()
