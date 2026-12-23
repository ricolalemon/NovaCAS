# NovaCAS 9.6 Beta

NovaCAS adds an offline computer algebra system to the **monochrome TI-84 Plus**. The calculator’s Z80 does the math, so you can unplug the USB cable after installation. Use symbols for the bounds of an integral, solve an equation exactly or explore a function with one press of **ENTER**.

[Try NovaCAS in your browser](https://ricolalemon.github.io/NovaCAS/NovaCAS.html) · [Download the beta](https://github.com/ricolalemon/NovaCAS/releases/tag/v9.6.0-beta.1) · [Installation guide](INSTALL.md) · [Keypad and syntax](MANUAL.md)

## What can a TI-84 Plus do with this integral?

$$
\int_0^1 \sin\!\big(\ln |\sin(\ln x)|\big)\,dx
= -\frac{\pi\sin(\ln 2)}{2\sinh(\pi/2)}
$$

The zeros of $\sin(\ln x)$ accumulate at zero. The outer sine oscillates infinitely often near each one. Substituting $t=-\ln x$ turns the problem into a repeating pattern with a decaying weight. Each successive period contributes $e^{-\pi}$ times as much as the last, so NovaCAS can sum the entire integral.

[**Run this on the Z80 simulator**](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/nestedLog) · [Add a weight and find the convergence condition](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/weightedPeriod)

<img src="hardware/v96/case-14-0.png" alt="TI-84 Plus returning minus pi times sine of log two divided by twice the hyperbolic sine of pi over two" width="336">

That answer came from a monochrome TI-84 Plus. [Browse all 17 calculator examples](https://ricolalemon.github.io/NovaCAS/#lab) to see the inputs and results. Choose **Edit & run** to change the math. Each link sends the expression to the simulator, which computes the result from scratch.

**Upgrading from 9.5.1?** [Download the 14-file upgrade](https://github.com/ricolalemon/NovaCAS/releases/download/v9.6.0-beta.1/NovaCAS-9.6-Beta-upgrade.zip). Replace all 12 archive modules plus NVMATH and NOVACAS in RAM. Keep NVSLOTS to preserve F, G and H. Allow 10,110 additional archive bytes and room for transfers.

## New in 9.6

| Try it | What to watch for |
| --- | --- |
| [Integrate sin(ln(sin x))](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/sinLogSin) | NovaCAS expresses the answer using the imaginary part of an incomplete beta function. The screen keeps the condition sin x > 0. |
| [Start with a double exponential](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/doubleExp) and [change one coefficient](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/expIntegral) | The first antiderivative is elementary. The second needs the exponential integral Ei. [Switch the inner power to a cube](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/cubicSub) to see how the substitution changes. |
| [Test cancellation at two singular endpoints](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/cubicPhase) | For a cubic phase in ln(tan x), the result is zero with absolute convergence for B < 1 and conditional convergence for B = 1. For B > 1 the integral diverges. |
| [Find the special value hidden in a gamma quotient](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/gammaBoundary) | Substituting A = 1 directly into the general formula would divide by zero. NovaCAS gives π/4 for that case. Scroll down for the definition of Z. |
| [Integrate a logarithm with a parameter](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/logCosine) | A single formula gives zero when the absolute value of A is at most 1 and 2π ln(abs(A)) otherwise. |

For exponential functions multiplied by rational expressions, 9.6 solves a [restricted Risch differential equation](MANUAL.md#exponential-extensions-and-improper-integrals). In supported cases it can prove that there is no elementary antiderivative and return an exact series. The manual explains the difference between that proof and a search that runs out of room.

The [equation solver and series engine](MANUAL.md#new-in-96) also handle more cases. Try `SOLVE(LN(X)+LN(X-2):LN(3))`. Both 3 and −1 solve the resulting quadratic, but only 3 satisfies the two original logarithms. For series, rescaling the expansion variable can keep intermediate coefficients small enough to fit in the calculator’s exact arithmetic.

## One expression, four results

Enter [`(X-1)(X+2)`](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/home) and press **ENTER**. NovaCAS shows all four results together.

| Simplified | Real roots | Derivative | Antiderivative |
| --- | --- | --- | --- |
| x² + x − 2 | −2, 1 | 2x + 1 | x³/3 + x²/2 − 2x + C |

On the calculator, press **APPS** to see fractions, radicals and exponents in textbook form. The [simulator](https://ricolalemon.github.io/NovaCAS/NovaCAS.html) runs the same Z80 program in your browser. Choose **Commands** for 104 editable examples or **Key guide** to follow along on the calculator.

## What you can calculate

Each example opens in the simulator with the input and result ready to explore.

| Area | What you can do | Try it |
| --- | --- | --- |
| Algebra | Factor and divide polynomials, decompose rational expressions into partial fractions and eliminate variables with Gröbner bases. | [Cancel a factor and keep the excluded point](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/hole) |
| Calculus | Take higher derivatives and mixed partials. Integrate by substitution or by parts, and evaluate nested integrals with symbolic bounds. | [Compute a double integral that gives a⁴/8](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/nestPoly) |
| Equations and inequalities | Solve equations and systems, find real solution intervals and approximate complex polynomial roots. | [Find both roots of an exponential equation](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/composite) |
| Limits and series | Compare one-sided limits, build Taylor polynomials and evaluate sums, products and infinite series. | [Sum the reciprocal squares to get π²/6](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/basel) |
| Linear algebra | Row-reduce an augmented matrix, compute determinants and inverses, and find eigenvalues and eigenvectors. | [Keep a parameter in a determinant](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/matrixDet) |
| Differential equations | Solve first- and second-order linear equations with constant coefficients, apply initial or boundary conditions and solve separable equations of the form y′ = P(x)yⁿ. | [Solve y″ + 2y′ + y = x²](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/ode) |
| Special functions | Work with Lambert W, Gamma, polygamma, the error function and Kummer’s confluent hypergeometric function. | [Compare the two real values of Lambert W at −1/3](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/twoRealW) |
| Custom functions | Save formulas as F, G and H, nest calls, differentiate a function you defined and substitute several values at once. | [Differentiate a two-argument function](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/rootD) |

## Where the domain matters

Canceling a factor can hide a hole in a graph. For example, `SIMP((X^2+5*X+6)/(X+2))` gives **x + 3** and keeps **x ≠ −2**. NovaCAS also checks what happens at a point before reporting a derivative.

| Input | Result | Why |
| --- | --- | --- |
| `AT((-8)^X:X:2/3)` | 4 | The exponent is known before NovaCAS checks the negative base. |
| `AT(DER(X*ABS(X)):X:0)` | 0 | The slopes agree at the origin. |
| `AT(DER(ABS(X)):X:0)` | Undefined | The left and right slopes differ. |
| `X^0-1` | 0 for x ≠ 0 | The original expression is undefined at zero. |

[Replay six examples recorded on a TI-84 Plus](https://ricolalemon.github.io/NovaCAS/#past) or see [the release history](CHANGELOG.md), including when NovaCAS returns `CHECK POINT`.

## Calculator specifications

| Item | NovaCAS 9.6 Beta |
| --- | --- |
| Hardware tested | Monochrome TI-84 Plus running TI-OS 2.53, with a 96 × 64 display |
| Archive | 132,770 bytes across 12 modules |
| RAM | 13,354 bytes installed, plus 8,188 bytes at launch. Leave room for the variable table and temporary data. |
| Input | Up to 69 characters per expression |
| Saved functions | F, G and H, each with up to 8 arguments |
| Derivatives at a point and Taylor expansions | Up to order 32 |
| Numeric square matrices | 2 × 2 through 4 × 4 |
| Exact integers | Up to 1,000 digits. [Calculate `2^3321`](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/big) to see all 1,000 digits. |

Long expressions or large intermediate values can reach the calculator’s memory or coefficient limits sooner. The [9.6 hardware run](hardware/v96/README.md) covered 17 integrals, 18 result screens and three launches on one TI-84 Plus. Two consecutive relaunches from the home screen left free RAM unchanged at 8,292 bytes.

## Downloads

Back up the calculator before transferring files. This build targets the monochrome TI-84 Plus. The color TI-84 Plus CE uses a different processor.

| Package | When to use it |
| --- | --- |
| [First install](https://github.com/ricolalemon/NovaCAS/releases/download/v9.6.0-beta.1/NovaCAS-9.6-Beta-install.zip) | All 15 files, including a blank `NVSLOTS` for saved functions. |
| [Upgrade from 9.4, 9.4.1, 9.5 or 9.5.1](https://github.com/ricolalemon/NovaCAS/releases/download/v9.6.0-beta.1/NovaCAS-9.6-Beta-upgrade.zip) | Update all 14 program and math files. Keep the copy of `NVSLOTS` already in RAM. |
| [Offline simulator](https://github.com/ricolalemon/NovaCAS/releases/download/v9.6.0-beta.1/NovaCAS-9.6-Beta-offline.zip) | Unzip the file and open `NovaCAS.html` in a browser. Search **More examples** for the new integrals. |

[Verify the three ZIPs](https://github.com/ricolalemon/NovaCAS/releases/download/v9.6.0-beta.1/SHA256SUMS) and follow the [transfer order](INSTALL.md). Run `Asm(prgmNOVACAS)` from the home screen. Press **MODE** once to exit.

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
python3 tests/idle951.py
python3 tests/readback951.py
python3 tests/readback96.py
python3 tests/transform99.py
python3 tests/check_release.py . --gate > build/gate.json
```

Open `NovaCAS.html` to try the local build. Run `make verify` for the full math, keypad, display and packaging tests. Run `make browser` with Chrome installed for browser tests. Run `make release` to verify the build, generate the ZIPs in `build/release/v9.6.0-beta.1/`, test each upgrade path and refresh the Pages site in `docs/`.

## Project layout

* [src](src) contains the Z80 assembly and [symbolic rules](src/cas).
* [tools](tools) compiles the rules and packs the calculator modules.
* [preview](preview) contains the browser interface, key guide and site templates.
* [tests](tests) and [hardware](hardware) contain regression tests, historical NovaCAS builds and screen captures.
* [vendor](vendor) contains the two JavaScript Z80 runtime packages used by the simulator.

## License

NovaCAS is available under the [MIT license](LICENSE). The simulator uses z80-emulator and z80-base by Lawrence Kesteloot. See [third-party notices](THIRD-PARTY-NOTICES.txt).
