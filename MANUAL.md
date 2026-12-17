# NovaCAS quick reference

Run `Asm(prgmNOVACAS)` from the home screen. The editor opens with an example. Press ENTER to analyze it or CLEAR to start with an empty line.

## Keys

| Key | Action |
| --- | --- |
| X,T,θ,n | Enter X |
| PRGM | Enter a colon between arguments |
| DEL | Delete the character to the left |
| APPS | Open the command menu or view a typeset result |
| 2nd then 0 | Open the function catalog |
| ZOOM | Open help. Press right for calculus examples or left for algebra |
| Y= | Load an example |
| ENTER | Analyze an expression or return to editing |
| WINDOW | Explore polynomial or matrix results |
| STAT | Calculate limits and series |
| TRACE | Evaluate numerically |
| 2nd then ← or → | Jump to the first or last screen of a long result |
| CLEAR | Clear the editor or stop a calculation |
| MODE | Exit to the TI home screen |

The [simulator](https://ricolalemon.github.io/NovaCAS/NovaCAS.html) has 104 entries in **Commands**. Choose an example, edit the fields and select **Run**. Select **Key guide** to see the physical keys for the current expression.

## Expressions to try

Use a colon between arguments and an asterisk between adjacent names. Angles are in radians. In the examples below, press ENTER after typing the expression.

| Input | Operation |
| --- | --- |
| `(X-1)(X+2)` | Simplify, find roots, differentiate and integrate |
| `SIMP((X^2-1)/(X^2+3X+2))` | Cancel common factors while keeping excluded values |
| `ROOTS(X^5-X-1)` | Find complex roots numerically |
| `DER(X*Y:Y)` | Take a partial derivative in Y |
| `DIFF(EXP(SIN(X)):7:0)` | Evaluate the seventh derivative at the origin |
| `INT(2*X*SIN(X^2)^7)` | Integrate using substitution and power reduction |
| `INT(X^2:A:Y)` | Integrate between symbolic bounds |
| `LIM((1+SIN(A*X))^(B/X):0)` | Compute a limit with parameters |
| `TAY(COS(X):6:PI/4)` | Expand around π/4 through order six |
| `SUM(1/X^2:1:INF)` | Sum an infinite series |
| `AT(X^Y:X:Y:Y:2)` | Substitute two values simultaneously |

## Reading results

* **WHERE** and **IF** restrict the values for which a result holds. Keep these conditions when reusing a formula.
* **CHECK POINT** means NovaCAS could not determine the local behavior. Check the parameter values or compare the two sides of the point.
* **UNDEFINED IN REALS** means that the expression has no real value there.
* **ALL IN DOMAIN** includes every point where the original expression is defined.

For installation errors and recovery, see the [transfer guide](INSTALL.md).
