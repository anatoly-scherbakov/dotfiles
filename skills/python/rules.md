# Python rules

**PY01**: Lint with [wemake-python-styleguide](https://wemake-python-styleguide.readthedocs.io/) through flake8. In `.flake8`, set `select = WPS`. Exclude `.venv`, vendored code, and submodules.

**PY02**: Check types with [ty](https://docs.astral.sh/ty/). Set `python-version` in `[tool.ty.environment]` to match the Python version of the project.

**PY03**: Declare parameter types and return types. ty misses errors in functions without declared types. In the Ruff configuration, add `ANN001`, `ANN002`, `ANN003`, `ANN201`, and `ANN202` to `extend-select`.

**PY04**: Use [jeeves-shell](https://jeeves.sh/) for project management commands. Follow the `jeeves` skill to add or change them.

**PY05**: Provide a `j lint` command that runs `ruff check`, `flake8`, and `ty check` on the code of the project.

**PY06**: Add `jeeves-shell`, `wemake-python-styleguide`, `ty`, and `ruff` as development dependencies. Use the existing dependency manager of the project. Follow the `make-venv` skill to identify it.

**PY07**: In a project with a `jeeves` package, configure flake8 for `jeeves/__init__.py`. Ignore `WPS412` for that file in `per-file-ignores`, because Jeeves finds commands through its imports. Set `allowed-module-metadata = __all__`.
