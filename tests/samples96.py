"""Numerical spot checks of the 17 formulas in the TI-84 Plus gallery.

The expressions below are independent transcriptions of the displayed
answers. For indefinite integrals compare the numerical derivative with
the integrand. For definite integrals compare quadrature with the formula.
"""

from mpmath import mp as m

m.dps = 52
s, c, ex, ln, p = m.sin, m.cos, m.exp, m.ln, m.pi
i = m.j
checks = []


def check(index, method, value, expected, param):
    err = abs(value - expected) / max(1, abs(expected))
    assert err < m.mpf("1e-38"), (index, err)
    checks.append(
        dict(
            number=index,
            method=method,
            parameter=param,
            value=m.nstr(value, 34),
            expected=m.nstr(expected, 34),
            scaled_error=m.nstr(err, 5),
        )
    )


def diff(index, F, f, points):
    for label, x in points:
        check(index, "derivative", m.diff(F, x), f(x), label)


pts = [("x = " + str(x), m.mpf(x)) for x in ["-0.5", "0.25", "0.75"]]
for n, power in [(1, 2), (17, 3)]:
    diff(
        n,
        lambda x: ex(ex(x**power)) / ex(x**power),
        lambda x: power * x ** (power - 1) * (1 - ex(-(x**power))) * ex(ex(x**power)),
        pts,
    )
diff(
    2,
    lambda x: 2 * ex(ex(x * x)) / ex(x * x) - m.ei(ex(x * x)),
    lambda x: 2 * x * (1 - 2 * ex(-x * x)) * ex(ex(x * x)),
    pts,
)
diff(
    3,
    lambda x: ex(ex(x)) / (x + ex(x)),
    lambda x: ex(ex(x)) * (ex(2 * x) + (x - 1) * ex(x) - 1) / (x + ex(x)) ** 2,
    pts,
)
diff(
    4,
    lambda x: x * ex(x * x) / ln(x),
    lambda x: ((2 * x * x + 1) * ln(x) - 1) * ex(x * x) / ln(x) ** 2,
    pts[1:] + [("x = 1.5", m.mpf("1.5"))],
)
a = (1 + i) / 2
diff(
    16,
    lambda x: m.im(ex(i * ln(2)) * m.betainc(a, a, 0, (1 - c(x)) / 2)),
    lambda x: s(ln(s(x))),
    [
        (l, p * v)
        for l, v in [
            ("x = π/4", 0.25),
            ("x = π/2", 0.5),
            ("x = 3π/4", 0.75),
            ("x = 9π/4", 2.25),
        ]
    ],
)
for x in map(m.mpf, [-2, -0.5, 0, 0.5, 2]):
    q = lambda t: 1 - 2 * x * c(t) + x * x
    check(
        5,
        "quadrature",
        m.quad(lambda t: (1 - x * c(t)) / q(t), [0, p]),
        p * (1 - m.sign(x * x - 1)) / 2,
        "A = " + str(x),
    )
    check(
        6,
        "quadrature",
        m.quad(lambda t: ln(q(t)), [0, p]),
        p * ln((x * x + abs(1 - x * x) + 1) / 2),
        "A = " + str(x),
    )
for x in map(m.mpf, [0.5, 1, 2]):
    avg = lambda t: (ex(-x * t) + ex(x * (t - p))) / (1 - ex(-p * x))
    val = m.quad(lambda t: avg(t) * s(ln(s(t))), [0, p / 2])
    check(
        13,
        "period",
        m.quad(lambda t: avg(t) * s(t), [0, p / 2]),
        1 / ((x * x + 1) * m.tanh(x * p / 2)),
        "A = " + str(x),
    )
    if x == 1:
        check(14, "period", val, -p * s(ln(2)) / (2 * m.sinh(p / 2)), "0 < x < 1")
    check(
        15,
        "period",
        val,
        m.im(
            ex(-i * ln(2))
            * p
            * m.gamma(1 + i)
            / (
                2
                * m.sinh(x * p / 2)
                * m.gamma(1 + i * (x + 1) / 2)
                * m.gamma(1 + i * (1 - x) / 2)
            )
        ),
        "A = " + str(x),
    )
    check(
        11,
        "quadrature",
        m.quad(lambda t: s(ln(s(t))) / (1 + m.tan(t / 2) ** x), [0, p / 2, p]),
        m.im(m.beta(a, 0.5) / 2),
        "A = " + str(x),
    )
check(
    12,
    "quadrature",
    m.quad(lambda t: s(ln(s(t))) * (ln(2) + 2 * ln(c(t / 2))), [0, p / 2, p]),
    m.im(m.beta(a, 0.5) * (m.digamma(a) - m.digamma(a + 0.5)) / 2),
    "0 < x < π",
)
# t = log(tan(x)) maps the open interval to the real line.
# Compute the two improper limits separately. Cases 7 and 10 are even.
for x in map(m.mpf, [0.5, 2]):
    q = (
        m.quad(lambda t: (s(x * t) / t) ** 2, [0, 1])
        + m.mpf(".5")
        - m.quadosc(lambda t: c(2 * x * t) / (2 * t * t), [1, m.inf], omega=2 * x)
    )
    check(7, "oscillatory", q, p * abs(x) / 2, "A = " + str(x))
for x in map(m.mpf, [0.5, 2]):
    halves = []
    for y in (x, -x):
        halves.append(
            m.quadosc(
                lambda t: c(t * t + y * t),
                [0, m.inf],
                zeros=lambda n: m.sqrt(p * (n - m.mpf(".5")) + y * y / 4) - y / 2,
            )
            / 2
        )
    check(
        8,
        "oscillatory",
        sum(halves),
        m.sqrt(p) * c(x * x / 4 - p / 4) / 2,
        "A = " + str(x),
    )
for b in [0, 1]:
    halves = []
    for k in [1, -1]:
        halves.append(
            m.quadosc(
                lambda t: s((k * t) ** 3) * m.sech(t) ** (1 - b) / 2,
                [0, m.inf],
                zeros=lambda n: m.root(n * p, 3),
            )
        )
    check(9, "oscillatory", sum(halves), 0, "A = 0, B = " + str(b))
for x in map(m.mpf, [0, 1, 2]):
    z = (1 - x) / 2
    q = m.quad(lambda t: s(t * t) / t**x, [0, m.sqrt(p)]) + m.quadosc(
        lambda u: s(u) / (2 * u ** ((1 + x) / 2)),
        [p, m.inf],
        zeros=lambda n: (n + 1) * p,
    )
    check(
        10,
        "oscillatory",
        q,
        p / 4 if z == 0 else s(z * p / 2) * m.gamma(1 + z) / (2 * z),
        "A = " + str(x),
    )

assert len(checks) == 49 and {row["number"] for row in checks} == set(range(1, 18))
print("49 numerical samples passed across all 17 hardware examples.")
