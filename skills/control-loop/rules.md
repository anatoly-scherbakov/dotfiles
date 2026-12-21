# Control loop rules

These rules define a correct `CONTROL-LOOP.md`. The `create` mode writes by them and
the `review` mode checks against them. Cite a rule by its number.

## Files

- `C01` A `CONTROL-LOOP.md` describes one loop. It lives in a loop directory, in the
  project root or beside the documents the loop works from (for example a runbook
  directory). The directory holds `CONTROL-LOOP.md`, `STATE.md` and `contexts/`.
- `C02` A `contexts/` directory holds a copy of this skill's
  `contexts/control-loop.jsonld`. It is JSON-LD, never YAML-LD: some knowledge-graph
  importers load every `.yamlld` file in a repository, whatever their file patterns
  say, so a `.yamlld` context would land in the project's graph. The file registers
  `urn:control-loop:context` with `jsonld:Context` and `schema:contentUrl` so
  sparqld uses this local body. Put `contexts/` beside `CONTROL-LOOP.md` when a
  project has one loop; when a project has several loops (nested or sibling), keep
  one shared `contexts/control-loop.jsonld` at a common parent directory (or include
  only one `contexts/**` pattern in `sparqld`), because `sparqld` rejects multiple
  files that register `urn:control-loop:context`.
- `C03` The frontmatter's `"@context"` is `urn:control-loop:context`, then one
  entry with `"@base"` and the project's own prefixes, if any. `"@base"` is the loop
  file's URL on the default branch, so `#loop` and the other ids are the same IRIs in
  every checkout and in the state file. Every other key must be a vocabulary term; any
  unknown key expands into `urn:control-loop:undefined/`, which the check
  reports. Quote every value that starts with `#` (`loop: "#loop"`): unquoted, YAML
  reads it as a comment and drops the value.
- `C04` In a repo that is shared with a customer, write the file so the customer can
  read it: no internal channel ids, no quotes from internal conversation, no
  assessments of people. Name people only the way the repo already names them.

## Shape

- `C05` The root node has `$id: "#loop"`, `$type: ControlLoop`, a `name` and a
  `system` that says in words what the loop controls.
- `C06` The `set-point` is held on every tick. It is free text.
- `C07` The set point's conditions are `clauses`. Each is a `SetPoint` with
  `$id: "#set-point-<name>"`, a short `name` and a `text`. The text is the source of
  truth; a check refines a clause and never replaces its text.
- `C08` Give an `$id` only to a node that something points at: the root, each
  set-point clause (checks and gaps point at it), each sensor and each actuator (the
  state file points at them): `#sensor-<name>`, `#actuator-<name>`. Leave every other
  node without one; queries reach it through its property.
- `C09` Every check `covers` one or more clauses and has a `verdict`. `Verified`: a
  `command` (a command, query or validation) gives the same answer on the same state.
  `Inferred`: a `judge` model reads the text. A clause that only inferred checks cover
  is closed by the supervisor, never by the loop.
- `C10` Every actuator has an `output`, a `gate` and an `action`. `gate` says in words
  what stands between the output and the system: a review, a merge rule, a person's
  yes, or the standing approval that removed it. `action` says what the loop does when
  a gap needs this actuator: `act` when the loop may start the work now, because the
  gate comes later (an agent opens a pull request and the review is the gate);
  `propose` when a person must decide before anything starts. Actuation is
  closed-loop: an actuator finishing (opening a pull request, starting a job, or
  sending a message) never closes a gap; a sensor and check must observe the target
  state holding in the system.
- `C11` The `clock` has a `sample-period` (an `xsd:duration`, such as `PT45M`) and a
  `mechanism`. When the `do` mode runs the loop, the mechanism says so, and the
  sample period is the interval it schedules. An optional `window`
  (`<days> HH:MM-HH:MM UTC`) limits the ticks to those days and hours; a loop with no
  window ticks at all hours. An optional `trigger: gaps` makes a finished agent or a gap
  that opens or closes start a dispatch (`do.md`, *Gap trigger*): the schedule is then
  the 3-hour timer alone, which runs every sensor and check, and the `sample-period` is
  the base of each gap's retry wait. An optional `retry-limit` (an integer, 3 when absent)
  is the number of failed attempts after which a gap is `stuck`. A clock without
  `trigger` works as before.
- `C12` `memory` lists the durable records the loop reads and writes. `state` is
  `STATE.md`, the file beside `CONTROL-LOOP.md` that the `do` mode reads and
  writes every cycle. It is committed when the record changes (a gap opens or closes,
  a gap's status or owner changes, or a `reported` line with news is added): that cycle ships it
  in one pull request that merges once checks pass, under the project's merge rule. A
  cycle that changes only observations leaves it uncommitted.
  A loop directory outside any git repo keeps `STATE.md` there uncommitted.
  It is Markdown-LD in the shape of [state-template.md](state-template.md): each
  sensor's latest `Observation` (SOSA), each `Gap` with the clauses it `breaks` (none when no clause covers it) and
  its `Actuation` (SOSA: the actuator, the `action` taken, the `owner`, the
  `status`, and under `trigger: gaps` the `attempts` and `retry-after`), and what was `reported`. It has the same `"@base"` as the loop file, so
  its references (`"#set-point-…"`, `"#sensor-…"`, `"#actuator-…"`) are the loop
  file's IRIs.
- `C13` A sensor `reads` something concrete: a command, an API call, a query, or an
  agent with its brief. A sensor that reads a channel where the supervisor acts
  returns the supervisor's own actions there too: they close gaps. A controller has
  a `role`. A `WorkInProgressLimit` has a
  `limit`.
- `C14` A part the loop lacks gets a node anyway, with a `status` that says it is
  missing. A limit left out on purpose says so in its `status`, with the decision.
- `C19` **Cascade control.** A loop whose set point another loop sets is an inner
  loop of a cascade. The outer file names it with an `inner-loop` link to a node of
  `$type: ControlLoop` with `$id: "<inner-loop-file-url>#loop"` (so loading both
  files merges the nodes in RDF while loading the outer file alone still passes
  `check.rq`), a `name`, a `system` and a `definition` (its own file). The actuator
  that sets its reference lists the triggers it fires as `reference-inputs` (plain
  strings). The outer loop sets the inner loop's reference and never does the inner
  loop's step: the inner loop senses, compares and acts on its own clock in its own
  agent session.
- `C20` **Adaptive control (nested evolution loop).** A single feedback loop does
  not redesign itself inside its own tick. To catch missed events, stalls, growing
  backlogs, retries, rework or wasted wakes without forcing the supervisor to play
  the outer loop, pair a base operational loop with a separate, slower **adaptive
  control loop** in its own directory and its own agent session.
  - The adaptive loop links to the faster loop with `adapted-loop`: a node of
    `$type: ControlLoop` with `$id: "<adapted-loop-file-url>#loop"`, `name`,
    `system` and `definition`.
  - Its `system` is the faster loop itself (`CONTROL-LOOP.md`, `STATE.md`, sensors,
    checks, scripts and briefs). Its `sample-period` must be strictly slower than
    the adapted loop's `sample-period` (time-scale separation, checked by `check.rq`
    when both loops load together).
  - Its sensors read the adapted loop's `STATE.md`, `CONTROL-LOOP.md`, cycle
    history and clock/watcher health (watcher mode — zero-token vs prompt-driven —
    polling lag, `lastOutcome`, timeouts, `nextDueAt`, `expires`—a dead or slow
    clock blinds the adapted loop), plus independent sweeps of the
    channels or systems where missed events and stalls show up.
  - Its actuators separate in-scope controller fixes (`action: act`: edit the
    adapted loop's `CONTROL-LOOP.md`, watcher filters, checks, queries or scripts
    under existing gates—preferring deterministic checks or fixes over prose
    rules—validate with `check.rq`, and send a message alerting the adapted loop's
    session about the change) from supervisor-gated changes (`action: propose`:
    raise a standalone ADR record where the supervisor reads decisions for policy,
    gate, limit, schedule or guardrail changes).
  - Like cascade control (`C19`), the adaptive loop never does the adapted loop's
    operational work, and each loop remains the sole writer of its own `STATE.md`.
  - Every nested loop (cascade or adaptive) runs in its own agent session; loops
    communicate only by **modifying files** and **passing messages** between
    sessions.

## Sources

- `C15` Read each part from its live definition: the skill, prompt, factory, CI file
  or runbook the loop runs on, on its default branch. Link it with `definition`. A
  stale checkout, an old plan or an earlier session's summary is not a source.
- `C16` A new term goes into both `vocabulary.yamlld` and `contexts/control-loop.jsonld`,
  with a `label` and a `comment` in the vocabulary, and `skos:exactMatch` or
  `skos:closeMatch` to Wikidata when a verified item fits (use the `find-url-for`
  skill). Then copy the updated context into each project that uses the term.

## Body

- `C17` The Markdown body says what the loop is for in two or three sentences, then a
  `## Coverage` section: each clause with no verified check, and each missing part.

## Check

- `C18` A file (the loop file, and the state file when there is one) passes when
  [`check.rq`](check.rq) returns no rows. It lists each file
  sparqld could not load, with the parser's line and column, each key, class or
  value the context does not define, and each reference to a clause, sensor,
  actuator or loop that no file defines, and each open gap with `action: propose`
  whose clause no `Verified` check covers (so every clause in an open `propose`
  gap's `breaks` list must have a `Verified` check), and each gap whose status is
  `closed`
  (a closed, reported gap is deleted from the file). It also lists "loop file not loaded"
  (a run that loaded no loop file, for example 0 files because a pattern matched
  nothing), each `reported` value that is not a string literal (YAML reads an
  unquoted `: ` as a map), each sensor whose latest observation is older
  than one `sample-period` before the newest observation within the same loop, and
  any adaptive loop whose `sample-period` is not strictly slower than its
  `adapted-loop` (when both loop files are loaded). A run that loaded 0
  files, or failed to load any file, is a FAIL: read sparqld's load report
  (`N source files loaded; M source files failed`). Run it with sparqld 0.1.7 or newer
  (see the skill's Prerequisite). If `sparqld` is missing or older, propose
  `cargo install sparqld` (with `--force` when upgrading) and do not treat the
  check as passed until that version is available. Run it through the
  project's `control-loop` MCP server (the `sparqld` skill), set up locally so it
  is not committed:
  - Claude Code: `claude mcp add --scope local control-loop -- sparqld mcp --pattern '<directory>/CONTROL-LOOP.md' --pattern '<directory>/STATE.md' --pattern '<directory>/contexts/**' <absolute project path>`
  - OpenCode: `opencode mcp add control-loop -- sparqld mcp --pattern '<directory>/CONTROL-LOOP.md' --pattern '<directory>/STATE.md' --pattern '<directory>/contexts/**' <absolute project path>`, or run a one-shot HTTP server (`sparqld --no-watch --port <port> --pattern ... <absolute project path>`) and `POST` `check.rq` with `Content-Type: application/sparql-query` to `http://127.0.0.1:<port>/` (root path `/`, not `/sparql` or `/query`).

  Here `<directory>` is the loop directory relative to the project root (no
  prefix for the root). When a repository has nested or sibling loops, load them
  together with `--pattern '**/CONTROL-LOOP.md' --pattern '**/STATE.md' --pattern '<shared>/contexts/**'`
  using one `contexts/control-loop.jsonld` file (`C02`). An MCP server's tool appears from the next session on. Where that
  server is not available (a worktree, or before the next session) and no one-shot
  HTTP run was executed, report that the check waits for it.
