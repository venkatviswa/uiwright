"""Typed errors. Each carries its exit code; only the CLI turns them into exits."""


class FlError(Exception):
    """Base class. Exit code 4 unless a subclass says otherwise."""

    exit_code = 4


class UsageError(FlError):
    """Wrong arguments or an unknown name (exit 2)."""

    exit_code = 2


class RefusedError(FlError):
    """Refused with nothing changed (exit 3): bad input files, overwrite, stale approval."""

    exit_code = 3
