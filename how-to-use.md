# How to Use The Factory

> Last updated: 2026-12-19

## TL;DR

Set up the Factory once per machine and initialize each new project separately.
After a setup change, rerun the complete verification checklist for the relevant unit.
Keep tools in the central checkout, and keep project state in its own repository.

**Use this when:**
- setting up a new machine or onboarding a project
- verifying an existing setup after it changes
- changing the Factory itself
- deciding what belongs in the central Factory repository

**Don't use this for:**
- handing off an active session → [Factory Manager](factory-os/factory-manager.md#fm-handoff)
- project work orders or PR approvals → [Execution](factory-os/execution.md)

## Table of Contents

| Phase | Section |
|---|---|
| 1. Set up | [Factory Initialization](#factory-initialization) · [Project Initialization](#project-initialization) |
| 2. Verify | [Factory verification](#factory-verification) · [Project verification](#project-verification) |
| 3. Evolve | [Factory updates](#factory-updates) · [Legacy project transition](#legacy-project-transition) |
| 4. Contribute | [Contribution law](#contribution-law) |

## Factory Initialization

Start from a new machine and a standalone clone of the `factory` repository.

1. Confirm Git, authenticated GitHub CLI, Herdr, Claude Code, uv, Python 3.15
   or newer, and Bash are available where the FM and workers will run. The owner handles any required
   installation and accounts, and approves each permission change.
2. Open the Factory Herdr workspace at its checkout. Start one FM there. If an
   FM already exists, [handoff](factory-os/factory-manager.md#fm-handoff) before
   starting a replacement.
3. With the owner's approval, the FM sets `FACTORY_ROOT` to the absolute root of
   the trusted Factory checkout by adding the export to `~/.zshrc`. For example,
   for a clone in the home workspace:

   ```bash
   export FACTORY_ROOT="$HOME/workspace/factory"
   ```

   Only the FM changes it; any agent may read it with `printenv FACTORY_ROOT`.
   A running shell or session does not pick up the change: open a new Herdr
   tab and confirm `printenv FACTORY_ROOT` prints the checkout there.
4. With the owner's approval, the FM configures the shared layer in
   [Claude Code settings](.claude/README.md). Keep any Factory-specific
   additions in the Factory repo's `.claude/settings.json`.
5. The FM runs the full Factory verification below.

## Project Initialization

1. Identify or create the GitHub repository and checkout. Map that project
   scope to one Herdr workspace; use one agent per tab. Tab working
   directories should target that checkout or the worktree assigned to the tab.
2. Configure only repo-specific additions in `.claude/settings.json`. Do not
   copy the common rules or tools into the project.
3. Establish the project's GitHub settings with the owner: default-branch
   protection, squash-merge settings, and required status checks where defined.
   Use the [GitHub settings guide](common/github-main-protection.md).
4. Run the full Project verification below. For an existing project, verify
   first; do not reinitialize because something changed or a workspace was rebuilt.

## Factory verification

Run the **whole list** after a Factory installation or configuration change.
Verification is read-only against existing configuration; report a mismatch
before repairing it. Test calls should be non-mutating.

- [ ] Confirm the prerequisites, GitHub account access, and the intended
  Factory checkout and revision. The main checkout is on `main` and
  `git status` shows no changes.
- [ ] Confirm one active FM in the correct Herdr workspace. In the FM session
  and in a new worker tab, confirm `printenv FACTORY_ROOT` prints the same trusted checkout.
- [ ] Confirm the effective user and repo Claude settings, shared command
  permissions, and the existing restrictions. Check only the entries the
  settings guide lists; leave the owner's other settings alone. Verify calls with harmless
  arguments and check there is no blanket interpreter or shell permission
  added for Factory. See the [settings checklist](.claude/README.md).
- [ ] Run the three shared tools' help commands from the worker's directory and
  verify one hygiene scan against disposable test data. Run merge regression
  tests or an authorized dry run, never a real merge as a setup test.
- [ ] Record the Factory revision and each check as pass, fail, or not run;
  include what could not be verified and why.

## Project verification

Run the **whole list** whenever this project's workspace, repository, checkout,
configuration, or Factory installation changes. When the Factory installation
changes (its checkout path, `FACTORY_ROOT` or the shared settings), rerun this
checklist for every project rather than checking only the changed field. A
merged Factory change needs no rerun; see [Factory updates](#factory-updates).

- [ ] Confirm the workspace, checkout and GitHub remote match the intended
  project. Confirm agent tab working directories and worktree assignments.
- [ ] Confirm the shared Claude rules are effective and the project file adds
  only project-specific settings. From a worker tab verify the three shared tools'
  invocations and that hygiene targets this repository, not the Factory.
- [ ] Inspect the actual GitHub branch protection, squash settings, workflows,
  and configured required checks. Record what is required, what ran and what
  passed. A skipped check is not a pass.
- [ ] Confirm any active WO, branch, PR, assigned worker and outstanding
  approval still match their durable records. A rebuilt workspace does not
  authorize new dispatches or repeat actions.
- [ ] Record the project identity, Factory revision, result, and any blockers.

## Factory updates

Make common changes in a worktree of the Factory checkout under the owner's
existing review and publication gates. Never edit the main Factory checkout:
the shared allow rules run its scripts without a prompt, so it stays on `main`
with a clean working tree. Do not create project-local copies of
Factory tools or use project gitlinks as a release mechanism. Keep at most one
open Factory PR at a time, across all projects, and do not stack unpublished
work on an open PR that is meant to contain a fixed review scope.

Projects run the tools from the Factory checkout, so a merged change is in
use everywhere at once; there is no separate rollout. Verify a change before
it lands, during implementation and review: when it touches tools, settings
or paths, include a run from a project worker tab. Do not apply new criteria
retroactively to an already-approved work order.

The owner's implementation confirmation still precedes the first review
commit. Prepare the review, hygiene evidence and push proposal locally.
Push and squash merge only on their respective approvals under
[the landing protocol](factory-os/landing.md#the-landing-protocol).
Fetch and verify the published result before proposing any local realignment;
preserve unrepresented local work and never force-sync it.

## Legacy project transition

Keep an existing Factory submodule in place while active work still depends
on it. Inventory live calls and settings separately from historical records.
First verify the central tools from the project, then switch its live
references, rerun the full Project verification without relying on the
submodule, and only then propose its removal as a separate approved change.
If a check fails, retain or restore the known working setup for that
project and investigate. Leave inactive projects alone; adopt the central
model on reactivation. New projects do not add a Factory submodule.

## Contribution law

Everything in this repo obeys four rules — they are what make one Factory usable
across projects:

1. **English only.**
2. **Project-agnostic only.** Content must apply across projects: generic or
   abstract examples, never a specific project's story. Never mention a consuming
   project's name, internal IDs, file paths, architecture, or domain data —
   regardless of that project's visibility. Knowledge born inside a project is
   **refactored into generic form** before it lands here; if it cannot be made
   generic, it stays in the project.
3. **Git history is the changelog.** No changelog sections inside documents — a
   change is a commit, its rationale is the PR, and `git log <file>` is any
   document's changelog. Keep only a `> Last updated:` line.
4. **Reference docs follow [`documentation-guidelines.md`](documentation-guidelines.md).**
   Unsettled material incubates in [`draft/`](draft/) until it earns law status.
