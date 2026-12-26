# Claude Code settings

> Last updated: 2026-12-26

## TL;DR

Use two layers: `~/.claude/settings.json` for shared rules and each repository's
`.claude/settings.json` for its additions, including the Factory repository.
The FM configures the user layer with the owner's approval during
[Factory Initialization](../how-to-use.md#factory-initialization).
The Factory's [repository settings](settings.json) retain existing protection
during rollout; they do not grant repository-local permissions for shared tools.

**Use this when:**
- setting up or verifying either Claude Code settings layer

**Don't use this for:**
- granting approval to publish or merge → [Owner approvals](../factory-os/execution.md#owner-approvals)

## Table of Contents

- [Shared settings](#shared-settings)
- [Verify the effective rules](#verify-the-effective-rules)

## Shared settings

Merge the shared rules into the existing user settings; do not replace unrelated
settings. The FM sets and verifies only the entries this guide lists; the rest of
the user file belongs to the owner. Keep session URL attribution off and retain the shared restrictions on
direct deletion and worktree removal. Repository entries may retain an existing
restriction until the equivalent shared behavior is verified.

Authorize each current shared tool separately: `hygiene.py` is callable by any
agent at any time; `merge_wo.py` is callable by any agent but must only be used
for an actual merge after the owner approves that specific PR's merge;
`ledger.py` is callable by any agent at any time; only the FM appends a
`closed` line to the to-do list. A Claude permission match does not itself verify
owner approval, and push approval alone never authorizes merge.

Use the trusted absolute script paths resolved from `FACTORY_ROOT` in local
settings, plus one rule that lets any agent read `FACTORY_ROOT`. Start with the
following, replacing `<FACTORY_ROOT>` locally with the actual absolute path:

```json
{
  "attribution": { "sessionUrl": false },
  "permissions": {
    "allow": [
      "Bash(uv run <FACTORY_ROOT>/scripts/hygiene.py *)",
      "Bash(uv run <FACTORY_ROOT>/scripts/merge_wo.py *)",
      "Bash(uv run <FACTORY_ROOT>/scripts/ledger.py *)",
      "Bash(printenv FACTORY_ROOT)"
    ],
    "deny": [
      "Bash(rm:*)",
      "Bash(git worktree remove*)",
      "Bash(git * worktree remove*)"
    ]
  }
}
```

The example is a local template, not a literal settings file. Do not commit
machine paths, allow all `uv` or Bash commands, or allow the same script name at
any path. The scripts are maintained in the Factory clone, not copied into
Claude's configuration directory. A repository's script with the same name
does not acquire shared-tool permissions.

The two `git` denies block a worktree removal typed with no options or with
any options before `worktree`, such as `-C <path>` or `-c key=value`. The second
also blocks any git command whose text contains ` worktree remove`, such as a
commit message; reword it or use `git commit -F <file>`. Never mix `*` with the
`:*` ending in one rule: Claude Code reads such a rule as literal text, so it
never matches. Deny rules catch only commands typed directly; a wrapper such as
`sh -c` or a script can get past them. The
[owner-only deletion rule](../factory-os/landing.md#post-merge-cleanup) still
holds for every way to delete.

## Verify the effective rules

Inspect both layers. A `deny` or `ask` can take precedence over an `allow`.
Run `printenv FACTORY_ROOT` and the three shared tools with `--help`, by absolute path, in
the FM session and a real project worker tab, and confirm no prompt appears. A
command that contains `$FACTORY_ROOT` is never matched: Claude Code refuses to
pre-approve a command with a variable in it, so agents always type the
absolute path. Check the restrictions in the effective permission
view; do not test them by deleting actual files. A missed match is a setup
failure, not a reason to widen the allowlist.

See also: [Claude Code permission rules](https://code.claude.com/docs/en/permissions).
