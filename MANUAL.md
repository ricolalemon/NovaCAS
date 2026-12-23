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

## New in 9.6

[Try the 17 integrals on the website](https://ricolalemon.github.io/NovaCAS/#lab) or open **More examples** in the offline simulator. On the calculator, press CLEAR, then APPS and 2 to insert `INT(`. Use **PRGM** for `:`. Press **ENTER** to calculate and ↓ to read the remaining conditions.

| Input | Result |
| --- | --- |
| `SOLVE(ABS(X-2):2*X-1)` | X = 1. Both signs are checked against the nonnegative right side. |
| `SOLVE(LN(X)+LN(X-2):LN(3))` | X = 3. The other algebraic root violates the original log domains. |
| `TAY(LN(COS(X)):8)` | −X²/2 − X⁴/12 − X⁶/45 − 17X⁸/2520 |
| `SER(LN(COS(X-1)):10:1)` | The same expansion about 1, with the additional term −31(X−1)¹⁰/14175. |
| `INT(SIN(LN(SIN(X))))` | A real antiderivative on each interval where sin(X) > 0. |
| `DER(INT(SIN(LN(SIN(X)))))` | SIN(LN(SIN(X))) on the same domain. |
| `INT(X*SIN(LN(COS(X^2))))` | The inner derivative supplies a factor of 1/2. |

**Solving equations.** The solver can isolate an absolute value in a sum and split it into two guarded equations. It can combine signed logarithms with compatible coefficients before solving the resulting equation. It retains all positivity conditions. Use `SOLVE` for a specific variable or a more complicated composition. Nested trigonometric inverses can use two independent integers J and K. Read any conditions on the indices together with the solution. Unsupported unions of intervals may still be unresolved.

**Series.** The formal series engine can rescale the local variable to cancel factors before they exceed the rational arithmetic range. Terms such as `2*(X/2)^8/315` are exact. `SER` can handle some removable singularities. `TAY` requires a defined expansion point. The order limit of 12 is a ceiling. Individual expressions can exceed the coefficient or node budget earlier.

**Reading a beta result.** `BINC(z:a:b)` denotes the unregularized incomplete beta function, defined for 0 < z < 1 and Re(a) > 0 by integrating t^(a−1)(1−t)^(b−1) from 0 to z. For other supported parameters the answer uses analytic continuation. `IM` and `RE` select the imaginary and real parts. The imaginary unit is i. These labels describe the result. To differentiate it, nest the original `INT` call inside `DER`. For a numerical check, type `::SIN(LN(SIN(X))):1:2` and press **TRACE**.

For w = sin(g) use z = (1−cos(g))/2. For w = cos(g) use z = (1+sin(g))/2. Where w > 0, dz/dg = w/2 and z(1−z) = w²/4. With p = (1+m+ib)/2, differentiating

    2^m exp(i(d + b ln(2c))) B_z(p,p)

gives g′ w^m exp(i(d+b ln(cw))). Its imaginary and real parts integrate the corresponding sine and cosine. The engine requires a matching derivative up to a constant factor, a provably positive c and a supported exponent m. If m > −1 cannot be established, this rule requires a nonzero frequency b. The same expression crosses w = 1 without changing branches. Integration constants may differ between disconnected intervals.

### Logarithmic oscillations

Use an explicit `INT` for long results. A useful starting point is `INT(SIN(LN(TAN(X)))/(SIN(X)*COS(X)))`. The program recognizes the derivative of ln(tan X), even when the denominator is written as sin X times cos X. Removing the denominator changes the answer to an incomplete beta function.

| Try this input | What to look for |
| --- | --- |
| `INT(SIN(LN(1+SIN(X))))` | A half-angle substitution. SIGN keeps track of orientation on either side of a zero. |
| `INT(SIN(LN(ABS(SIN(X)))))` | The formula works on each open interval between consecutive zeros of sin X. |
| `INT(SIN(LN(X))/(1+2*X^3)^2)` | A complex power with a rational weight. The beta argument is 2X³/(1+2X³). |
| `INT(SIN(LN(LN(X))))` | Kummer's confluent hypergeometric function with a complex parameter, on X > 1. |
| `INT(SIN(2*LN(COS(X))-3*LN(SIN(X))+1))` | Two logarithms share an angle. Both real log arguments must be positive. |
| `INT(SIN(LN(SIN(X))+2*X))` | Integer multiples of the inner angle up to absolute value 3 are handled by recurrence. |
| `DER(INT(SIN(A*LN(SIN(X))+B)):A)` | An antiderivative of ln(sin X) times cos(A ln(sin X)+B). |
| `INT(COS(A*LN(TAN(X))+B):0:PI/2)` | π cos B / (2 cosh(π A/2)) for real A and B. |
| `INT(COS(LN(X))/(1+X^2):0:INF)` | π / (2 cosh(π/2)). Both endpoints are tested for convergence. |

**Changing parameters.** `DBINC(z:a:b:n)` gives the nth derivative of BINC(z:a+t:b+t) with respect to t at zero. Multiplying by a power of ln(w) differentiates the exponent of w. Differentiating the frequency also rotates sine to cosine or cosine to negative sine. For the sine and cosine beta family you can request up to three logarithmic factors, including those introduced by parameter derivatives. The rational, mixed-phase, complete beta and complex Kummer forms keep their kernel parameters fixed. A long expression can still reach a memory or display limit.

**Which intervals work?** For the first quadrant, the powers of sine and cosine must both have real part greater than −1. The full positive sine arc is also supported without a cosine weight. On the positive half-line the weight x^m/(1+c x^n)^q needs c,n > 0 and 0 < (1+m)/n < q. If the program cannot certify the requested path, it may return `CHECK INTERVAL`. An antiderivative on an open interval alone does not prove convergence at its endpoints.

**Reading the display.** `BETA(a:b)` denotes the complete beta function. `KUM(a:b:z)` denotes ₁F₁(a,b,z). For a positive real w, complex powers use exp((m+ib) ln w). The display can use complex parameters even when the original function is real. Keep the original input to reuse the result inside `DER`.

### Exponential extensions and improper integrals

Use **INT** to request a full symbolic primitive. **ENTER** runs the command. The arrows scroll through longer formulas. For a quick comparison try these two inputs in sequence.

    INT((X^4-3*X^2+6)/(1+X^2)^3*EXP(X^2))
    INT((2*X^4-X^2+1)/(1+X^2)^3*EXP(X^2))

The first gives `NO ELEMENTARY PRIMITIVE` and an exact series. The second gives X exp(X²)/(1+X²)² + C. A different message, `NO ANTIDERIVATIVE`, means the available methods did not find a result. No conclusion about elementary integrability follows from that message, an input error or a resource limit.

**Scope of the Risch step.** For a product exp(G) P/D^s with rational polynomial coefficients, the exponential case of the Risch differential equation asks for a rational R with R′ + G′R = P/D^s. An ordinary pole of R raises its order by one under differentiation. Hence U = R D^s must be a polynomial. NovaCAS solves

    D U′ + (D G′ − s D′) U = P D.

The leading term fixes one coefficient at a time. A nonzero residual below the degree of D G′ − s D′ proves that no such U exists. The implementation handles a single exponential extension after the existing integration rules have run. G must have degree 1 to 8. The numerator and complete denominator must each have degree at most 12. Rational arithmetic, expression size and the 24-line display can impose smaller limits. General towers of transcendental or algebraic extensions are outside this step.

**Two series after an obstruction.** When G = b X^m and D = 1 + c X^k with c positive and k even, expand the exponential. For each coefficient P(J) of X^J in P, set L = m N + J + 1 and R = L/k. Integrating the rational moment gives X^L ₂F₁(s,R,1+R,−c X^k)/L. The screen uses HYP2F1 for this Gauss function. Sum the finite J terms before multiplying by b^N/N! and summing over N. This converges on every bounded real interval, including beyond |X| = 1. Otherwise choose a regular center A with Q(A) ≠ 0, where Q = D^s. Write the primitive as exp(G) times a power series in T = X − A. The recurrence on screen uses the coefficients of P, Q and H = Q G′ in T. Start at U(0) = 0. Stay inside the distance to the nearest complex zero of Q for guaranteed convergence.

**Oscillatory endpoints.** A definite integral requires convergence at each endpoint separately. Try `INT(SIN(A*LN(TAN(X)))/(SIN(X)*COS(X))^B:0:PI/2)`. B is the denominator exponent. Substituting t = ln(tan X) gives (2 cosh t)^(B−1) sin(A t). For real A ≠ 0 this is absolutely integrable when B < 1 and divergent otherwise. For A = 0 it vanishes. Replacing t by t^3 in the sine makes the boundary B = 1 conditionally convergent when A ≠ 0. The power-phase rule accepts positive integer powers up to 16, with symmetry used only after testing the tails. A symmetric principal value alone does not count as convergence.

**Series of beta integrals.** In `INT(EXP(SIN(X))*COS(LN(SIN(X))))`, N indexes the exponential series. BINC is the unregularized incomplete beta function. Each term has parameter (1+i+N)/2. The same approach allows a positive sine or cosine w, a weight w^m with m > −1, an exponential exp(c w^q) with q > 0, a scaled and shifted logarithmic phase, and a matching change of variable.

For nested logarithms, start with `INT(SIN(LN(SIN(LN(SIN(X))))))`. Select Z0 at one point in the same connected interval as X. Every logarithm must have a positive argument throughout that interval. J0 integrates the imaginary power of the innermost wave from the base point. Each J above it expands another layer by the generalized binomial theorem. BIN denotes the binomial coefficient. Finish the finite K sum at each N, then take the infinite sum. For multiple layers evaluate lower J functions first. The series converges locally uniformly on compact subintervals of the chosen branch. Near a zero it can converge slowly. Use a separate constant on each component.

These are symbolic series. The calculator displays their definitions and does not evaluate arbitrary infinite sums numerically. For either beta series, wrap the original INT in DER to differentiate with respect to the integration variable, keeping the other parameters fixed.

### Nested exponentials, logarithmic factors and full intervals

Try these two commands in order.

    INT(2*X*(1-EXP(-X^2))*EXP(EXP(X^2)))
    INT(2*X*(1-2*EXP(-X^2))*EXP(EXP(X^2)))

Writing u = exp(X²) turns both integrals into sums of integer powers of u times exp(u). The coefficient of Ei(u) cancels in the first answer. In the second it is −1. More generally the change of variable u = exp(H) works when the remaining factor divided by H′ is a finite Laurent polynomial in u. NovaCAS tries powers from −8 to 8 and a constant nonzero multiplier in exp(c u).

The same recurrence works with other substitutions when u times the remaining factor divided by u′ reduces to integer powers of u. Compare these two inputs.

    INT((1-1/X)*EXP(X)/X)
    INT((1-1/SIN(X))*COS(X)*EXP(SIN(X))/SIN(X))

Both give exp(u)/u + C with the appropriate choice of u. The first excludes X = 0 and the second excludes every zero of sin X. If you write u as exp(ln X), the real logarithm still requires X > 0.

A different method handles repeated poles. Try this integral.

    INT(((2*X^2+1)*LN(X)-1)*EXP(X^2)/LN(X)^2)

For exp(G) P/D^s with a nonpolynomial D, the solver also tries exp(G) U/D^(s−1). It matches D U′ + (D G′ − (s−1) D′) U against P by exact coefficient elimination. The search covers polynomial U up to degree 6 and pole orders 2 through 8, subject to available space. A zero residual certifies the primitive. Failure leaves the question of elementary integrability open. Keep the restrictions printed below the result. In this example X must be positive and different from 1.

**Symmetry and endpoint behavior.** Use radians. The following examples require the full interval shown. Swapping the bounds reverses the sign of a convergent integral.

    INT((1-A*COS(X))/(1-2*A*COS(X)+A^2):0:PI)
    INT(SIN(LN(SIN(X)))*LN(1+COS(X)):0:PI)
    INT(SIN(LN(TAN(X))^3+A*LN(TAN(X)))/SIN(2*X)^B:0:PI/2)
    INT(SIN(LN(TAN(X))^2)/ABS(LN(TAN(X)))^A/SIN(2*X):0:PI/2)

For the first integral, SIGN(0) = 0 gives π/2 at both A = 1 and A = −1. The second uses reflection about the midpoint. BETA is the complete beta function and PSI is the logarithmic derivative of Γ. Read the local Z printed below the expression before taking its imaginary part.

In the last two examples, t = ln(tan X) takes the interval to the whole real line. For the cubic phase, both tails converge absolutely for B < 1 and conditionally for B = 1. For B > 1 the tails diverge even though the integrand is odd in t. For the final example set Z = (1−A)/2 first. At Z = 0 use the separate value π/4. The ordinary integral exists precisely for −1 < A < 3. Use the arrows to see every branch. Ans skips formulas that depend on a local parameter or separate convergence conditions.

**Logarithmic periods.** On (0,1), t = −ln X turns X^(A−1) dX into an exponential weight. With A > 0 the contributions from successive periods of |sin t| form a geometric series.

    INT(X^(A-1)*ABS(SIN(LN(X))):0:1)
    INT(X^(A-1)*SIN(LN(ABS(SIN(LN(X))))):0:1)

The second answer uses Γ at complex arguments. IM and RE take the imaginary and real parts of a whole expression. These formulas describe exact values. The handheld does not evaluate arbitrary complex gamma functions numerically. Use INT at the top level for these interval transforms. They rely on recognized weights, phases and domain conditions. The logarithmic phase polynomial may have degree up to 16. General polynomial phases and arbitrary intervals remain outside their scope.
