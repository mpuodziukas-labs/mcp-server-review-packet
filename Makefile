PY ?= python3
.PHONY: test mutants regen heldout
test:
	$(PY) evaluate.py
	$(PY) -m pytest -q
mutants:
	$(PY) mutants.py
regen:
	$(PY) evaluate.py
heldout:
	$(PY) heldout.py

.PHONY: selftest
selftest: mutants  ## planted-bug run: every planted bug must be caught
