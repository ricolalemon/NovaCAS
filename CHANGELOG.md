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
