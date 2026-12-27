---
name: assurance
description: State what a software project claims to do, which evidence it wants for that claim, and which evidence it has, as a color-coded grid of assurance techniques (from "looks OK" to formal proof) built from linked data in the project's documentation. Use when asked how certain we are that a project works, to set up, update or review its assurance grid, or to recommend which test, review or proof to add next.
---

# Assurance

An assurance grid shows the evidence that a project wants for its claim, and the
state of that evidence. Columns are how a technique learns about the
software. Rows are how much of reality it includes.

Read and apply [rules.md](rules.md). Follow the installed `sparqld` skill to write
and validate YAML-LD, and the `mkdocs` skill to change documentation.

## Resources

| File | Use |
|---|---|
| [techniques.yamlld](techniques.yamlld) | The catalog: each technique's cell, definition, what it tells you and what it misses |
| [template.md](template.md) | Starting point for the project's page |
| [contexts/assurance.jsonld](contexts/assurance.jsonld) | Self-registering context `urn:assurance:context` |
| [vocabulary.yamlld](vocabulary.yamlld) | Our own terms; the rest are [OntoGSN](https://w3id.org/OntoGSN/ontology) and [EARL](https://www.w3.org/TR/EARL10-Schema/) |
| [site/](site/) | Queries, templates, technique page and stylesheet for MkDocs |
| [sources.md](sources.md) | Background: the publications behind the design. Not needed to run the skill |
| [check.rq](check.rq) | Finds mistakes in the data; no rows means none found |

## Set up a project

1. Use the project's MkDocs site with the Material theme, which the tooltips need. If
   it has none, propose one and wait for the user's answer.
2. Copy the files:

   | From this skill | To the project |
   |---|---|
   | `contexts/assurance.jsonld`, `techniques.yamlld`, `site/assurance.css`, `site/techniques.md` | `docs/assurance/` |
   | `site/*.rq`, `site/*.jinja` | `assurance/` beside `mkdocs.yml` |

3. Add `mkdocs-macros-sparqld` to the documentation dependencies. Merge this into
   `mkdocs.yml`:

   ```yaml
   theme:
     name: material
     features:
       - content.footnote.tooltips
   markdown_extensions:
     - admonition
     - attr_list
     - md_in_html
   plugins:
     - macros:
         modules: [mkdocs_macros_sparqld]
         include_dir: assurance
         on_error_fail: true
         render_by_default: false
   extra_css:
     - assurance/assurance.css
   ```

   If the project already uses the macros plugin, do not add `render_by_default`: its
   pages may need macros. If `mkdocs.yml` has no `plugins`, also add `search`, because
   the list replaces the default. If the project already sets `include_dir`, put the `.jinja`
   files there. Keep an existing
   `module_name`; it works beside `modules`. Put the page under the project section of
   the navigation, not in a top-level tab.
4. Make sure that `sparqld.toml`, when present, includes `docs/assurance/` and
   leaves out the built site: a second copy of the context stops the load.
5. Read the project's code, tests and documentation. Propose the claim, then
   the wanted evidence. The user confirms both.
6. Write `docs/assurance/index.md` from the template. Record the evidence that
   exists.
7. Validate.

## Update

Check each recorded result again and write its new outcome and date. Look for new
doubts, and for doubts that you can now refute. Then validate.

## Recommend the next step

Name one next step, in this order: evidence whose result failed, a doubt about
evidence that the user relies on, evidence without a result. Give its technique, what
it would tell the user, and what it would still miss. The user can also decide that
evidence is no longer wanted.

## Validate

1. Run `check.rq` through the project's `sparqld` MCP server and fix every row. If the
   project has no such server, run it over HTTP from the project root:

   ```sh
   sparqld --directory docs http --port 7737 --no-watch
   ```

   ```sh
   curl --data-binary @<this skill>/check.rq -H 'Content-Type: application/sparql-query' \
     http://127.0.0.1:7737/
   ```

   Stop the server afterwards.
2. Build the site with `mkdocs build --strict`.
3. Look at the rendered grid in a browser. Compare each colored cell with the data, in light
   and in dark mode. Open the tooltips on a header and on a verdict.
