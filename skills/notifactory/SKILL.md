---
name: notifactory
description: Cycle through unread GitHub notifications, ask the user what to do with each, and do it. Use when the user invokes /notifactory.
---

# Notifactory

Triage the unread GitHub inbox: show each notification, ask what to do, do it.
Do not analyze diffs, read local checkouts, or investigate claims; the user
decides from the summary alone and asks for more when they want it.

## Commands

`jeeves.py` in this skill's base directory does the GitHub work. Run it with
[jeeves-shell](https://pypi.org/project/jeeves-shell/), pointing
`JEEVES_ROOT` at that directory:

```sh
JEEVES_ROOT=<skill base directory> uvx --from jeeves-shell --with sh j <command>
```

- `j batch --skip-file <file>` prints the next four unread notifications,
  newest first, as JSON, with the count remaining. Each has its thread ID,
  verbatim title, browser URL, type, reason, `updated_at`, and latest comment;
  a pull request adds author, `is_mine`, state, draft flag, review decision,
  the user's own latest review, base branch, whether that base is the
  repository's default branch, mergeability, failed checks, and its place in
  a stack of open pull requests: `stack_position` (`none`, `bottom`,
  `middle`, `top`), `stack_size`, `stack_native` (a GitHub stack rather than
  a chain of branches), and `stack`, the open pull request URLs bottom first.
- `j act <thread-id> <action> --skip-file <file>` carries out one action and
  prints its result line. Actions: `done`, `skip`, `unsubscribe`, `approve`,
  `approve-unsubscribe`, `merge` (optional `--method`), `open`. `merge`
  clears the thread only once the pull request has merged; it reports a pull
  request that joined a merge queue as enqueued, and a refusal with GitHub's
  message. On the top of a GitHub stack it merges the whole stack; it refuses
  a pull request below the top, and the top of a chain of branches. It
  rebases a pull request that GitHub reports as `BEHIND`, then waits up to 20
  minutes for its checks and refuses if one fails. Run it in the background
  when `merge_state_status` is `BEHIND` or the batch merges several pull
  requests in one repository; run those one after another.
- `j waiting-runs <url>` prints a pull request's head commit and the workflow
  runs on it that wait for approval, as JSON.

Keep the skip file in the session's scratchpad directory, so a skipped thread
returns in a later session or once it has newer activity.

## Present

For each notification in the batch, print a heading
`## <type> · <url>`, then the verbatim title, the reason, and `updated_at`;
for a pull request, its author, whether it is open, merged, or closed, the
review decision, and whether the user has approved it; then the latest
comment's author and gist, if any.

## Ask

Ask about the whole batch in one structured question call, one question per
notification. The question text carries the verbatim title, the URL, and, for
a pull request, merge state and the user's approval. Offer four options: always
include **Done** and **Skip**; the third is **Review in a session** where it
applies, otherwise **Open**; fill the remaining slot with the first applicable
merge or approval below (listed first), or **Unsubscribe** when none applies:

- **Merge stack** (open pull request the user's own guidance marks as
  mergeable from triage; list it first). Offer it only on the top pull
  request of a GitHub stack (`stack_position` is `top` and `stack_native` is
  true); name `stack_size` and each lower pull request in the question.
  Offer no merge on a pull request below the top, or on the top of a chain
  of branches.
- **Merge** (open pull request the user's own guidance marks as mergeable
  from triage; list it first). Offer it only when `stack_position` is `none`
  and `targets_default_branch` is true.

  Both merges require that `merge_state_status` allows a merge (`CLEAN`,
  `UNSTABLE` or `HAS_HOOKS`) for every pull request in the stack; never when
  it is `BLOCKED`, `DIRTY`, `DRAFT` or `UNKNOWN`. `BEHIND` allows **Merge**,
  not **Merge stack**; say in the question that the merge rebases first. When
  `failed_checks` is non-empty for any of them, name the checks and confirm
  before merging. Read a lower pull request's state with
  `gh pr view <url> --json mergeStateStatus,statusCheckRollup`.
- **Approve & unsubscribe** (open pull request by someone else that the user
  has not approved; list it first unless a merge applies). Where the user's own
  guidance keeps subscriptions on approval, offer **Approve** instead.
- **Review in a session** (open pull request by another person, not a bot). It
  starts a session in that repository's local checkout, which reports a verdict
  before it posts anything. Tell it to follow *Approve* and *Review sessions*
  below. Clear the thread once the session has started.
- **Done**: clear it from the inbox.
- **Unsubscribe**: unsubscribe from the thread, then clear it. A later
  mention, or the user's own comment or review, subscribes them again.
- **Skip**: leave it unread.
- **Open**: open it in the browser and leave it unread, skipped for this run.

The free-text answer covers anything else (a comment, a reaction, close,
"tell me more"). Carry it out with `gh` as instructed, drafting any text the
user did not dictate and showing it before posting; then clear the thread
with `j act <thread-id> done`.

## Approve

An approval carries no text unless the text gives the author a fact: a defect,
a question, or a reason that the diff does not show. Leave out praise, thanks
and "looks good".

With every approval of an open pull request, do these two steps, before
`j act` where it carries out the approval:

1. **Approve waiting workflows.** List the runs on the head commit that wait
   for approval, then approve each one:

   ```sh
   JEEVES_ROOT=<skill base directory> uvx --from jeeves-shell --with sh j waiting-runs <url>
   gh api -X POST "repos/<owner>/<repo>/actions/runs/<run id>/approve"
   ```

   These runs execute the author's code. If the pull request changes
   `.github/` or a script that a workflow runs, name those files and ask first.
2. **Invite reviewers who can merge.** Do this when the user cannot merge the
   pull request and nobody who can has reviewed it or been invited. Find them
   from who merged the repository's recent pull requests, leaving out bots,
   the author and people no longer active, then invite them:

   ```sh
   gh pr list -R <owner>/<repo> --state merged --limit 40 --json mergedBy,mergedAt
   gh api -X POST "repos/<owner>/<repo>/pulls/<number>/requested_reviewers" -f 'reviewers[]=<login>'
   ```

Relay which runs were approved and who was invited.

## Review sessions

A review session owns its pull request until it is archived: it alone drafts,
posts, approves and follows up there.

- When a pull request adds a limit, timeout or default to a library, check how
  a caller changes it. Report it when there is no supported way.
- Review the pull request description too. Report links that other readers
  cannot open.
- When a pull request changes Python code, load the `python` skill and review
  the change against it.
- Draft each finding as an inline comment on its diff line. Put only findings
  without a diff line in the review body.
- When it reports, relay the verdict in a line or two with a link to the
  session. Leave its questions for the user to answer there; do not ask them
  again here.
- When the user answers one of its questions here, send the answer to that
  session in the user's own words. Never carry it out from this session.
- When its pull request returns to the inbox and the user picks **Review in a
  session** again, message the same session. Start a new one only if it is
  archived.
- The session archives itself once its work is done: it has carried out the
  user's decision, and the next step is someone else's. It does not ask first,
  and does not stay open to watch the pull request; the inbox brings that back.
  Archiving deletes its worktree, so it first checks for uncommitted, unpushed
  or ignored files worth keeping, and asks the user if it finds any.

## Act

Run `j act` for every answer in the batch, relay each result line, then run
`j batch` again; it re-reads the inbox, so it also picks up anything that
arrived meanwhile. While a merge still runs in the background, leave its
thread out of the questions, and relay its result before the run ends. An
empty batch ends the run: say whether the inbox is clear or holds only
skipped threads.

Never toggle a pull request to draft and back to re-trigger a workflow; it
cancels running checks. Re-run the workflow instead (`gh run rerun`).
