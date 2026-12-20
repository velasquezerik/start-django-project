# No git or gh

Do not execute any `git` or `gh` command in this repository, including read-only ones such as `status`, `diff` and `log`, and including through scripts or another shell. If you need Git output, ask the user to run the command with `!` or paste the result.

## Only show Git commands when asked

Do not add Git commands or commit reminders to replies unless the user asks for them.

## Record completed tasks

After changing anything in the repository, add a line under "Pending" in `docs/changelog.md`. That list is the source for the commit message and PR description.

## When the user asks for Git commands

Give the full flow, since changes reach `main` only through pull requests:

1. Create a branch from an up-to-date `main` (or stay on the branch of an open PR).
2. Stage the changes.
3. Commit, with a message that covers all the pending tasks.
4. Push the branch.
5. Open the PR with `gh pr create`, describing all the pending tasks.
6. Return to `main`. After the merge, pull and delete the branch.

Then move the pending lines under a heading with the date and branch name. Do that before the user commits, so the change goes into the same PR.
