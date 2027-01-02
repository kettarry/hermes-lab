EMPTY_TREE ?= $(shell git hash-object -t tree /dev/null)

.PHONY: ci
ci:
	git diff --cached --check "$(EMPTY_TREE)"
ifdef GITHUB_ACTIONS
	python -m pip install -r requirements.txt
endif
	python -m unittest discover -s examples
	python -m unittest discover -s tests
	python src/build.py
	python src/check.py
	git diff --exit-code -- docs/
	test -z "$$(git ls-files --others --exclude-standard -- docs/)"
