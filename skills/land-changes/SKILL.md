---
name: land-changes
description: Commit changes, open or reuse a pull request, merge it when checks pass, and update the local base branch. Use when the user asks to take changes through merge, not for a PR-only request.
---

# Land changes

Use this workflow when the user explicitly asks to take changes through merge. Respect the requested scope and any repository-specific review, approval, and merge requirements.

1. Inspect the worktree, branch, and remote base. If starting on the base branch, create a feature branch before committing. Use the `commit` skill for authorized uncommitted changes. Preserve unrelated work and stop if it prevents a safe commit or branch switch.
2. Check the branch commits and PR diff against the actual base for scope. Use the `pr` skill to open or reuse the PR and watch its checks. Investigate and fix failures within the authorized scope. Keep waiting for the requested outcome; report blockers that require a person or an external change.
3. Before merging, refresh the PR state, head SHA, checks, reviews, and mergeability. Address applicable repository requirements. Merge only the checked head after all checks pass, using a permitted merge method or queue and an atomic head guard such as `gh pr merge --match-head-commit`. If the head changes, verify the new head and its checks first.
4. Confirm the PR merged. Switch to its actual base branch and fast-forward it from its remote. If another worktree or local changes prevent a safe update, preserve them and report the blocker. Never remove a session worktree.

Report the PR URL, check results, merge outcome, and local branch status.
