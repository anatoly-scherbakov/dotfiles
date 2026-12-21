# Mode: review

Review the `CONTROL-LOOP.md` in a loop directory. Follow [rules.md](rules.md). The review reads
and reports; it edits the file only when the user asks for the fixes.

0. Confirm `sparqld` 0.1.7 or newer (skill Prerequisite). Propose install or
   upgrade if missing or outdated; do not run the check until that version is
   available (or the user declines—then report that the check could not run).
1. Run the check (`C18`). Each row is a finding.
2. Check the file against each rule `C01`–`C17`, `C19` and `C20`. Each breach is a
   finding, with its rule number.
3. Read the live definitions again (`C15`) and compare. Each difference is a finding:
   a `definition` link to a file that is gone, a limit, gate or schedule that changed,
   a sensor or actuator the loop gained or lost.
4. Compare the project's `contexts/` with this skill's. An older copy is a finding.
5. Look for gaps in the loop's design. Each is a finding:
   - a clause with no verified check (missing observability);
   - an uncontrollable clause that no actuator or escalation path can move toward
     the set point (missing controllability);
   - an open-loop actuator whose effect no sensor reads back, so the loop cannot
     verify that the action closed the gap (`C10`);
   - an actuator whose `action` is `propose` although its gate comes after the work
     starts (the loop waits for a person it does not need);
   - a predictable `Disturbance` with no feedforward pre-check or sensor mitigation;
   - a sensor with known dead time or mid-update noise and no `MeasurementNoise`
     mitigation (settle window, consecutive reads, or in-flight `owner` wait) to
     prevent chatter or duplicate actuation;
   - no work-in-progress limit on an actuator whose output waits for people;
   - `trigger: gaps` without a `WorkInProgressLimit` that bounds gap workers (the
     dispatch has no bound);
   - no `state` file, so the loop forgets what it reported when its session is
     compacted or closed;
   - a loop that tries to diagnose and rewrite itself inside its own tick instead of
     separating adaptation into a slower outer loop (`C20`);
   - an operational loop with no companion adaptive loop (`adapted-loop` pointing to
     it) watching for missed events, stalls, backlog drift, retries or wasted wakes,
     leaving the supervisor to play the outer loop (`C20`);
   - an adaptive loop whose `sample-period` is not strictly slower than its
     `adapted-loop`, or whose actuators do not separate in-scope controller fixes
     (`action: act` + alerting the adapted loop's session) from supervisor-gated ADR
     proposals (`action: propose`);
   - a gate or event watcher implemented as a prompt-driven timer instead of a
     zero-token watcher (`action.type: "code"` / `"shell"` / `"event"` in OpenCode,
     `Monitor` in Claude Code, or an external OS gate invoking `codex exec` in
     Codex), adding latency and waking the model on idle ticks (`C20`);
   - multiple loops in one repository with duplicate `contexts/control-loop.jsonld`
     files loaded into the same `sparqld` dataset (`C02`).

Report the findings grouped by kind, each with the line or node it concerns and the
fix. Update the Coverage section (`C17`) only as part of applying fixes.
