# Figma Lite

<!-- TODO(owner): one paragraph on what Figma Lite does and for whom. /ain-init-project fills this from the spec. -->

**Status:** pre-release. See [BUILD_PLAN.md](BUILD_PLAN.md).

## Quickstart

> Placeholder until the first runnable build.

```bash
uv sync --frozen
uv run figma-lite --help
```

Requirements: Python 3.14 and uv.

## Docs map

| Document | What it holds | Read it when |
|---|---|---|
| [CLAUDE.md](CLAUDE.md) | Build brief for coding agents: workflow, context hygiene, rules never relaxed, git and release flow | You (or an agent) start a build session |
| [AGENTS.md](AGENTS.md) | Coding standards core and this repository's rules | You write or review code |
| [docs/standards/](docs/standards/README.md) | Standards topic files | AGENTS.md points you to one |
| [docs/SPEC.md](docs/SPEC.md) | Specification with requirement IDs, decisions and roadmap | You need the "what" and "why" of a feature |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Layers, modules, boundaries, data model, tech stack | You add a module or a dependency |
| [docs/TEST_PLAN.md](docs/TEST_PLAN.md) | Test layers, fixtures, tests per module, gates | You write tests or check coverage |
| [docs/adr/](docs/adr/README.md) | Architecture decision records | You change a design decision |
| [docs/THREAT_MODEL.md](docs/THREAT_MODEL.md) | Threats, controls and the tests that prove them | You touch sign-in, storage, logging or writes |
| [docs/RELEASE.md](docs/RELEASE.md) | Release checklist | You cut a release |
| [BUILD_PLAN.md](BUILD_PLAN.md) | Releases in order, broken into intents; known issues | You pick the next piece of work |
| [docs/intents/](docs/intents/BACKLOG.md) | One folder per intent (intent, design, evidence); backlog of parked ideas | You start or review an intent |
| [docs/delivery/intent-ledger.md](docs/delivery/intent-ledger.md) | Each intent traced to SPEC IDs, commit and tag | You audit what shipped and why |
| [CHANGELOG.md](CHANGELOG.md) | Release notes per version | You upgrade or announce a release |
| [CONTRIBUTING.md](CONTRIBUTING.md) | How to propose and land a change | You want to contribute |
| [SECURITY.md](SECURITY.md) | How to report a vulnerability privately | You found a security problem |
| [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) | Community standards | Before you take part |

Scaffolded with [ain-kit](https://github.com/venkatviswa/ain-kit) v0.2.1.

## License

<!-- TODO(owner): license. -->
