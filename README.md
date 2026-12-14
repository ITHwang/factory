# The Factory

> Last updated: 2026-12-14 · license: [LICENSE](LICENSE)

The Factory is the central operating model and toolkit for projects run under
human direction. One **Factory Manager (FM)** works from the Factory Herdr
workspace and coordinates the Factory and its projects.

A **project** is an operating scope mapped to one Herdr workspace and one GitHub
repository. The workspace can be recreated without creating a new project.
Projects keep their own repositories, records, and checks. The Factory
checkout can sit beside them; projects use its shared tools by absolute path, found through
`FACTORY_ROOT`, without embedding it as a Git submodule.

This repository is English-only and project-agnostic. See the
[contribution law](how-to-use.md#contribution-law).

## Map

| Path | What it holds |
|---|---|
| [`how-to-use.md`](how-to-use.md) | Factory and Project Initialization, verification after changes, and central updates. |
| [`documentation-guidelines.md`](documentation-guidelines.md) | Format law for every reference doc in this repo |
| [`terminology.md`](terminology.md) | Factory, Project, Factory Manager, and verification terms |
| [`factory-os/`](factory-os/README.md) | **Factory OS** — the operating model for projects: one data model, three loops (documentation · execution · verification) |
| [`scripts/`](scripts/README.md) | Shared verification tools and their regression checks |
| [`common/`](common/) | Cross-language engineering guides (coding guidelines, agent automation on AWS/GCP, browser harnesses, …) |
| [`py/`](py/README.md) · [`rs/`](rs/) · [`ts/`](ts/) | Language-specific references |
| [`draft/`](draft/) | Incubation area for documents not yet settled law |

**Start here** → [`how-to-use.md`](how-to-use.md)

## Find a guide by task

| Task | Guide |
|---|---|
| Run a blind review | [Adversarial blind review](factory-os/review.md) |
| Prepare, merge, or clean up a PR | [Landing a change](factory-os/landing.md) |
| Brief the owner or deliver a report | [Reporting to the owner](factory-os/reporting.md) |
| Protect the default branch and configure squash commits | [GitHub branch protection](common/github-main-protection.md) |
| Set up browser tooling for an agent | [Claude Code](common/browser-harness-for-claude-code.md) · [Codex CLI](common/browser-harness-for-codex-cli.md) |
| Set up cloud access and deployment for agents | [AWS](common/aws-agent-automation.md) · [GCP](common/gcp-agent-automation.md) |
