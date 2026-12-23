# 9.6 Beta on a monochrome TI-84 Plus

One TI-84 Plus running TI-OS 2.53 evaluated these integrals on December 22, 2026. The computer sent keys over USB and read the 96 × 64 LCD. The calculator did the math. This run used a connected cable throughout.

The first group ran in the order 14, 16, 1, 3, 10, 15. The second group ran in the order 17, 2, 4, 5, 6, 7, 8, 9, 11, 12, 13. Number 10 needed one downward scroll to show the definition of Z. The last two problems extend the original set with an indefinite integral and a change of inner power.

| # | Edit and run | Input |
| --- | --- | --- |
| 1 | [An exponential inside an exponential](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/doubleExp) | `INT(2*X*(1-EXP(-X^2))*EXP(EXP(X^2)))` |
| 2 | [When a coefficient changes the answer](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/expIntegral) | `INT(2*X*(1-2*EXP(-X^2))*EXP(EXP(X^2)))` |
| 3 | [A hidden quotient rule](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/expQuotient) | `INT(EXP(EXP(X))*(EXP(2*X)+(X-1)*EXP(X)-1)/(X+EXP(X))^2)` |
| 4 | [Two restrictions on one logarithm](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/logQuotient) | `INT(((2*X^2+1)*LN(X)-1)*EXP(X^2)/LN(X)^2)` |
| 5 | [A jump at the boundary](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/cosBoundary) | `INT((1-A*COS(X))/(1-2*A*COS(X)+A^2):0:PI)` |
| 6 | [A logarithm with a parameter](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/logCosine) | `INT(LN(1-2*A*COS(X)+A^2):0:PI)` |
| 7 | [A squared sine over a squared log](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/logTan) | `INT(SIN(A*LN(TAN(X)))^2/LN(TAN(X))^2/SIN(2*X):0:PI/2)` |
| 8 | [A quadratic phase](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/quadraticPhase) | `INT(COS(LN(TAN(X))^2+A*LN(TAN(X)))/SIN(2*X):0:PI/2)` |
| 9 | [When does zero make sense?](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/cubicPhase) | `INT(SIN(LN(TAN(X))^3+A*LN(TAN(X)))/SIN(2*X)^B:0:PI/2)` |
| 10 | [A removable singularity in the answer](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/gammaBoundary) | `INT(SIN(LN(TAN(X))^2)/ABS(LN(TAN(X)))^A/SIN(2*X):0:PI/2)` |
| 11 | [A parameter that disappears](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/betaSymmetry) | `INT(SIN(LN(SIN(X)))/(1+TAN(X/2)^A):0:PI)` |
| 12 | [A logarithmic weight](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/digammaWeight) | `INT(SIN(LN(SIN(X)))*LN(1+COS(X)):0:PI)` |
| 13 | [Infinitely many sign changes](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/logPeriod) | `INT(X^(A-1)*ABS(SIN(LN(X))):0:1)` |
| 14 | [An infinite sequence of zeros](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/nestedLog) | `INT(SIN(LN(ABS(SIN(LN(X))))):0:1)` |
| 15 | [The same oscillations with a weight](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/weightedPeriod) | `INT(X^(A-1)*SIN(LN(ABS(SIN(LN(X))))):0:1)` |
| 16 | [A sine inside a logarithm](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/sinLogSin) | `INT(SIN(LN(SIN(X))))` |
| 17 | [Change the inner power](https://ricolalemon.github.io/NovaCAS/NovaCAS.html#example/cubicSub) | `INT(3*X^2*(1-EXP(-X^3))*EXP(EXP(X^3)))` |

## What the files contain

Each `.bin` file is one 768-byte LCD capture. Each row has 12 bytes, with the leftmost pixel in the high bit. The input frame comes immediately before ENTER. Result frames end in `-0`, with `-1` for the scrolled view. [screens.json](screens.json) records the keys and SHA-256 digests. The PNG files enlarge three results for convenient viewing.

[verified.json](verified.json) records the final readback of the calculator variables. Each digest covers the device payload, including its two-byte length. [CALCULATOR.sha256](../../CALCULATOR.sha256) covers the complete transfer files. The upgrade preserved NVSLOTS. The saved-function storage on the test unit matched the blank template.

## Installation and relaunches

The 9.5.1 installation had 1,069 archive bytes free. Removing one backed-up application freed 16,384 more. TI-OS initially refused NVPANEL. Transferring that module before restoring NVINTS succeeded. The installer used temporary smaller copies of NovaCAS files to make room. All 14 updated files matched after the final transfer. The public packages contain only complete files. Follow the [space and transfer instructions](../../INSTALL.md) for a manual installation.

| After | Free RAM | Free Archive |
| --- | ---: | ---: |
| Upgrade | 8,335 | 7,341 |
| Direct USB launch, six integrals, MODE | 8,292 | 7,341 |
| Home ENTER, eleven integrals, MODE | 8,292 | 7,341 |
| Home ENTER, MODE | 8,292 | 7,341 |

The first direct launch cost 43 bytes. Free RAM then stayed constant. A key acknowledgment timed out during setup, and USB briefly reconnected on the first exit. We checked the actual LCD before continuing. This run did not measure physical keyboard latency or battery life.

## Reproduce the comparisons

After [building from source](../../README.md#build-from-source), run `python3 tests/readback96.py` to replay the two groups and compare all 35 captures. Run `node tests/keyguide.cjs --verify-exercises` after `make web` to check the browser links. The simulator receives the expressions alone. The recorded screens belong to the website and tests.

The [numerical checks](../../tests/samples96.py) independently evaluate the formulas at 49 sample points with mpmath. These checks cover selected inputs. The symbolic tests also examine parameter boundaries and convergence conditions in [transform99.py](../../tests/transform99.py).
