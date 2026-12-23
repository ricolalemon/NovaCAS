SPASM ?= spasm
PYTHON ?= python3

all:
	SPASM=$(SPASM) $(PYTHON) tools/build.py

test: all
	$(PYTHON) tests/check.py

verify: test
	$(MAKE) pages
	$(PYTHON) tests/packing.py
	$(PYTHON) tests/bounds.py
	$(PYTHON) tests/treecheck.py
	$(PYTHON) tests/kernelcheck.py
	$(PYTHON) tests/seriescheck.py
	$(PYTHON) tests/normalized.py
	$(PYTHON) tests/polyguard.py
	$(PYTHON) tests/fpcore.py
	$(PYTHON) tests/fpfunc.py
	$(PYTHON) tests/numeric.py
	$(PYTHON) tests/spectral.py
	$(PYTHON) tests/complexroots.py
	$(PYTHON) tests/inequalities.py
	$(PYTHON) tests/equations.py
	$(PYTHON) tests/groebner.py
	$(PYTHON) tests/derivatives.py
	$(PYTHON) tests/sequences.py
	$(PYTHON) tests/geometric.py
	$(PYTHON) tests/rational_ops.py
	$(PYTHON) tests/ratint.py
	$(PYTHON) tests/quartics.py
	$(PYTHON) tests/inner_rat.py
	$(PYTHON) tests/telescoping.py
	$(PYTHON) tests/limits.py
	$(PYTHON) tests/sparse.py
	$(PYTHON) tests/multifactor.py
	$(PYTHON) tests/power.py
	$(PYTHON) tests/advanced.py
	$(PYTHON) tests/challenge.py
	$(PYTHON) tests/largepoly.py
	$(PYTHON) tests/forced.py
	$(PYTHON) tests/odesum.py
	$(PYTHON) tests/odepoints.py
	$(PYTHON) tests/expintegrals.py
	$(PYTHON) tests/wide.py
	$(PYTHON) tests/fastints.py
	$(PYTHON) tests/surds.py
	$(PYTHON) tests/frontier.py
	$(PYTHON) tests/chains.py
	$(PYTHON) tests/domains.py
	$(PYTHON) tests/definite.py
	$(PYTHON) tests/extended_integrals.py
	$(PYTHON) tests/harmonics.py
	$(PYTHON) tests/moments.py
	$(PYTHON) tests/logbound.py
	$(PYTHON) tests/lambert.py
	$(PYTHON) tests/quadratic.py
	$(PYTHON) tests/special.py
	$(PYTHON) tests/reuse.py
	$(PYTHON) tests/guides.py
	$(PYTHON) tests/tasks.py
	$(PYTHON) tests/keytime.py
	$(PYTHON) tests/burst.py
	$(PYTHON) tests/interaction.py
	$(PYTHON) tests/endkeys.py
	$(PYTHON) tests/entry.py
	$(PYTHON) tests/completion.py
	$(PYTHON) tests/cancel.py
	$(PYTHON) tests/readback50.py
	$(PYTHON) tests/readback80.py
	$(PYTHON) tests/linkdata.py
	$(PYTHON) tests/nova9_math.py
	$(PYTHON) tests/nova9_cases.py
	$(PYTHON) tests/nova9_ui.py
	$(PYTHON) tests/nova9_guard.py
	$(PYTHON) tests/tails91.py
	$(PYTHON) tests/transfer91.py
	$(PYTHON) tests/display91.py
	$(PYTHON) tests/bytecode92.py
	$(PYTHON) tests/branch92.py
	$(PYTHON) tests/integrals92.py
	$(PYTHON) tests/variables92.py
	$(PYTHON) tests/closure93.py
	$(PYTHON) tests/polygamma93.py
	$(PYTHON) tests/kummer93.py
	$(PYTHON) tests/ein94.py
	$(PYTHON) tests/far94.py
	$(PYTHON) tests/moments94.py
	$(PYTHON) tests/liveplan91.py
	$(PYTHON) tests/liveplan92.py
	$(PYTHON) tests/liveplan93.py
	$(PYTHON) tests/liveplan94.py
	node tests/preview.cjs
	$(PYTHON) tests/keyguide.py
	$(PYTHON) tests/intervals81.py
	$(PYTHON) tests/readback90.py
	$(PYTHON) tests/launch90.py
	$(PYTHON) tests/readback91.py
	$(PYTHON) tests/readback92.py
	$(PYTHON) tests/readback93.py
	$(PYTHON) tests/speed94.py
	$(PYTHON) tests/readback94.py
	$(PYTHON) tests/exit941.py
	$(PYTHON) tests/readback941.py
	$(PYTHON) tests/points95.py
	$(PYTHON) tests/readback95.py
	$(PYTHON) tests/symbolic96.py
	$(PYTHON) tests/wave97.py
	$(PYTHON) tests/risch98.py
	$(PYTHON) tests/transform99.py
	$(PYTHON) tests/idle951.py
	$(PYTHON) tests/readback951.py
	$(PYTHON) tests/readback96.py
	$(PYTHON) tests/samples96.py
	$(PYTHON) ./tests/check_release.py . --gate > build/release96.json
	node tests/keyguide.cjs --verify-exercises

guides:
	$(PYTHON) tests/compare90.py

browser:
	node tests/browser.cjs
	node tests/busy.cjs
	node tests/lesson-web.cjs

.PHONY: all test verify guides browser

web: all
	$(MAKE) pages

pages:
	$(PYTHON) preview/build.py node_modules
	$(MAKE) guides

.PHONY: web pages

.PHONY: release
release: verify
	$(PYTHON) tools/distribute.py
	$(PYTHON) tests/packages96.py
