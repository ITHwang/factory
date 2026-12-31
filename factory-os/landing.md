# Landing a change

> Last updated: 2026-12-31

## TL;DR

Use this guide to check the repository before the first review commit and
prepare an approved change for push and squash merge. It covers sync,
final hygiene, the push proposal, the PR, and cleanup after merge.

The [work-order lifecycle](execution.md#owner-approvals) defines the owner's
approval points. [Adversarial blind review](review.md) defines the review
verdict and the hygiene passes during review.

## Table of Contents

- [The landing protocol](#the-landing-protocol)
- [Post-merge cleanup](#post-merge-cleanup)

## The landing protocol

Run the pre-flight checks before the first commit. Resume landing preparation
once the [review verdict](review.md#the-report) is **approve** and the hygiene
sweep is clean. The lander handles routine reconciliation and sends any decision
reserved for the owner through the Factory Manager, or directly when the owner
is working with the agent.

0. **Pre-flight** — before the WO's first commit (made just before the first review round), two checks:
   - **Attribution:** check that the tools in use won't add private session
     links to commit messages or PR text. If they would, stop and ask the
     owner before changing the settings. See the
     [Claude Code project settings](../.claude/README.md) for one implementation.
   - **Squash merge:** every PR lands through a squash merge on the owner's word.
     Check that the repository allows squash merging and uses the PR title and
     description for the squash commit. If the settings differ, ask the owner
     to fix them. See the [GitHub branch protection guide](../common/github-main-protection.md).
1. **Sync** — rebase on the latest remote main; resolve conflicts *and*
   inconsistencies across code and documents: CL renumbering plus every citation path
   that references the moved rows, dashboard/work-tree rows, links.
   No backup branch is made: during the rebase, `git rebase --abort` puts the branch
   back as it was; after it, git keeps the old position (`ORIG_HEAD`, the reflog), so
   a wrong resolution found later is undone or fixed forward.
2. **Atomic commits** — finalize the commits: commit the review record; keep the commits that each hold one
   concern/domain (each review round's fixes count as one) and regroup only those that do not, every file the change
   carries included and the files equal to the approved version plus step 1's reconciliation; every commit message
   says what changed and why, and the PR's title and description are drafted.
3. **Hygiene re-check** — the **last pass** (N + 1), after the last commit, on a clean
   working tree, so it covers exactly what is pushed. ABR's rounds read the change in full;
   this pass reads in full what no reviewer read. Typically that is: the work-order files
   the blind hides; what changed after the last approve (rebase resolutions, the review
   record, fixes); every commit message; and the PR's drafted title and description, since
   they reach the remote too. Anything else no reviewer read in this change, the lander
   finds and reads case by case, and names in the push proposal report. It runs the
   [ABR hygiene sweep](review.md#conduct) (secrets/credentials → large files →
   unintended files → agent attribution) on them. Run the Factory's shared
   hygiene script over the final change and each outgoing commit. Projects
   run the shared tool by the absolute path given in the brief. Each project owns its
   verification and CI/CD settings.
   The size rule applies again: every file of 1 MiB or more is raised with the owner
   directly, and the push proposal report names it with the owner's confirmation;
   nothing of 50 MiB or more lands. A credentials file such as `.env` is a finding by
   its path alone, and is never opened
   ([what the reviewer sees](review.md#what-the-reviewer-sees--and-never-sees)).

   See the [shared scripts guide](../scripts/README.md#hygiene-checker) for the
   command, required inputs, and exit codes.
4. **Push proposal report** — written in the project's ignored output folder, never committed:
   the base SHA synced against, the hygiene results, each review round's verdict,
   and the commit-by-concern plan. This is the landing pass's evidence line — the
   mirror of ABR's in-report sweep record. It includes the commit messages and the PR's
   title and description as they will be pushed. It is never the PR description.
5. **Push gate** — the owner reads the push proposal report and says
   "push".
6. **Push and PR** — push, then open the PR with the title and description shown in
   the push proposal report. The description is a short, accurate summary that a reader
   can trace to its sources. It states what the change does and why, then lists:
   - the work order and the CL rows it carries out;
   - the review record, with its verdict;
   - the [final reports](reporting.md#final-reports);
   - the landing evidence, in one line: the base commit, the review verdict, the hygiene
     result.

   The squash commit on main carries this title and description, including the
   landing evidence line. The detailed push proposal stays in the local output folder.
7. **Merge** — on the owner's "merge" (or "push and merge" at the push gate).
   The goal: the change is on main, and nothing of the WO is left behind. The
   owner's word covers the three steps below, in this order. An agent does them
   by running the Factory's [merge script](../scripts/README.md#merge-script), which the
   [Claude Code settings](../.claude/README.md) allow while they deny a worktree
   removed by hand:
   1. **Save the outputs.** Move the WO worktree root's single ignored
      `output/` directory, if present, to the main checkout's
      `output/worktrees/<branch>/`. If that destination already exists,
      stop and ask the owner. Other ignored
      files (caches, for example) go with the worktree. (Step 2 deletes ignored
      files without a warning, so this step comes first.)
   2. **Remove the worktree.** `git worktree remove <path>`, without `--force`.
      Only the folder goes; the branch and its commits stay. If git refuses
      (something uncommitted is left), stop and report; do not force it.
   3. **Merge.** From the main checkout, run
      `gh pr merge <PR-number> --squash --delete-branch`, with exactly those two
      options. GitHub squash-merges the PR, and the command then deletes the
      branch on GitHub and here. This only works because step 2 came first: git
      cannot delete a branch a worktree still uses, and when that local delete
      fails, the command leaves the GitHub branch too.

   Then follow [post-merge cleanup](#post-merge-cleanup), including automatic,
   origin-only stale remote-tracking branch pruning covered by the same
   Merge Gate approval.

   **After step 2, can the branch still be pushed?** Yes. The branch lives in the
   repository, not in the worktree folder: `git push origin <branch>` still works
   from the main checkout, and `git worktree add <path> <branch>` brings the folder
   back if more work is needed. Normally nothing is pushed then: the push came
   before the merge, at the push gate.

If the branch changes after landing step 3 (a rebase, a fix), landing steps 1–3 run
again before the push.

**Reading squash history.** Use `git log --oneline` to find a landed PR and
`git show <squash-sha>` to read its public summary. On GitHub, the PR's branch
commits can be inspected by fetching `git fetch --no-prune origin refs/pull/<number>/head`
and running `git log FETCH_HEAD ^main`. Use the PR number from the squash
commit. The repository's squash settings belong to the owner, who corrects
them if the pre-flight check fails.

**The boundary** — what step 1 may fix on its own:

| Conflict class | Examples | Handling |
|---|---|---|
| **Mechanical** | numbering, citations, registration rows, links, formatting | Auto-fixed by the lander |
| **Semantic** | two WOs' landed claims genuinely contradicting in permanent | **Escalates to the owner** and lands as a CL row — silently reconciling *meaning* is forbidden: an unreviewed truth change, the exact failure mode this system exists to prevent |

- Together with the minting duty ([§ Worktree parallelism](execution.md#worktree-parallelism))
  this completes the concurrency model: **prevention at minting, mechanical
  reconciliation at landing, owner attention reserved for judgment.**

## Post-merge cleanup

After the owner-approved squash merge, finish cleanup. **This list is
git-only by design** — the WO's record was closed during implementation
([§ WO mechanics](execution.md#wo-mechanics)), so nothing here touches documents:

1. **Sync local main and prune stale tracking refs**: confirm the PR is merged,
   check that the working tree and index are clean, then fetch all origin
   branch heads (including the base) with `--prune` and the explicit mapping
   `+refs/heads/*:refs/remotes/origin/*`. Ignore configured ref mappings and
   disable tag fetching/pruning and recursive submodule fetching. This
   removes only stale local origin remote-tracking branch refs, not local
   branches, remote branches, tags, other remotes' refs, or files. Check the
   fetched base tip contains the merge commit; fast-forward with
   `git merge --ff-only --no-overwrite-ignore <fetched-tip>`, then require
   local HEAD equals the fetched remote tip. Tracked removals already approved
   in the merged history do not block sync. If the checkout is dirty, the tips
   cannot be fast-forwarded, or sync fails, stop and report; never force it.
2. **Verify cleanup**: confirm the worktree and merged local/remote branch are
   gone; compare remaining non-symbolic local origin tracking refs with actual
   origin branch heads. A symbolic default-branch alias is not a branch ref.
   Success requires no stale origin branch-tracking ref. Stop and report any
   leftover (including a concurrent change); do not issue another remote
   branch deletion or delete refs outside the allowed namespace.
3. **Report** the repository state, including synced base, output preservation,
   worktree and branch removal, and zero stale origin branch-tracking refs, or
   exactly what remains and why.

**Owner-only deletion.** In the Factory and every project, the owner performs
all file and directory deletions, including tracked removals through Git and
worktree cleanup. When the owner says "merge" for a WO, the
[merge step](#the-landing-protocol) may remove its worktree (after preserving
output) and its specific merged feature branch locally and remotely through
the approved merge command. The same Merge Gate approval includes pruning
stale local origin remote-tracking branch refs after confirmed merge, as
narrowly scoped in step 1; those are cached references to already deleted
remote heads, not actual branch deletions. The clean fast-forward may apply
tracked removals already approved in the merged history; it is not a new
deletion decision. The owner deletes every other branch, ref, or file, including
anything the merge step leaves behind outside this approved automatic cleanup.
Agents verify the exact targets and expected effect, then hand the operation
to the owner. Wait for the deletion before continuing any step that depends
on it. Moves that preserve the files and leave existing destinations intact
can proceed as part of the work.

Append what the merge step leaves behind, and files outside the output
directory, to the [to-do list](documentation.md#the-to-do-list) as `delete` lines:
what can be removed, where it is, and why. The owner uses it to perform cleanup. Files in
the saved output directories are not listed: later work uses them, and the owner clears
them when the disk needs it.
