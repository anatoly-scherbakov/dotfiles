# Python rules

**PY01**: Lint with [wemake-python-styleguide](https://wemake-python-styleguide.readthedocs.io/) through flake8. In `.flake8`, set `select = WPS`. Exclude `.venv`, vendored code, and submodules.

**PY02**: Check types with [ty](https://docs.astral.sh/ty/). Set `python-version` in `[tool.ty.environment]` to match the Python version of the project.

**PY03**: Declare parameter types and return types. ty misses errors in functions without declared types. In the Ruff configuration, add `ANN001`, `ANN002`, `ANN003`, `ANN201`, and `ANN202` to `extend-select`.

**PY04**: Use [jeeves-shell](https://jeeves.sh/) for project management commands. Follow the `jeeves` skill to add or change them.

**PY05**: Provide a `j lint` command that runs `ruff check`, `flake8`, and `ty check` on the code of the project.

**PY06**: Add `jeeves-shell`, `wemake-python-styleguide`, `ty`, and `ruff` as development dependencies. Use the existing dependency manager of the project. Follow the `make-venv` skill to identify it.

**PY07**: In a project with a `jeeves` package, configure flake8 for `jeeves/__init__.py`. Ignore `WPS412` for that file in `per-file-ignores`, because Jeeves finds commands through its imports. Set `allowed-module-metadata = __all__`.

**PY08**: Always use [ruamel.yaml](https://yaml.dev/doc/ruamel.yaml/) for YAML, never PyYAML. ruamel.yaml [defaults to YAML 1.2](https://yaml.dev/doc/ruamel.yaml/pyyaml/). PyYAML reads YAML 1.1, where `yes` is a boolean, `010` is 8, and `12:30` is 750. For plain data, use `YAML(typ="safe", pure=True)`: without `pure=True`, [the C loader can apply YAML 1.1 rules](https://yaml.dev/doc/ruamel.yaml/basicuse/). To edit a file and keep its comments, use `YAML()`. If another tool reads your output with PyYAML, as MkDocs does, quote the strings that YAML 1.1 reads as booleans or numbers, such as `yes` and `12:30`.

**PY09**: Block PyYAML with the Ruff rule [`TID251`](https://docs.astral.sh/ruff/rules/banned-api/). Its import name is `yaml`. The ban covers `import yaml` and `from yaml import …`, and it permits `ruamel.yaml`. Remove `pyyaml` from the direct dependencies too. Merge these settings into the Ruff configuration:

```toml
[tool.ruff.lint]
extend-select = ["TID251"]

[tool.ruff.lint.flake8-tidy-imports.banned-api]
"yaml" = { msg = "Use ruamel.yaml: PyYAML reads YAML 1.1." }
```

To check the ban, run `ruff check` on a temporary file that contains `import yaml`. Ruff must report `TID251`.

**PY10**: Prefer an existing library to your own implementation. Before you write code for a file format, a protocol, or a common algorithm, look in the Python standard library, then in the dependencies of the project, then on PyPI for a maintained package. For example, build a PDF from images with [img2pdf](https://pypi.org/project/img2pdf/) instead of writing PDF objects. Write your own implementation only when no library fits, and give the reason in a comment.
