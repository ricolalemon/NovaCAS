# NovaCAS 9.5 Beta

An offline computer algebra system for the monochrome TI-84 Plus. Enter an expression once to see its simplified form, real roots, derivative and antiderivative. The calculator runs the Z80 program on its own.

[Try the simulator](https://ricolalemon.github.io/NovaCAS/NovaCAS.html) · [Download 9.5 Beta](https://github.com/ricolalemon/NovaCAS/releases/tag/v9.5.0-beta.1) · [Installation](INSTALL.md) · [Quick reference](MANUAL.md)

## Start here

| Where you want to run NovaCAS | What to download |
| --- | --- |
| TI-84 Plus, first installation | [Install ZIP](https://github.com/ricolalemon/NovaCAS/releases/download/v9.5.0-beta.1/NovaCAS-9.5-Beta-install.zip) with all 15 files |
| TI-84 Plus with 9.4 or 9.4.1 | [Upgrade ZIP](https://github.com/ricolalemon/NovaCAS/releases/download/v9.5.0-beta.1/NovaCAS-9.5-Beta-upgrade.zip) with 14 files. Keep your existing `NVSLOTS` in RAM |
| Web browser without an internet connection | [Offline ZIP](https://github.com/ricolalemon/NovaCAS/releases/download/v9.5.0-beta.1/NovaCAS-9.5-Beta-offline.zip). Extract it and open `NovaCAS.html` |

The calculator build targets the monochrome TI-84 Plus. The TI-84 Plus CE uses a different processor. Back up your calculator and follow the [transfer order](INSTALL.md) before running `Asm(prgmNOVACAS)`.

## Try 9.5

| Input | What to look for |
| --- | --- |
| `AT((-8)^X:X:2/3)` | The exponent is substituted first, giving 4. |
| `AT(DER(X*ABS(X)):X:0)` | The slopes agree at the origin, giving 0. |
| `AT(DER(ABS(X)):X:0)` | The two slopes disagree. The derivative is undefined. |
| `X^0-1` | The result is zero with the original restriction `X<>0`. |

[Replay six examples on the project site](https://ricolalemon.github.io/NovaCAS/) or read [what changed in 9.5](CHANGELOG.md). The hardware session used one TI-84 Plus running TI-OS 2.53, upgraded from 9.4.1. The [recordings](hardware/v95) contain 89 LCD frames.

## Build from source

Use Python 3.12, Make and [SPASM-ng](https://github.com/alberthdev/spasm-ng). Put `spasm` on your PATH or pass `SPASM=/path/to/spasm` to Make.

```sh
make
shasum -a 256 -c CALCULATOR.sha256
```

The build creates a blank `NVSLOTS.8xv`. Keep your personal copy outside the build directory.

To build the simulator and run tests, add Node.js 24 and the Python test dependencies.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements-test.txt
npm ci
make web
python3 tests/points95.py
python3 tests/readback95.py
python3 tests/check_release.py . --gate > build/gate.json
```

Open `NovaCAS.html` to try the local build. Run `make verify` for the full math, keypad, display and packaging tests. Run `make browser` with Chrome installed for browser tests. After a verified build, `python3 tools/distribute.py` writes the ZIPs to `build/release/` and the Pages site to `docs/`.

## Project layout

* [src](src) contains the Z80 assembly and [symbolic rules](src/cas).
* [tools](tools) compiles the rules and packs the calculator modules.
* [preview](preview) contains the browser interface, key guide and site templates.
* [tests](tests) and [hardware](hardware) contain regression tests, historical NovaCAS builds and screen captures.
* [vendor](vendor) contains the two JavaScript Z80 runtime packages used by the simulator.

## License

NovaCAS is available under the [MIT license](LICENSE). The simulator uses z80-emulator and z80-base by Lawrence Kesteloot. See [third-party notices](THIRD-PARTY-NOTICES.txt).
