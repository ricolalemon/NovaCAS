# NovaCAS 9.6 Beta

## Symbolic integration

* The integrator now handles more double exponentials, repeated rational factors and logarithmic derivatives. It can match the derivative of an inner function up to a constant and recover a hidden product or quotient.
* A restricted Risch step solves a rational differential equation for one exponential extension. Some cases now have a proof of non-elementarity and an exact series. [See the degree limits and two worked inputs](MANUAL.md#exponential-extensions-and-improper-integrals).
* New interval methods use symmetry, log-tangent substitutions and sums over repeating periods. Results can distinguish absolute convergence, conditional convergence and divergence, including exceptional parameter values.
* Logarithmic oscillations can yield incomplete beta, gamma, digamma and hypergeometric expressions. Real and imaginary parts are kept symbolic when needed.
* Equations with absolute values and logarithms retain the restrictions on each branch. Series calculations can rescale the expansion variable to reduce coefficient growth.

## Calculator and browser

[Explore 17 integrals](https://ricolalemon.github.io/NovaCAS/#lab) with real input and answer screens. Each opens as an editable calculation. [Hardware checks](hardware/v96/README.md) include the extra scroll needed for a parameter definition and two relaunches after the initial run.

## Upgrading

Use the [14-file upgrade](INSTALL.md) for 9.4 through 9.5.1. Keep NVSLOTS in RAM. Archive usage rises by 10,110 bytes from 9.5.1 to 132,770 bytes. Installed RAM stays at 13,354 bytes. The release builder checks all 15 files against the calculator readback.

# NovaCAS 9.5.1 Beta

## Reopening NovaCAS after a USB transfer

A computer checking free RAM or listing files can take the TI-84 Plus back to the home screen while NovaCAS waits for a key. Earlier versions could leave a copy of the program in RAM, causing `ERR:MEMORY` the next time you tried to run it.

NovaCAS now releases that copy before calling the system keyboard routine and reloads it when a key arrives. A transfer can still interrupt an unsaved expression. Once the transfer ends, run `Asm(prgmNOVACAS)` again. The fix runs entirely on the calculator.

* On a monochrome TI-84 Plus with TI-OS 2.53, free RAM stayed at 8,335 bytes after each of two USB interruptions and a subsequent calculation. [View the measurements and screen captures](hardware/v951/README.md).
* The new code uses 168 more bytes of installed RAM. The first key after an idle period reloads the program. Rapid typing still uses the fast editor.
* From 9.5, [replace only two RAM files](INSTALL.md). The 12 archive modules and saved functions stay in place. A calculator that already lacks enough RAM to launch will still need free space before the fix can run.

# NovaCAS 9.5 Beta

## Real powers

[Substitution](src/cas/24_point.cas) happens before NovaCAS decides whether a power has a real value. In `AT((-8)^X:X:2/3)`, the denominator of the exponent is odd, so the answer is 4. Replacing the exponent with 1/2 gives no real value.

Multiple assignments are simultaneous. In `AT(X^Y:X:Y:Y:2)`, the result is Y². The new Y in the base keeps its value from the original expression.

## Derivatives at a point

When an expression contains ABS or SIGN, NovaCAS checks the value at the point, continuity and both local branches. For example, `DIFF(ABS(X)^3:2:0)` gives zero. At order three the left and right derivatives differ.

The [branch check](src/cas/24_point.cas) looks up to eight derivatives into the inner expression to establish its local sign. The requested derivative can be up to order 32, subject to memory and coefficient limits. `CHECK POINT` means the available conditions did not settle the result. For example, the answer for `AT(DER(ABS(A*X)):X:0)` depends on whether A is zero.

## Domain restrictions

Zero powers now keep exclusions from the original base. NovaCAS treats 0⁰ as undefined. Simplifying `X^0-1` gives 0 with `WHERE X<>0`. [Rational comparisons](src/rpread.inc) also keep poles when checking the base.

## Installation and testing

The compressed module format changed. Upgrade all 14 program and module files together and retain your existing NVSLOTS. See [installation](INSTALL.md).

The [hardware run](hardware/v95) covered an upgrade from 9.4.1, six examples and a single MODE press to exit on a monochrome TI-84 Plus with TI-OS 2.53. The hardware run did not cover a fresh install. The [release tests](hardware/v95/gate.json) check 49 base and exponent pairs in three forms. The [point tests](tests/points95.py) exercise the derivative and domain rules.

Expressions with free exponents, mixed partial derivatives and general piecewise functions can still exceed the engine’s scope.
