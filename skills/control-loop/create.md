# Mode: create

Write a new `CONTROL-LOOP.md` for a loop. Follow [rules.md](rules.md).

0. Confirm `sparqld` 0.1.7 or newer (skill Prerequisite). Propose install or
   upgrade if missing or outdated; do not start the file until the check can run.
1. Read the loop's live definitions (`C15`): its prompt or skill, its schedule, the
   controllers and agents it starts, the actuators' merge and approval rules, where
   it keeps memory, and any outer or inner loops it interacts with. Read the
   repo's `AGENTS.md` files in full first.
2. Choose the directory (`C01`). Refuse if a `CONTROL-LOOP.md` is already there:
   that is the `review` mode's work.
3. Copy [template.md](template.md) to `CONTROL-LOOP.md` there. If the repository has
   no `contexts/control-loop.jsonld` yet, copy this skill's [contexts/](contexts/)
   files into a `contexts/` directory (`C02`); when a repository already has another
   loop, reuse one shared `contexts/control-loop.jsonld` at a common parent so
   `sparqld` can load all loops together.
4. Fill in the template by the rules `C03`–`C14`, `C19` (cascade `inner-loop`: an
   inner loop whose set point this loop sets is an `inner-loop` link, not a
   controller), and `C20` (adaptive `adapted-loop`: never fold self-modification into
   a base loop; keep adaptation in a separate, slower outer loop in its own directory
   and session). Where a part is missing, add it with a `status` (`C14`); do not
   leave it out.
5. Prefer nested loops by default: when creating a fast operational loop that has no
   slower adaptive loop (`C20`) watching it for missed events, stalls or backlog
   drift, note the missing outer loop in `## Coverage` and create or propose a
   companion adaptive loop in its own directory and agent session.
6. Write the body (`C17`).
7. Run the check (`C18`). Fix every row it returns.

Completion criterion: the check returns no rows, every actuator has an `action`, and
nested loop relationships (`C19`, `C20`) are explicit (or the absence of an adaptive
outer loop is noted in `## Coverage`).
Report the file's path, the clauses, and the Coverage section.
