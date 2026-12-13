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
