EMPTY_TREE ?= $(shell git hash-object -t tree /dev/null)

.PHONY: ci
ci:
	git diff --cached --check "$(EMPTY_TREE)"
ifdef GITHUB_ACTIONS
	python -m pip install -r requirements.txt
endif
	python src/build.py
	python src/check.py
	git diff --exit-code -- docs/
