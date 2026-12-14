# The Factory Terminology

> Last updated: 2026-12-14

## TL;DR

Definitions for The Factory. Use this glossary when reading or writing its guidance. Follow the linked guides for procedures.

## Table of Contents

- [Factory and Project](#factory-and-project)
- [Guardrails](#guardrails)
- [Verification](#verification)

## Factory and Project

- **The Factory**: the shared operating rules and tools maintained in the
  central `factory` repository. **Factory OS** is the operating model documented
  in [`factory-os/`](factory-os/README.md).
- **Project**: the scope of work associated with one Herdr workspace and one
  GitHub repository. This is a scope mapping, not a shared lifecycle. A workspace
  can be replaced and remapped to an existing project.
- **Factory Manager (FM)**: the single agent based in the Factory workspace
  that coordinates the Factory and all its project workspaces under the owner.
- **`FACTORY_ROOT`**: the environment variable holding the absolute path of the
  trusted Factory checkout. The FM sets it in `~/.zshrc` and is the only agent
  that changes it; any agent may read it with `printenv FACTORY_ROOT`. Commands
  use the resolved absolute path, never the variable.
- **Initialization**: setting up a new Factory installation or a new project
  and then verifying it. **Verification after a change** reruns the complete
  checklist for the relevant unit without reapplying setup.

## Guardrails

**Guardrails** set limits on what agents are allowed to do. Permissions,
approval requirements, and repository rules can enforce those limits.

For example, The Factory reserves file deletion for the owner. The Claude Code deny
rule `Bash(rm:*)` blocks direct `rm` commands through Claude Code's Bash tool.

See [owner-only deletion and cleanup](factory-os/landing.md#post-merge-cleanup)
and [Claude Code settings](.claude/README.md).

## Verification

**Verification** checks whether a change meets the project's requirements and
acceptance criteria. It includes tests, static analysis, and other checks run
locally or through CI/CD. Each project defines which checks run, when they run,
and which failures block progress.

Orbit engineering is one way to organize verification across environments.

See [project verification](factory-os/execution.md#active-the-wo-loop) and
[orbit engineering](factory-os/orbit-engineering.md).
