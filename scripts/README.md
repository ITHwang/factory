# Shared scripts

> Last updated: 2026-12-31

The Factory keeps one copy of each shared tool here. `FACTORY_ROOT` names the
absolute path of the trusted Factory checkout; the FM sets it during
[Factory Initialization](../how-to-use.md#factory-initialization) and is the only
agent that changes it. Any agent may read it with `printenv FACTORY_ROOT`.

Run a tool by its absolute path, from any repository, without changing into the
Factory checkout. The FM writes each tool command into the agent's brief with the
path already resolved. In the commands below, `<FACTORY_ROOT>` stands for that
absolute path. Never type `$FACTORY_ROOT` in a command: Claude Code cannot check a
command that contains a variable, so it will not match the allow rules.

Run Python tools with `uv run`. Single-file tools declare their Python version
(`requires-python = ">=3.15"`) and dependencies inline (PEP 723); a larger tool
can own a package and lockfile under its own directory. `uv run` does not run
Python in isolated mode, so a caller's `PYTHONPATH` stays in effect: a project
file named like a standard-library module could shadow it. Keep `PYTHONPATH`
unset when running the shared tools.
There is no root Python application or shared Python environment. The external
`git` and `gh` commands still come from the caller's environment.
Run shared shell scripts with Bash and make it explicit in the shebang.

## Hygiene checker

[`hygiene.py`](hygiene.py) uses Git and the Python 3 standard library. From
a consuming project's root, run:

```sh
uv run <FACTORY_ROOT>/scripts/hygiene.py --base origin/main \
  --pr-title output/pr-title.txt --pr-body output/pr-body.md
```

Use the same path from the Factory checkout. Pass the intended
PR base and use `--tip` if publishing a commit other than `HEAD`. Use
`--repo` when calling it from outside the repository being checked. The
repository must hold the Git history for the full range being pushed. Supply the exact drafted PR
text from the project's ignored output directory.

The script checks the final change and each outgoing commit for common
credential and session-link patterns, unwanted artifacts, and large files.
It also checks commit messages and the drafted PR text. It reports matches
without printing their values.

| Exit code | Meaning |
|---|---|
| `0` | No blocking finding. Any `OWNER REVIEW` item still needs the owner's explicit confirmation. |
| `1` | A blocking hygiene finding. |
| `2` | An invalid invocation or a check that could not run. |

## Merge script

[`merge_wo.py`](merge_wo.py) does the
[merge step](../factory-os/landing.md#the-landing-protocol) on the owner's
"merge" word, so no step can be skipped or done out of order. It uses Git, the
GitHub CLI and the Python 3 standard library. From the main checkout's root:

```sh
uv run <FACTORY_ROOT>/scripts/merge_wo.py <PR-number> <worktree-path> --dry-run
uv run <FACTORY_ROOT>/scripts/merge_wo.py <PR-number> <worktree-path>
```

Both tools use the common [Claude Code settings](../.claude/README.md).
An agent can run hygiene at any time. It can execute an actual
`merge_wo.py` merge only after the owner explicitly approves the specific PR
for merge; an allow rule or push approval is not enough.

In order, stopping at the first problem:

1. It checks that the PR is open, the main checkout is on the PR's base
   branch, and the worktree holds the PR's branch at the PR's head commit with
   nothing uncommitted or untracked.
2. It moves the worktree root's single ignored `output/` directory, if present,
   to the main checkout's `output/worktrees/<branch>/`. If that destination
   already exists, it stops before anything moves, so nothing is overwritten. Other ignored files (caches, for
   example) go with the worktree.
3. It removes the worktree with `git worktree remove`, never `--force`.
4. It runs `gh pr merge <PR-number> --squash --delete-branch`, which deletes the
   branch here and on GitHub. If the merge fails, it says so: the branch and its
   commits are still there, and `git worktree add <path> <branch>` brings the
   folder back.
5. It confirms the PR is merged and main is clean, fetches origin's branch
   heads with scoped `--prune` (including the base even with a narrow
   configured fetch refspec), and checks the base contains the merge commit.
   Prune applies only to the explicit `refs/remotes/origin/*` branch-tracking
   namespace; configured ref mappings and tag pruning are disabled. It
   fast-forwards with `--ff-only --no-overwrite-ignore` and verifies local HEAD
   equals the fetched tip. Approved tracked removals are normal. It then
   verifies the merged local and remote branch and worktree are gone and no
   stale origin branch-tracking refs remain. Cleanup is part of Merge Gate
   approval. If local changes, sync failure, or cleanup leftovers prevent full
   completion, it stops and reports, as
   [post-merge cleanup](../factory-os/landing.md#post-merge-cleanup) requires.

`--dry-run` does step 1 and lists what step 2 would move; it changes nothing.

| Exit code | Meaning |
|---|---|
| `0` | Merged, nothing left (or the dry run passed). |
| `1` | Stopped by a check. A stop in step 1 or 2 leaves the worktree in place; after the merge, local sync may remain. |
| `2` | An invalid invocation or a command that failed; a failed merge says what is left and how to bring the folder back. |


## Ledger script

[`ledger.py`](ledger.py) appends one line to a ledger in the Factory's
[ledger folder](../factory-os/documentation.md#the-ledger), `ledger/` in the Factory
checkout. It uses Git and the Python 3 standard library. From anywhere:

```sh
uv run <FACTORY_ROOT>/scripts/ledger.py append <ledger> '<one JSON object>'
```

For example, an agent opens a to-do item, and the FM later closes it:

```sh
uv run <FACTORY_ROOT>/scripts/ledger.py append owner-todo \
  '{"event":"opened","project":"factory","kind":"decide","item":"<what>","memo":"<why>","by":"<agent ID>"}'
uv run <FACTORY_ROOT>/scripts/ledger.py append owner-todo \
  '{"event":"closed","filename":"2026-12.jsonl","line":57,"memo":"<how it ended>","by":"<agent ID>"}'
```

`<ledger>` is the ledger's folder name, `owner-todo` or `agent-lifecycle`. The shell
ends the single-quoted object at an apostrophe, so write one as `\u0027` inside it.
The script:

- stamps the time as `ts`, so the object must not hold one;
- appends the line to the current month's file, `ledger/<ledger>/<yyyy-mm>.jsonl`, and
  starts that file when the month is new;
- prints the file and the line number, such as `ledger/owner-todo/2026-12.jsonl line 57`;
- refuses anything that is not one JSON object, and a ledger name that is not lowercase
  letters, digits and hyphens;
- writes into the main checkout's `ledger/`, also when it runs from a worktree.

It only appends: it never changes or removes a line, and it checks no field. The
[documentation guide](../factory-os/documentation.md#the-ledger) says which events and
fields each ledger holds, and who may append which.

## Maintaining Python tools

Take project paths and settings as CLI inputs. Keep generated files in
ignored output and use the standard library where it covers the job.
Check in a regression test for each rule whose failure would otherwise
go unnoticed. Run the same test locally and in CI.

From the Factory root:

```sh
uv run python -m unittest discover -s scripts/tests
```

The root `.python-version` pins the tests to Python 3.15, the tools' floor.

The hygiene tests build independent fixture repositories in
`output/hygiene-tests/`. The fixtures contain synthetic data and remain
available for inspection and owner cleanup. The merge sync tests use synthetic
local Git repositories in `output/merge-sync-tests/`. The ledger tests write synthetic
ledgers in `output/ledger-tests/`.

## Shell scripts

Use `#!/usr/bin/env bash` and document any external commands and minimum
versions needed. Test the tool under Bash on its supported hosts.
