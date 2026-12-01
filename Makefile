PYTHON ?= python
.PHONY: verify reproduce sources analyze
verify:
	$(PYTHON) -m tools.verify
reproduce:
	$(PYTHON) -m tools.reproduce
sources:
	$(PYTHON) -m tools.sources
analyze:
	$(PYTHON) -m tools.analyze
	$(PYTHON) -m tools.depth
