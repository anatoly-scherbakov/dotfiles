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

**PY11**: Build pure Python packages with [uv_build](https://docs.astral.sh/uv/concepts/build-backend/), not with Hatchling. Keep the upper bound on its version, as the uv documentation recommends. Set the lower bound no higher than the installed `uv`, which then builds with its own copy of `uv_build`. By default, `uv_build` looks for the package in `src/`. If the package is in the project root, set `module-root = ""`:

```toml
[build-system]
requires = ["uv_build>=0.9.7,<0.15"]
build-backend = "uv_build"

[tool.uv.build-backend]
module-root = ""
```

`uv_build` cannot build extension modules. Keep the existing build backend of a project that has them, or that is not managed with uv.

**PY12**: Keep verbatim text longer than 3 lines in its own file, not in a Python string. This applies most of all to text in a query language or a structured format, which needs its own syntax highlighting: SPARQL (`.rq`), SQL, Turtle, HTML, CSS, YAML. Docstrings, regular expressions, and the short data of one test can stay in the code.

- Put the file in the package, next to the code that uses it. Check that the built wheel contains it.
- Read it when it is needed, and cache it in memory:

```python
from functools import cache
from importlib.resources import files


@cache
def read_resource(name: str) -> str:
    return files('package_name').joinpath(name).read_text(encoding='utf-8')
```

- If the text needs values, make the file a [Jinja2](https://jinja.palletsprojects.com/) template. Put `.j2` before the extension of its language, so that editors still highlight it: `labels.j2.rq`, `report.j2.html`. Do not use `str.format`, `string.Template`, or a placeholder of your own: their marks can be valid syntax in the language, as `$name` is in SPARQL.
- Use one `Environment` for the templates. It caches them in memory. `StrictUndefined` makes a forgotten value an error:

```python
from jinja2 import Environment, PackageLoader, StrictUndefined

TEMPLATES = Environment(
    loader=PackageLoader('package_name', 'queries'),
    undefined=StrictUndefined,
    trim_blocks=True,
    lstrip_blocks=True,
)
```

- Jinja2 does not escape values by default. For HTML, set `autoescape=True`. For a query language, give values to the parameters of the database driver, as in SQL. If there are none, as in SPARQL, write each value with the serializer of an RDF library.

**PY13**: Strongly prefer type annotations to the same information in a docstring. Tools check annotations, and documentation generators read them.

- Use the most specific type that exists, such as `pyoxigraph.NamedNode` for an IRI, `Path` for a path, or `Literal['en', 'de']` for a closed set of values. Do not use `str` with an explanation.
- Describe a parameter, an attribute, or a return value with `Annotated` and `Doc` from [annotated-doc](https://pypi.org/project/annotated-doc/), not in an `Args:`, `Attributes:`, or `Returns:` section. Omit the description when the name and the type already say it:

```python
from typing import Annotated

from annotated_doc import Doc


def draw_item(
    iri: Annotated[NamedNode, Doc('The item, such as `http://www.wikidata.org/entity/Q8588`.')],
) -> str:
    """Draw the statements of a Wikidata item as Mermaid."""
```

- Keep `Raises:` in the docstring. Python has [no annotation for exceptions](https://peps.python.org/pep-0484/#exceptions).
- To show the descriptions with mkdocstrings, add the extension [griffe-typingdoc](https://github.com/mkdocstrings/griffe-typingdoc) as `griffe_typingdoc`, and set `unwrap_annotated: true`. Without that option, the page shows the whole `Annotated[…]` text as the type.
