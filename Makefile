# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

# Python that creates the virtual environments `.venv`, `.venv-mazegen` and
# `.venv-run`: it must be 3.10 or newer. To use another one, for example:
# `make install PYTHON=python3.13`.
PYTHON ?= python3

# `source` does not exist in every `sh`: use bash, as in pyproject.toml.
SHELL = /bin/bash

# Configuration file that the application reads. To use another one:
# `make run CONFIG=other.txt`.
CONFIG ?= config.txt

# Options of `mypy` that the subject asks for.
MYPY_FLAGS = --warn-return-any --warn-unused-ignores --ignore-missing-imports \
    --disallow-untyped-defs --check-untyped-defs


# Show the rules of this file, grouped by environment. First rule of the file,
# so that a bare `make` shows it. The colours are used only if the output is
# a terminal: in a file or in a pipe the escape sequences would be written as
# they are.
help:
	@if [ -t 1 ]; then \
	    BLUE=$$(printf '\033[94m'); \
	    GREY=$$(printf '\033[90m'); \
	    CYAN=$$(printf '\033[1;36m'); \
	    BOLD=$$(printf '\033[1m'); \
	    RESET=$$(printf '\033[0m'); \
	fi; \
	title() { printf '%s%s%s\n\n' "$$CYAN" "$$1" "$$RESET"; }; \
	row() { printf '  %s%-20s%s %s\n' "$$BOLD" "$$1" "$$RESET" "$$2"; \
	if [ -n "$$3" ]; then printf '  %-20s %s\n' '' "$$3"; fi; }; \
	printf '\n%s' "$$BLUE"; \
	printf '   %s\n' \
	'╔════════╦══════════════════════════════╦═══════════════════════╗' \
	'║        ║                              ║                       ►' \
	'║   ▄▀▀█ ║    ║ █▄ ▄█                   ║    ║ ▀█               ║' \
	'║  ▀▀  █ ║ ▄▄ ║ █ █ █  ▀▀▀▄ ▀▀▀█▀ ▄▀▀▀▄ ║ ▄▄ ║  █  █▄▀▀▄ ▄▀▀▀█  ║' \
	'║  █ ▀▀█ ║    ║ █   █ ▄▀▀▀█  ▄▀   █▀▀▀▀ ║    ║  █  █   █  ▀▀▀█  ║' \
	'║  ▀   ▀ ║    ║ ▀   ▀  ▀▀▀▀ ▀▀▀▀▀  ▀▀▀▀ ║    ║ ▀▀  ▀   ▀  ▀▀▀   ║' \
	'►             ║                              ║                  ║' \
	'╚═════════════╩══════════════════════════════╩══════════════════╝'; \
	printf '%s\n' "$$RESET"; \
	printf '      %s%s%s\n\n\n' "$$GREY" \
	'Developed by Alessio Severi and James Gonzales Oyolo' "$$RESET"; \
	title 'Development (.venv)'; \
	row install 'create .venv and install the tools and the libraries'; \
	row lint 'flake8 and mypy with the options of the subject'; \
	row lint-strict 'flake8 and mypy --strict'; \
	row check 'lint-strict, ruff on the docstrings and pytest'; \
	row run 'run the application with $(CONFIG)'; \
	row debug 'run the application under pdb'; \
	printf '\n\n'; \
	title 'Package (.venv-mazegen)'; \
	row build-package \
	'create .venv-mazegen and install the tool build in it' \
	'then build the source archive of mazegen in dist/'; \
	row test-package \
	'build-package, install the archive in .venv-mazegen' \
	'and run the checks on the extracted folder'; \
	printf '\n\n'; \
	title 'Run with the package (.venv-run)'; \
	row run-with-package \
	'build-package, install the archive in a new .venv-run' \
	'with the other libraries; run the application from there'; \
	printf '\n\n'; \
	title 'Clean'; \
	row clean-pycache 'delete the __pycache__ folders'; \
	row clean 'clean-pycache, and the caches of the tools'; \
	row clean-test-package 'delete the folder extracted by test-package'; \
	row clean-build-package 'delete .venv-mazegen and dist/'; \
	row fclean 'clean, and delete every environment'; \
	printf '\n\n'


# Create the virtual environment `.venv` and install in it the libraries of
# the application and the development tools.
install:
	$(PYTHON) -m venv .venv
	source .venv/bin/activate \
	&& pip install -r requirements-dev.txt


# Check the style (flake8) and the types (mypy) of the whole project, with
# the options that the subject asks for. If flake8 reports something, mypy
# does not run.
lint:
	source .venv/bin/activate \
	&& flake8 . \
	&& mypy . $(MYPY_FLAGS)


# Stricter version of `lint`, optional in the subject: `mypy --strict`
# instead of the flags that the subject asks for, and without ignoring the
# imports of missing modules.
lint-strict:
	source .venv/bin/activate \
	&& flake8 . \
	&& mypy . --strict


# Check the whole project: first `lint-strict`, then the docstrings (ruff)
# and the tests, including the examples in the docstrings (pytest). Without
# the `.`, pytest would only look in `mazegen`, as `testpaths` in
# pyproject.toml says. `--extend-exclude` makes ruff skip the environments
# of the project folder.
check: lint-strict
	source .venv/bin/activate \
	&& ruff check . --extend-exclude ".venv*" \
	&& pytest .


# Run the application with the configuration file given by `CONFIG`.
run:
	source .venv/bin/activate \
	&& python a_maze_ing.py "$(CONFIG)"


# Run the application with the Python debugger (`pdb`), stopped at the first
# line. Main commands, to type at the `(Pdb)` prompt:
#   n         go to the next line of the current function
#   s         execute the current line, stopping inside a function it calls
#   c         continue until the next breakpoint
#   b FILE:N  set a breakpoint at line N of FILE
#   l         list the source code around the current line
#   p EXPR    print the value of EXPR
#   w         print a stack trace
#   h         show the help
#   q         quit the debugger
# The menu takes over the terminal and the `(Pdb)` prompt comes back only
# when it ends: set the breakpoints before the menu starts.
debug:
	source .venv/bin/activate \
	&& python -m pdb a_maze_ing.py "$(CONFIG)"


# Rebuild the source archive of `mazegen` in `dist/` and delete the temporary
# `mazegen.egg-info/` folder that the build leaves (see the header of
# pyproject.toml).
build-package:
	$(PYTHON) -m venv .venv-mazegen
	source .venv-mazegen/bin/activate \
	&& pip install build==1.6.1 \
	&& python -m build --sdist \
	&& rm -rf mazegen.egg-info


# Install the archive with the `dev` extra, check that the installed copy can
# be imported, extract the archive (after deleting any earlier extraction) and
# run the checks on the extracted folder (see pyproject.toml).
test-package: build-package
	source .venv-mazegen/bin/activate \
	&& pip install "dist/mazegen-1.2.0.tar.gz[dev]" \
	&& python -I -c "import mazegen; print(mazegen.__file__)" \
	&& rm -rf .venv-mazegen/mazegen-1.2.0 \
	&& tar xzf dist/mazegen-1.2.0.tar.gz -C .venv-mazegen \
	&& rm -rf dist \
	&& cd .venv-mazegen/mazegen-1.2.0 \
	&& flake8 mazegen \
	&& mypy mazegen --strict \
	&& ruff check mazegen \
	&& pytest


# Delete the folder that `test-package` extracts from the archive in
# `.venv-mazegen`, with the caches that the checks leave in it. The
# environment `.venv-mazegen` and the package installed in it are not touched.
clean-test-package:
	rm -rf .venv-mazegen/mazegen-1.2.0


# Delete what `build-package` leaves: the environment `.venv-mazegen` (with
# the extracted folder and anything you put in it, such as a dev/ folder of
# your own) and `dist/`. Use it to start again, for example to change the
# Python of the environment.
clean-build-package:
	rm -rf .venv-mazegen dist


# Try the archive built by `build-package` with the application, as the
# evaluation does: in a new environment, `.venv-run`, with a copy of the
# application that does not contain the folder `mazegen`, so that Python can
# only use the installed package. The environment is created again every
# time. `CONFIG` must be a file of the root folder.
run-with-package: build-package
	rm -rf .venv-run
	$(PYTHON) -m venv .venv-run
	mkdir .venv-run/app
	cp -R a_maze_ing.py theme.py graphics graphics_utils menu nio \
	"$(CONFIG)" .venv-run/app
	source .venv-run/bin/activate \
	&& pip install dist/mazegen-1.2.0.tar.gz -r requirements.txt \
	&& rm -rf dist \
	&& cd .venv-run/app \
	&& python -I -c "import mazegen; print(mazegen.__file__)" \
	&& python a_maze_ing.py "$(CONFIG)"


# Delete the folders `__pycache__` of the project (the ones inside the
# environments stay).
clean-pycache:
	find . -path "./.venv*" -prune -o -name __pycache__ -type d \
	-exec rm -rf {} +


# Delete the caches that the tools leave in the project: the folders
# `__pycache__` (the ones inside the environments stay), `.mypy_cache`,
# `.ruff_cache` and `.pytest_cache`. The archive at the root, the
# environments and `dist/` are not touched.
clean: clean-pycache
	rm -rf .mypy_cache .ruff_cache .pytest_cache


# Delete what `clean` and `clean-build-package` delete, and also the
# environments `.venv` and `.venv-run`. The archive at the root is not
# touched. `make install` creates `.venv` again.
fclean: clean clean-build-package
	rm -rf .venv .venv-run


.PHONY: help install lint lint-strict check run debug \
	build-package test-package clean-test-package clean-build-package \
	run-with-package clean-pycache clean fclean
