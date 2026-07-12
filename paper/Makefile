PYTHON ?= python3

.PHONY: data figures tables validate pdf all clean

data:
	@test -s data/experiment_registry.csv
	@test -s data/evidence_registry.csv

figures: data
	$(PYTHON) scripts/build_figures.py

tables: data
	$(PYTHON) scripts/build_tables.py

validate: tables
	$(PYTHON) scripts/validate_claims.py

pdf: figures tables
	@if command -v latexmk >/dev/null 2>&1; then \
		latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex; \
	elif command -v tectonic >/dev/null 2>&1; then \
		tectonic --keep-logs --keep-intermediates main.tex; \
	elif command -v pdflatex >/dev/null 2>&1; then \
		pdflatex -interaction=nonstopmode -halt-on-error main.tex && \
		bibtex main && \
		pdflatex -interaction=nonstopmode -halt-on-error main.tex && \
		pdflatex -interaction=nonstopmode -halt-on-error main.tex; \
	else \
		echo "No LaTeX compiler found (latexmk, tectonic, or pdflatex)." >&2; exit 1; \
	fi

all: figures tables validate pdf

clean:
	-rm -f main.aux main.bbl main.blg main.log main.out main.run.xml main.synctex.gz main.toc
