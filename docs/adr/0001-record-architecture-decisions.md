# ADR-0001: Record architecture decisions

- **Status:** Accepted
- **Date:** December 20, 2026
- **SPEC:** none

## Context

Decisions made in chat or in a commit message get lost, and a coding agent starting a fresh session can't see why the code is the way it is.

## Decision

Every decision that shapes the architecture, a dependency, a public interface or a rule in CLAUDE.md gets an ADR in `docs/adr/`, in the same commit as the change. ADRs are numbered in order and never renumbered. A reversed decision gets a new ADR that supersedes the old one.

## Consequences

Small cost per decision; a reviewer or agent can find the reason for any rule by reading one short file.
